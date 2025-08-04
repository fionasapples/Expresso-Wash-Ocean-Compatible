# Unified Discord Wash Bot Web Application Startup Script
# This script starts the unified, clean webapp with all features

function Start-UnifiedWebApp {
    Set-Location $PSScriptRoot
    Write-Host "Starting Unified Discord Wash Bot Web Application..." -ForegroundColor Green
    Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
    python app.py
}

Write-Host "Unified Discord Wash Bot Web Application" -ForegroundColor Cyan
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host ""

while ($true) {
    Start-UnifiedWebApp
    Write-Host ""
    Write-Host "Server stopped. Press 'r' to restart or 'q' to quit:" -ForegroundColor Yellow
    
    $key = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    
    if ($key.Character -eq 'q') {
        Write-Host "Goodbye!" -ForegroundColor Green
        break
    }
    elseif ($key.Character -eq 'r') {
        Write-Host "Restarting server..." -ForegroundColor Green
        continue
    }
    else {
        Write-Host "Invalid key. Press 'r' to restart or 'q' to quit." -ForegroundColor Red
    }
}
