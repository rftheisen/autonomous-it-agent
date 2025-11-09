# Continuous Ping Monitor with Alert
# Monitors 8.8.8.8 and 1.1.1.1, alerts when at least 2 pings fail

Write-Host "Starting ping monitor..." -ForegroundColor Green
Write-Host "Monitoring: 8.8.8.8 (Google DNS) and 1.1.1.1 (Cloudflare DNS)" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""

while ($true) {
    $failed = 0
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    
    # Test Google DNS (8.8.8.8)
    if (!(Test-Connection -ComputerName 8.8.8.8 -Count 1 -Quiet)) {
        $failed++
        Write-Host "[$timestamp] FAILED: 8.8.8.8" -ForegroundColor Red
    } else {
        Write-Host "[$timestamp] OK: 8.8.8.8" -ForegroundColor Green
    }
    
    # Test Cloudflare DNS (1.1.1.1)
    if (!(Test-Connection -ComputerName 1.1.1.1 -Count 1 -Quiet)) {
        $failed++
        Write-Host "[$timestamp] FAILED: 1.1.1.1" -ForegroundColor Red
    } else {
        Write-Host "[$timestamp] OK: 1.1.1.1" -ForegroundColor Green
    }
    
    # Alert if 2 or more pings failed
    if ($failed -ge 2) {
        Write-Host ""
        Write-Host "🚨 ALERT: $failed out of 2 pings FAILED at $timestamp 🚨" -ForegroundColor Red -BackgroundColor Yellow
        Write-Host ""
        
        # Play system sound
        [System.Media.SystemSounds]::Exclamation.Play()
        
        # Optional: You can add additional alerting here like:
        # - Send email notification
        # - Write to Windows Event Log
        # - Create desktop notification
    }
    
    Write-Host "---"
    Start-Sleep -Seconds 5
}
