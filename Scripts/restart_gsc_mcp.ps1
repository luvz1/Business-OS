# Kill any stale gsc processes
Get-CimInstance Win32_Process -Filter "Name='node.exe'" | Where-Object { $_.CommandLine -match "gsc" -or $_.CommandLine -match "suganthan" } | ForEach-Object {
    Write-Output "Killing stale PID $($_.ProcessId): $($_.CommandLine)"
    Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
}

# Verify the oauth-token.json exists
$tokenPath = "$env:USERPROFILE\.gsc-mcp\oauth-token.json"
if (Test-Path $tokenPath) {
    Write-Output "Token file exists at: $tokenPath"
    $token = Get-Content $tokenPath | ConvertFrom-Json
    Write-Output "Token has refresh_token: $($null -ne $token.refresh_token)"
    Write-Output "Token expiry: $((Get-Date -UnixTimeSeconds ($token.expiry_date/1000)))"

    # Quick API test - list sites
    $headers = @{
        "Authorization" = "Bearer $($token.access_token)"
        "Content-Type" = "application/json"
    }
    try {
        $response = Invoke-RestMethod -Uri "https://www.googleapis.com/webmasters/v3/sites" -Method Get -Headers $headers
        Write-Output "`nSites available in this account:"
        $response.siteEntry | ForEach-Object { Write-Output "  - $($_.siteUrl) (permission: $($_.permissionLevel))" }
    } catch {
        $reader = [System.IO.StreamReader]::new($_.Exception.Response.GetResponseStream())
        $errorBody = $reader.ReadToEnd()
        $reader.Close()
        Write-Output "API Error: $errorBody"
    }
} else {
    Write-Output "No token file found at: $tokenPath"
}
