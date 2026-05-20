# Cursor Agent — Build & Deploy InvoiceChase

You are building InvoiceChase — an AI-powered invoice chasing SaaS for freelancers.
The code skeleton already exists in D:\aimas\invoicechase\. Your job is to finish, test, and deploy it.

## ⚠️ CRITICAL RULES
- NEVER touch C:\ drive. NEVER delete system files.
- Work ONLY inside D:\aimas\invoicechase\
- Do NOT install global npm packages (-g)
- Do NOT modify Windows PATH or system settings

---

## Project Structure (already created)

```
D:\aimas\invoicechase\
├── server.js                 # Express API + SQLite + DeepSeek
├── package.json              # Dependencies
├── .env.example              # Config template
├── public\
│   └── index.html            # Landing page (already done)
```

---

## Task 1: Install dependencies

```bash
cd D:\aimas\invoicechase
npm install
```

---

## Task 2: Create .env file

Copy .env.example to .env, and fill in these values (ask user if missing):

```
OPENAI_API_KEY=           # DeepSeek API key (same as ReplyAI)
OPENAI_BASE_URL=https://api.deepseek.com
OPENAI_MODEL=deepseek-chat
RESEND_API_KEY=           # Ask user — same as ReplyAI's Resend key
RESEND_FROM=InvoiceChase <onboarding@resend.dev>
```

The user has these from ReplyAI. Check D:\DIY-xiangmu\SaaS\.env for values.

---

## Task 3: Test server locally

```bash
node server.js
```

Should print: `InvoiceChase running on http://127.0.0.1:3000`

Test endpoints with curl:
- `curl http://127.0.0.1:3000/health` → `{"ok":true}`
- `curl http://127.0.0.1:3000/` → should return landing page HTML

Fix any errors before proceeding.

---

## Task 4: Test AI chase email

Add a test invoice:
```bash
curl -X POST http://127.0.0.1:3000/api/invoices \
  -H "Content-Type: application/json" \
  -d '{"client_name":"Acme Corp","client_email":"test@example.com","amount":1500,"currency":"USD","invoice_ref":"INV-001","due_date":"2026-05-01"}'
```

Then trigger a chase:
```bash
curl -X POST http://127.0.0.1:3000/api/chase/1
```

Should return JSON with subject, body, chase_level, sent status.
If DeepSeek API key is missing or wrong, fix .env and retry.

---

## Task 5: Deploy to Render (Free Tier)

1. Go to https://dashboard.render.com
2. Click New → Web Service
3. Connect the GitHub repo (create one if needed — ask user)
4. Settings:
   - Name: invoicechase
   - Runtime: Node
   - Build Command: npm install
   - Start Command: npm start
   - Free plan, Singapore region
5. Add environment variables from .env
6. Deploy

After deployment, verify:
- `https://invoicechase.onrender.com/health` returns `{"ok":true}`
- Landing page loads correctly

---

## Task 6: Set up custom domain (if user wants)

The user has 3wew.com. Suggest a subdomain like `chase.3wew.com` or buy `invoicechase.com`.

---

## Task 7: Landing page improvements

The landing page (public/index.html) is already built. Review and suggest improvements:
- Add MORE social proof: "Join 500+ freelancers who get paid faster"
- Add testimonials section (placeholder: "★★★★★ This saved me 3 hours a week — Sarah, Web Designer")
- Add FAQ section
- Add SEO meta tags (description, OG tags, JSON-LD)

---

## Task 8: Stripe Payment Links

Help user set up Stripe Payment Links for the pricing tiers:
- Solo: $29/mo → Stripe Payment Link
- Studio: $59/mo → Stripe Payment Link

Replace the #demo links in pricing buttons with actual Stripe URLs.

---

## Deliverables Checklist

- [ ] npm install succeeds
- [ ] Server starts without errors
- [ ] Health check returns OK
- [ ] AI chase email generation works
- [ ] Deployed to Render (URL provided)
- [ ] Landing page loads on Render URL
- [ ] Stripe links (if user wants them now)

Report each task as ✅ done or ❌ blocked + reason.
