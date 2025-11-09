#Requires -Version 5.1

<#
.SYNOPSIS
    Network Connectivity Monitor - PowerShell Edition

.DESCRIPTION
    This script continuously pings 8.8.8.8 and 1.1.1.1 and generates alerts
    when at least 2 pings fail in a monitoring cycle.

.PARAMETER Targets
    Array of IP addresses to ping (default: @('8.8.8.8', '1.1.1.1'))

.PARAMETER PingInterval
    Time in seconds between ping cycles (default: 5)

.PARAMETER FailureThreshold
    Number of failed pings to trigger an alert (default: 2)

.PARAMETER LogFile
    Path to log file (default: ping_monitor.log)

.EXAMPLE
    .\ping_monitor.ps1
    
.EXAMPLE
    .\ping_monitor.ps1 -PingInterval 10 -FailureThreshold 1

.NOTES
    Author: IT Bot
    Version: 1.0
    Press Ctrl+C to stop monitoring
#>

param(
    [string[]]$Targets = @('8.8.8.8', '1.1.1.1'),
    [int]$PingInterval = 5,
    [int]$FailureThreshold = 2,
    [string]$LogFile = "ping_monitor.log"
)

# Global variables for tracking state
$script:ConsecutiveFailures = 0
$script:AlertActive = $false

# Function to write log messages
function Write-Log {
    param(
        [string]$Message,
        [ValidateSet('INFO', 'WARNING', 'ERROR', 'SUCCESS')]
        [string]$Level = 'INFO'
    )
    
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logEntry = "$timestamp - $Level - $Message"
    
    # Color coding for console output
    switch ($Level) {
        'INFO'    { Write-Host $logEntry -ForegroundColor White }
        'WARNING' { Write-Host $logEntry -ForegroundColor Yellow }
        'ERROR'   { Write-Host $logEntry -ForegroundColor Red }
        'SUCCESS' { Write-Host $logEntry -ForegroundColor Green }
    }
    
    # Write to log file
    try {
        Add-Content -Path $LogFile -Value $logEntry -ErrorAction SilentlyContinue
    }
    catch {
        Write-Host "Warning: Could not write to log file: $_" -ForegroundColor Yellow
    }
}

# Function to ping a single target
function Test-PingTarget {
    param(
        [string]$Target
    )
    
    try {
        $pingResult = Test-Connection -ComputerName $Target -Count 1 -Quiet -TimeoutSeconds 3
        
        if ($pingResult) {
            Write-Log "✓ Ping to $Target successful" -Level 'INFO'
            return $true
        }
        else {
            Write-Log "✗ Ping to $Target failed" -Level 'WARNING'
            return $false
        }
    }
    catch {
        Write-Log "✗ Error pinging $Target : $($_.Exception.Message)" -Level 'ERROR'
        return $false
    }
}

# Function to ping all targets
function Test-AllTargets {
    param(
        [string[]]$TargetList
    )
    
    $successful = 0
    $failed = 0
    
    foreach ($target in $TargetList) {
        if (Test-PingTarget -Target $target) {
            $successful++
        }
        else {
            $failed++
        }
    }
    
    return @{
        Successful = $successful
        Failed = $failed
        Total = $TargetList.Count
    }
}

# Function to generate alert
function Send-Alert {
    param(
        [int]$FailedCount,
        [int]$TotalCount,
        [string[]]$TargetList
    )
    
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $targetsString = $TargetList -join ', '
    
    $alertMessage = @"

🚨 NETWORK CONNECTIVITY ALERT 🚨
Time: $timestamp
Failed pings: $FailedCount/$TotalCount
Targets: $targetsString
Consecutive failure cycles: $script:ConsecutiveFailures
$('=' * 50)
"@
    
    Write-Log $alertMessage -Level 'ERROR'
    
    # Optional: You can extend this to send email alerts, Windows notifications, etc.
    # Show-WindowsNotification -Title "Network Alert" -Message "Network connectivity issues detected"
    # Send-MailMessage -To "admin@company.com" -Subject "Network Alert" -Body $alertMessage
    
    # Windows balloon notification (if running interactively)
    try {
        if ([Environment]::UserInteractive) {
            Add-Type -AssemblyName System.Windows.Forms
            $balloon = New-Object System.Windows.Forms.NotifyIcon
            $balloon.Icon = [System.Drawing.SystemIcons]::Warning
            $balloon.BalloonTipTitle = "Network Connectivity Alert"
            $balloon.BalloonTipText = "Failed pings: $FailedCount/$TotalCount"
            $balloon.BalloonTipIcon = "Warning"
            $balloon.Visible = $true
            $balloon.ShowBalloonTip(5000)
            
            # Clean up after 6 seconds
            Start-Sleep -Seconds 6
            $balloon.Dispose()
        }
    }
    catch {
        # Silently continue if balloon notification fails
    }
}

