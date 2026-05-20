/**
 * InvoiceChase — AI-powered invoice chasing for freelancers.
 * DeepSeek LLM writes payment reminder emails.
 * 
 * Endpoints:
 *   GET  /              — landing page
 *   GET  /health        — health check
 *   POST /api/chase     — trigger AI chase email for an invoice
 *   GET  /api/invoices  — list tracked invoices
 *
 * Email: Resend (HTTPS) or SMTP (Nodemailer)
 * Database: SQLite (invoices + chase_log)
 */
const path = require("path");
require("dotenv").config({ path: path.join(__dirname, ".env") });

function normalizeApiKey(raw) {
  if (typeof raw !== "string") return "";
  let s = raw.trim();
  if ((s.startsWith('"') && s.endsWith('"')) || (s.startsWith("'") && s.endsWith("'")))
    s = s.slice(1, -1).trim();
  return s;
}

const express = require("express");
const Database = require("better-sqlite3");

const PORT = process.env.PORT || 3000;
const DB_PATH = process.env.DB_PATH || path.join(__dirname, "data.db");
const db = new Database(DB_PATH);

db.exec(`
  CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_name TEXT NOT NULL,
    client_email TEXT NOT NULL,
    amount REAL NOT NULL,
    currency TEXT NOT NULL DEFAULT 'USD',
    invoice_ref TEXT,
    due_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'unpaid',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
  );

  CREATE TABLE IF NOT EXISTS chase_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER NOT NULL,
    chase_level INTEGER NOT NULL DEFAULT 1,
    email_subject TEXT,
    email_body TEXT,
    sent_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (invoice_id) REFERENCES invoices(id)
  );
`);

const app = express();
app.use(express.json({ limit: "1mb" }));
app.use(express.static(path.join(__dirname, "public")));

app.get("/health", (_req, res) => res.json({ ok: true }));

// --- Add invoice ---
app.post("/api/invoices", (req, res) => {
  const { client_name, client_email, amount, currency, invoice_ref, due_date } = req.body;
  if (!client_name || !client_email || !amount || !due_date) {
    return res.status(400).json({ error: "Missing required fields: client_name, client_email, amount, due_date" });
  }
  const info = db.prepare(
    "INSERT INTO invoices (client_name, client_email, amount, currency, invoice_ref, due_date) VALUES (?,?,?,?,?,?)"
  ).run(client_name, client_email, amount, currency || "USD", invoice_ref || "", due_date);
  return res.status(201).json({ id: Number(info.lastInsertRowid) });
});

// --- List overdue invoices ---
app.get("/api/invoices", (_req, res) => {
  const rows = db.prepare(
    "SELECT * FROM invoices WHERE status = 'unpaid' AND due_date < date('now') ORDER BY due_date ASC"
  ).all();
  return res.json(rows);
});

