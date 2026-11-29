<#
 Runs all Week 5 SQL scripts in order (01 .. 07) using the mysql command-line client.
 Usage (from the project folder):   .\scripts\run_all.ps1
 You are asked for the MySQL password once; it is not stored anywhere.

 NOTE: PowerShell does not support   mysql < file.sql   - that is why this script
 uses   mysql -e "source file.sql"   instead.
#>
param([string]$User = "root")

Set-Location (Split-Path -Parent $PSScriptRoot)   # project root

if (-not (Get-Command mysql -ErrorAction SilentlyContinue)) {
    Write-Host "mysql.exe not found. Add MySQL's bin folder to PATH, e.g." -ForegroundColor Red
    Write-Host '  $env:Path += ";C:\Program Files\MySQL\MySQL Server 8.0\bin"' -ForegroundColor Yellow
    exit 1
}

$secure = Read-Host "MySQL password for '$User'" -AsSecureString
$bstr   = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
$env:MYSQL_PWD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
$ErrorActionPreference = "Continue"

try {
    foreach ($file in (Get-ChildItem "sql" -Filter "*.sql" | Sort-Object Name)) {
        Write-Host "`n=== Running $($file.Name) ===" -ForegroundColor Cyan
        $output = mysql -u $User --table -e "source sql/$($file.Name)" 2>&1
        $output | ForEach-Object { Write-Host $_ }
        if ($LASTEXITCODE -ne 0 -or ($output | Select-String -Pattern "ERROR" -Quiet)) {
            Write-Host "`nStopped: $($file.Name) reported an error." -ForegroundColor Red
            exit 1
        }
    }
    Write-Host "`nAll scripts finished successfully." -ForegroundColor Green
}
finally {
    Remove-Item Env:MYSQL_PWD -ErrorAction SilentlyContinue
}
