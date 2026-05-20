# Deploy InvoiceChase to Render

GitHub: https://github.com/nigegewo/invoicechase (branch `master`)

## Option A — Update existing `invoicechase` service

If you already have **invoicechase.onrender.com** (currently an older Python landing page):

1. [Render Dashboard](https://dashboard.render.com) → open **invoicechase**
2. **Settings → Build & Deploy**
   - Repository: `nigegewo/invoicechase`
   - Branch: `master`
   - Runtime: **Node**
   - Build: `npm install`
   - Start: `npm start`
   - Health check path: `/health`
   - Region: **Singapore**, Plan: **Free**
3. **Environment** (copy from local `.env`, never commit `.env`):

   | Key | Value |
   |-----|--------|
   | `OPENAI_API_KEY` | DeepSeek key |
   | `OPENAI_BASE_URL` | `https://api.deepseek.com` |
   | `OPENAI_MODEL` | `deepseek-chat` |
   | `SMTP_HOST` | `smtp.gmail.com` |
   | `SMTP_PORT` | `465` |
   | `SMTP_USER` | your Gmail |
   | `SMTP_PASS` | Gmail app password |
   | `NODE_VERSION` | `20` |

4. **Manual Deploy** → wait for green, then open:
   - `https://invoicechase.onrender.com/health` → `{"ok":true}`
   - `https://invoicechase.onrender.com/` → green landing page (this repo)

## Option B — API (one-time)

```powershell
$env:RENDER_API_KEY = "rnd_..."   # Dashboard → Account → API Keys
.\scripts\deploy-render.ps1
```

Then add the same environment variables in the dashboard.

## Custom domain

Render → **Custom Domains** → add `chase.3wew.com` → CNAME to Render hostname.
