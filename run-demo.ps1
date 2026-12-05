# Chay bot DEMO 24/7 tren may FU: tu khoi dong lai khi tien trinh Python dung.
# Log:  logs\demo_YYYY-MM-DD.log (UTF-8)   |  Dung han: Ctrl+C trong cua so nay.
$ErrorActionPreference = 'Continue'
Set-Location $PSScriptRoot
$py = Join-Path $PSScriptRoot 'venv\Scripts\python.exe'

# 05/12/2026 (theo yeu cau nguoi dung): gui thong bao Discord khi DUNG han
# TU LOP POWERSHELL (khong phu thuoc Python kip chay code don dep hay
# khong) - Ctrl+C trong CHINH cua so nay la cach DUY NHAT Windows dam bao
# PowerShell chay duoc khoi "finally" ben duoi; Stop-Process/taskkill/dong
# cua so deu la force-kill, KHONG co cach nao bat duoc o bat ky lop nao.
function Send-DiscordNotice([string]$Text) {
    try {
        $envPath = Join-Path $PSScriptRoot '.env'
        if (-not (Test-Path $envPath)) { return }
        $line = Get-Content $envPath -Encoding UTF8 | Where-Object { $_ -match '^\s*DISCORD_WEBHOOK_URL\s*=' } | Select-Object -Last 1
        if (-not $line) { return }
        $url = ($line -replace '^\s*DISCORD_WEBHOOK_URL\s*=', '').Trim()
        if ([string]::IsNullOrWhiteSpace($url)) { return }
        $body = @{ content = $Text } | ConvertTo-Json -Compress
        Invoke-RestMethod -Uri $url -Method Post -Body $body -ContentType 'application/json; charset=utf-8' -TimeoutSec 10 | Out-Null
    } catch {
        Write-Warning "Gui Discord (run-demo.ps1) that bai: $_"
    }
}

# Chong chay trung: neu da co tien trinh python chay bybit_hedge_grid_bot.py thi thoat.
$existing = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -match 'bybit_hedge_grid_bot\.py' -and $_.ProcessId -ne $PID })
if ($existing.Count -gt 0) {
    Write-Warning "Bot demo da chay (PID $($existing.ProcessId -join ',')). Thoat de tranh dat lenh trung."
    exit 0
}
$env:PYTHONUNBUFFERED = '1'
$env:PYTHONUTF8 = '1'
New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot 'logs') | Out-Null

$first = $true
try {
    while ($true) {
        $log = Join-Path $PSScriptRoot ('logs\demo_{0:yyyy-MM-dd}.log' -f (Get-Date))
        $tag = if ($first) { 'KHOI DONG' } else { 'KHOI DONG LAI' }
        ("[{0:yyyy-MM-dd HH:mm:ss}] === {1} bot demo ===" -f (Get-Date), $tag) | Out-File -FilePath $log -Append -Encoding utf8
        $first = $false

        # cmd /c lo redirect => Python tu ghi UTF-8, khong bi PowerShell boc ErrorRecord
        & cmd /c "`"$py`" bybit_hedge_grid_bot.py >> `"$log`" 2>&1"

        ("[{0:yyyy-MM-dd HH:mm:ss}] === bot demo DUNG (exit {1}) - khoi dong lai sau 5s ===" -f (Get-Date), $LASTEXITCODE) | Out-File -FilePath $log -Append -Encoding utf8
        Start-Sleep -Seconds 5
    }
} finally {
    # Chay khi nhan Ctrl+C trong cua so nay (PowerShell dam bao finally
    # chay truoc khi script thoat hoan toan cho truong hop nay).
    Send-DiscordNotice "[DUNG] BOT DA DUNG (Ctrl+C trong run-demo.ps1 - nguoi dung dung thu cong)."
}
