# ENID - PowerShell wrapper, so 'enid jump' can change the current folder.
# (enid.bat does the same for Command Prompt; a .bat cannot move PowerShell.)

if ($args.Count -eq 0 -or $args[0] -ne 'jump') {
    & enid-py.exe @args
    exit $LASTEXITCODE
}

$jumpFile = Join-Path $env:TEMP 'enid_jump_path.tmp'
if (Test-Path -LiteralPath $jumpFile) { Remove-Item -LiteralPath $jumpFile }

& enid-py.exe @args

if (Test-Path -LiteralPath $jumpFile) {
    $target = (Get-Content -LiteralPath $jumpFile -TotalCount 1)
    Remove-Item -LiteralPath $jumpFile
    if ($target) { Set-Location -LiteralPath $target }
}
