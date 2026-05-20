# Create Render web service for InvoiceChase (one-time).
# Usage: $env:RENDER_API_KEY = "rnd_..."; .\scripts\deploy-render.ps1

$ErrorActionPreference = "Stop"
$key = $env:RENDER_API_KEY
if (-not $key) {
  Write-Host "Set RENDER_API_KEY (https://dashboard.render.com/u/settings#api-keys)"
  exit 1
}

$headers = @{
  Authorization = "Bearer $key"
  "Content-Type" = "application/json"
  Accept = "application/json"
}

$owner = Invoke-RestMethod -Uri "https://api.render.com/v1/owners?limit=1" -Headers $headers
$ownerId = $owner[0].owner.id
if (-not $ownerId) { throw "No Render owner found." }

$body = @{
  type = "web_service"
  name = "invoicechase"
  ownerId = $ownerId
  repo = "https://github.com/nigegewo/invoicechase"
  branch = "master"
  autoDeploy = "yes"
  serviceDetails = @{
    runtime = "node"
    plan = "free"
    region = "singapore"
    buildCommand = "npm install"
    startCommand = "npm start"
    healthCheckPath = "/health"
    envSpecificDetails = @{
      buildCommand = "npm install"
      startCommand = "npm start"
    }
  }
} | ConvertTo-Json -Depth 6

Write-Host "Creating Render service invoicechase ..."
try {
  $svc = Invoke-RestMethod -Method Post -Uri "https://api.render.com/v1/services" -Headers $headers -Body $body
  Write-Host "OK. URL: $($svc.service.serviceDetails.url)"
  Write-Host "Add env vars in Dashboard: OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL, SMTP_* (or RESEND_*)"
} catch {
  if ($_.Exception.Response.StatusCode.value__ -eq 409) {
    Write-Host "Service may already exist — open https://dashboard.render.com and deploy manually."
  } else { throw }
}