# Function to clear alert
function Clear-Alert {
    if ($script:AlertActive) {
        $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
        
        $recoveryMessage = @"

✅ NETWORK CONNECTIVITY RESTORED ✅
Time: $timestamp
All targets are now reachable
$('=' * 50)
"@
        
        Write-Log $recoveryMessage -Level 'SUCCESS'
        $script:AlertActive = $false
        $script:ConsecutiveFailures = 0
        
        # Optional Windows notification for recovery
        try {
            if ([Environment]::UserInteractive) {
                Add-Type -AssemblyName System.Windows.Forms
                $balloon = New-Object System.Windows.Forms.NotifyIcon
                $balloon.Icon = [System.Drawing.SystemIcons]::Information
                $balloon.BalloonTipTitle = "Network Connectivity Restored"
                $balloon.BalloonTipText = "All targets are now reachable"
                $balloon.BalloonTipIcon = "Info"
                $balloon.Visible = $true
                $balloon.ShowBalloonTip(3000)
                
                Start-Sleep -Seconds 4
                $balloon.Dispose()
            }
        }
        catch {
            # Silently continue if balloon notification fails
        }
    }
}

# Function to run a single monitoring cycle
function Invoke-MonitoringCycle {
    param(
        [string[]]$TargetList,
        [int]$Threshold
    )
    
    $results = Test-AllTargets -TargetList $TargetList
    
    Write-Log "Ping results: $($results.Successful) successful, $($results.Failed) failed out of $($results.Total) targets" -Level 'INFO'
    
    if ($results.Failed -ge $Threshold) {
        $script:ConsecutiveFailures++
        
        if (-not $script:AlertActive) {
            $script:AlertActive = $true
            Send-Alert -FailedCount $results.Failed -TotalCount $results.Total -TargetList $TargetList
        }
        else {
            Write-Log "Alert still active - consecutive failures: $script:ConsecutiveFailures" -Level 'WARNING'
        }
    }
    else {
        if ($script:AlertActive) {
            Clear-Alert
        }
        else {
            $script:ConsecutiveFailures = 0
        }
    }
}

# Function to start continuous monitoring
function Start-PingMonitoring {
    param(
        [string[]]$TargetList,
        [int]$Interval,
        [int]$Threshold
    )
    
    Write-Host "`nNetwork Connectivity Monitor - PowerShell Edition" -ForegroundColor Cyan
    Write-Host "=" * 60 -ForegroundColor Cyan
    
    Write-Log "Initialized ping monitor for targets: $($TargetList -join ', ')" -Level 'INFO'
    Write-Log "Ping interval: ${Interval}s, Failure threshold: $Threshold" -Level 'INFO'
    Write-Log "Starting continuous ping monitoring..." -Level 'INFO'
    Write-Host "`nPress Ctrl+C to stop monitoring`n" -ForegroundColor Yellow
    
    try {
        while ($true) {
            Invoke-MonitoringCycle -TargetList $TargetList -Threshold $Threshold
            Start-Sleep -Seconds $Interval
        }
    }
    catch [System.OperationCanceledException] {
        Write-Log "Monitoring stopped by user (Ctrl+C)" -Level 'INFO'
    }
    catch {
        Write-Log "Monitoring error: $($_.Exception.Message)" -Level 'ERROR'
    }
    finally {
        Write-Log "Ping monitoring terminated" -Level 'INFO'
        Write-Host "`nMonitoring stopped." -ForegroundColor Green
    }
}

# Main execution
try {
    # Validate parameters
    if ($PingInterval -lt 1) {
        throw "PingInterval must be at least 1 second"
    }
    
    if ($FailureThreshold -lt 1) {
        throw "FailureThreshold must be at least 1"
    }
    
    if ($FailureThreshold -gt $Targets.Count) {
        throw "FailureThreshold cannot be greater than the number of targets"
    }
    
    # Start monitoring
    Start-PingMonitoring -TargetList $Targets -Interval $PingInterval -Threshold $FailureThreshold
}
catch {
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "`nUsage: .\ping_monitor.ps1 [-Targets @('ip1','ip2')] [-PingInterval 5] [-FailureThreshold 2] [-LogFile 'path']" -ForegroundColor Yellow
    exit 1
}
