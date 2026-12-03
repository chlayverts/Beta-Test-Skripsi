[CmdletBinding()]
param(
    [switch]$SeedDemo,
    [switch]$NoCache
)

$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $ProjectRoot
$ComposeArgs = @('--env-file', '.env', '-f', 'docker-compose.prod.yml')

function Invoke-Compose {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Arguments)
    & docker compose @ComposeArgs @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Perintah Docker Compose gagal dengan exit code $LASTEXITCODE."
    }
}

Write-Host '== Deploy Docker production ==' -ForegroundColor Cyan

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw 'Docker CLI tidak ditemukan. Instal dan jalankan Docker Desktop terlebih dahulu.'
}

& docker version | Out-Host
if ($LASTEXITCODE -ne 0) {
    throw 'Docker daemon tidak dapat diakses. Pastikan Docker Desktop berstatus Running.'
}

if (-not (Test-Path '.env')) {
    Copy-Item '.env.example' '.env'
    throw 'File .env belum ada. Template sudah dibuat dari .env.example; isi password, JWT_SECRET, dan konfigurasi LLM lalu jalankan script ini lagi.'
}

$envText = Get-Content '.env' -Raw
foreach ($required in @('POSTGRES_PASSWORD', 'JWT_SECRET', 'CORS_ORIGINS', 'NEXT_PUBLIC_API_URL')) {
    if ($envText -notmatch "(?m)^$required=.+") {
        throw "Variable $required belum diisi di .env."
    }
}
if ($envText -match '(?m)^JWT_SECRET=(ganti-dengan|change-me|dev-only)') {
    throw 'JWT_SECRET masih menggunakan nilai contoh. Ganti dengan secret acak sebelum deployment.'
}
if ($envText -match '(?m)^POSTGRES_PASSWORD=(po_password|password|change-me)') {
    throw 'POSTGRES_PASSWORD masih menggunakan nilai contoh. Ganti dengan password kuat sebelum deployment.'
}

Write-Host 'Memvalidasi konfigurasi Compose...' -ForegroundColor Yellow
Invoke-Compose config --quiet

Write-Host 'Build dan menjalankan service...' -ForegroundColor Yellow
if ($NoCache) {
    Invoke-Compose build --no-cache
    Invoke-Compose up -d
} else {
    Invoke-Compose up -d --build
}

Write-Host 'Menunggu db, backend, dan frontend menjadi healthy...' -ForegroundColor Yellow
$healthy = $false
for ($attempt = 1; $attempt -le 60; $attempt++) {
    $status = (& docker compose @ComposeArgs ps --all --format '{{.Service}} {{.Health}} {{.State}}') -join "`n"
    Write-Host "[$attempt/60] $status"
    $hasDb = $status -match '(?m)^db\s+healthy\s+'
    $hasBackend = $status -match '(?m)^backend\s+healthy\s+'
    $hasFrontend = $status -match '(?m)^frontend\s+healthy\s+'
    if ($hasDb -and $hasBackend -and $hasFrontend) {
        $healthy = $true
        break
    }
    Start-Sleep -Seconds 5
}

if (-not $healthy) {
    Write-Host 'Healthcheck gagal. Log terakhir:' -ForegroundColor Red
    & docker compose @ComposeArgs logs --tail=100 db backend frontend
    throw 'Deployment belum sehat. Periksa log di atas.'
}

if ($SeedDemo) {
    Write-Host 'Menjalankan seed data demo...' -ForegroundColor Yellow
    Invoke-Compose exec -T backend python scripts/seed_demo.py
}

Write-Host ''
Write-Host 'Deployment Docker berhasil dan seluruh service healthy.' -ForegroundColor Green
Write-Host 'Frontend: http://localhost:3000'
Write-Host 'Backend:  http://localhost:8000'
Write-Host 'Swagger:  http://localhost:8000/docs'
