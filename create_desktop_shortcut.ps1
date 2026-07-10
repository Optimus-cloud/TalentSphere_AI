$WshShell = New-Object -ComObject WScript.Shell
$DesktopPath = [System.IO.Path]::Combine([System.Environment]::GetFolderPath('Desktop'), 'TalentSphere AI.lnk')
$Shortcut = $WshShell.CreateShortcut($DesktopPath)

# Configure shortcut to run Edge in borderless app mode
$EdgePath = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if (-not (Test-Path $EdgePath)) {
    # Fallback if Edge location differs
    $Shortcut.TargetPath = "msedge.exe"
} else {
    $Shortcut.TargetPath = $EdgePath
}

$Shortcut.Arguments = "--app=http://localhost:5173 --window-size=1280,800"
$Shortcut.Description = "Launch TalentSphere AI Desktop Application"
$Shortcut.Save()

Write-Host ""
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "Success! 'TalentSphere AI' has been installed" -ForegroundColor Green
Write-Host "as a standalone Desktop App on your Windows Desktop." -ForegroundColor Green
Write-Host "Double-click the icon to launch it in app mode." -ForegroundColor Green
Write-Host "==================================================" -ForegroundColor Cyan
Write-Host ""
