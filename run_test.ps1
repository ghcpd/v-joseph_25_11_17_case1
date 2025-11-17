# Start server
$p = Start-Process -FilePath python -ArgumentList 'app.py' -PassThru
Write-Host "Server started (PID: $($p.Id)). Waiting for port 5003..."

# Wait for port
for ($i=0; $i -lt 15; $i++) {
    try {
        $resp = Invoke-WebRequest -Uri 'http://127.0.0.1:5003/api/v1/items' -UseBasicParsing -TimeoutSec 2
        Write-Host "Port ready"
        break
    } catch {
        Start-Sleep -Seconds 1
    }
}

# Basic tests
try {
    $r = Invoke-WebRequest -Method Post -Uri 'http://127.0.0.1:5003/api/v1/items' -Body (ConvertTo-Json @{name='TestItem'; quantity=1}) -ContentType 'application/json' -UseBasicParsing
    Write-Host "POST status: $($r.StatusCode)"
    $data = $r.Content | ConvertFrom-Json
    $id = $data.id

    # Update item (simulate UI edit)
    $update = @{name='TestItemUpdated'; quantity=2; location='UPD'} | ConvertTo-Json
    $rUpd = Invoke-WebRequest -Method Put -Uri "http://127.0.0.1:5003/api/v1/items/$id" -Body $update -ContentType 'application/json' -UseBasicParsing
    Write-Host "PUT status: $($rUpd.StatusCode)"

    $r2 = Invoke-WebRequest -Uri "http://127.0.0.1:5003/api/v1/items/$id" -UseBasicParsing
    $obj = $r2.Content | ConvertFrom-Json
    Write-Host "GET after update: name=$($obj.name), qty=$($obj.quantity), location=$($obj.location)"

    Invoke-WebRequest -Method Delete -Uri "http://127.0.0.1:5003/api/v1/items/$id" -UseBasicParsing
    Write-Host "DELETE executed"

    Write-Host 'E2E tests completed successfully'
} catch {
    Write-Host "Test failed: $_"
} finally {
    Stop-Process -Id $p.Id -Force
    Write-Host 'Server stopped.'
}