// --- Chase one invoice (AI email) ---
app.post("/api/chase/:id", async (req, res) => {
  const invoiceId = Number(req.params.id);
  const invoice = db.prepare("SELECT * FROM invoices WHERE id = ?").get(invoiceId);
  if (!invoice) return res.status(404).json({ error: "Invoice not found" });

  // Count previous chases
  const prevCount = db.prepare("SELECT COUNT(*) as cnt FROM chase_log WHERE invoice_id = ?").get(invoiceId).cnt;
  const chaseLevel = prevCount + 1;

  // Escalation tone based on chase level
  const tones = {
    1: "friendly and polite",
    2: "firm but professional",
    3: "urgent, mentioning late fees",
    4: "final notice before collections"
  };
  const tone = tones[Math.min(chaseLevel, 4)];

  const apiKey = normalizeApiKey(process.env.OPENAI_API_KEY);
  const model = (process.env.OPENAI_MODEL || "deepseek-chat").trim();
  const baseUrl = (process.env.OPENAI_BASE_URL || "https://api.deepseek.com").trim().replace(/\/+$/, "");

  if (!apiKey) {
    return res.status(500).json({ error: "OPENAI_API_KEY not configured" });
  }

  try {
    // Generate chase email via DeepSeek
    const prompt = `Write a ${tone} payment reminder email for a freelance invoice.

Client: ${invoice.client_name}
Amount: ${invoice.currency} ${invoice.amount}
Invoice Ref: ${invoice.invoice_ref || "N/A"}
Due Date: ${invoice.due_date}
Days Overdue: calculate from due date vs today (${new Date().toISOString().split("T")[0]})
This is reminder #${chaseLevel}.

Rules:
- Subject line first, then blank line, then body
- Keep it under 150 words
- Include payment instructions placeholder "[Payment Link]"
- Sign as "The InvoiceChase Team on behalf of [Freelancer Name]"
- Do NOT use markdown formatting
- Sound human, not robotic`;

    const aiResp = await fetch(`${baseUrl}/v1/chat/completions`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${apiKey}`
      },
      body: JSON.stringify({
        model,
        messages: [
          { role: "system", content: "You write professional payment reminder emails for freelancers. Output format: subject line on first line, blank line, then email body. No markdown." },
          { role: "user", content: prompt }
        ],
        temperature: 0.7,
        max_tokens: 500
      }),
      signal: AbortSignal.timeout(30000)
    });

    if (!aiResp.ok) {
      const errText = await aiResp.text();
      throw new Error(`DeepSeek API error: ${aiResp.status} ${errText}`);
    }

    const aiData = await aiResp.json();
    const fullText = aiData.choices[0].message.content.trim();
    
    // Split subject from body
    const parts = fullText.split(/\n\n|\\n\\n/);
    const subject = parts[0].replace(/^Subject:\s*/i, "").trim();
    const body = parts.slice(1).join("\n\n").trim();

    // Save to chase log
    db.prepare(
      "INSERT INTO chase_log (invoice_id, chase_level, email_subject, email_body) VALUES (?,?,?,?)"
    ).run(invoiceId, chaseLevel, subject, body);

    // Try to send via SMTP or Resend
    let sent = false;
    const smtpHost = (process.env.SMTP_HOST || "").trim();
    const smtpUser = (process.env.SMTP_USER || "").trim();
    const smtpPass = (process.env.SMTP_PASS || "").trim();
    const smtpPort = parseInt(process.env.SMTP_PORT || "465", 10);
    const resendKey = normalizeApiKey(process.env.RESEND_API_KEY);
    const resendFrom = (process.env.RESEND_FROM || "").trim();

    let send_error = null;
    try {
      if (smtpHost && smtpUser && smtpPass) {
        const nodemailer = require("nodemailer");
        const transporter = nodemailer.createTransport({
          host: smtpHost,
          port: smtpPort,
          secure: smtpPort === 465,
          auth: { user: smtpUser, pass: smtpPass },
          connectionTimeout: 10000
        });
        const from = resendFrom || `InvoiceChase <${smtpUser}>`;
        await transporter.sendMail({ from, to: invoice.client_email, subject, text: body });
        sent = true;
      } else if (resendKey && resendFrom) {
        const sendResp = await fetch("https://api.resend.com/emails", {
          method: "POST",
          headers: { "Content-Type": "application/json", "Authorization": `Bearer ${resendKey}` },
          body: JSON.stringify({ from: resendFrom, to: invoice.client_email, subject, text: body }),
          signal: AbortSignal.timeout(15000)
        });
        sent = sendResp.ok;
        if (!sent) send_error = `Resend HTTP ${sendResp.status}`;
      }
    } catch (sendErr) {
      send_error = sendErr instanceof Error ? sendErr.message : String(sendErr);
    }

    return res.json({
      invoice_id: invoiceId,
      chase_level: chaseLevel,
      subject,
      body,
      sent,
      send_error,
      model_used: model
    });

  } catch (err) {
    const message = err instanceof Error ? err.message : String(err);
    return res.status(500).json({ error: message });
  }
});

app.use((err, _req, res, next) => {
  if (err instanceof SyntaxError && err.status === 400 && "body" in err) {
    return res.status(400).json({ error: "Invalid JSON body" });
  }
  return next(err);
});

app.listen(PORT, () => {
  console.log(`InvoiceChase running on http://127.0.0.1:${PORT}`);
});
