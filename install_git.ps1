# PowerShell script to install Git
Write-Host "Downloading Git for Windows..."

# Download Git installer
$gitInstallerUrl = "https://github.com/git-for-windows/git/releases/download/v2.41.0.windows.1/Git-2.41.0-64-bit.exe"
$installerPath = "$env:TEMP\git-installer.exe"

try {
    Invoke-WebRequest -Uri $gitInstallerUrl -OutFile $installerPath
    Write-Host "Git downloaded successfully to $installerPath"
    
    # Run installer silently
    Write-Host "Installing Git..."
    Start-Process -FilePath $installerPath -ArgumentList "/VERYSILENT /NORESTART" -Wait
    
    Write-Host "Git installation completed!"
    
    # Refresh PATH
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
    [System.Environment]::SetEnvironmentVariable("Path", $env:Path, "User")
    
    Write-Host "Git should now be available. Please restart PowerShell and try again."
    
} catch {
    Write-Host "Error installing Git: $_"
    Write-Host "Please download and install Git manually from: https://git-scm.com/download/win"
}

# Clean up
Remove-Item $installerPath -ErrorAction SilentlyContinue
