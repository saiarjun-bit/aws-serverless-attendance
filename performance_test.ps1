$region = "ap-southeast-2"
$inputBucket = "aws-attendance-in-2462507"
$outputBucket = "aws-attendance-out-2462507"

function Test-Latency($label) {

    $timestamp = [DateTime]::UtcNow.ToString("yyyyMMddHHmmssfff")
    $file = "$label-$timestamp.csv"

    Write-Host ""
    Write-Host "Starting $label test..." -ForegroundColor Cyan

    $timer = [System.Diagnostics.Stopwatch]::StartNew()

    aws s3 cp samples/attendance.csv "s3://$inputBucket/$file" --region $region

    if ($LASTEXITCODE -ne 0) {
        throw "File upload failed"
    }

    $found = $false

    do {

        $result = aws s3 ls "s3://$outputBucket/$file-" --region $region

        if ($LASTEXITCODE -ne 0) {
            throw "Unable to check output bucket"
        }

        if ($result -match "\.json") {
            $found = $true
            break
        }

        if ($timer.Elapsed.TotalSeconds -gt 120) {
            break
        }

        Start-Sleep -Milliseconds 500

    } while ($true)

    $timer.Stop()

    if (-not $found) {
        throw "Summary not detected within 120 seconds. Check CloudWatch logs."
    }

    $milliseconds = [Math]::Round(
        $timer.Elapsed.TotalMilliseconds, 2
    )

    $seconds = [Math]::Round(
        $timer.Elapsed.TotalSeconds, 3
    )

    Write-Host "Summary generated successfully!" -ForegroundColor Green
    Write-Host "Output: $result"
    Write-Host "$label Latency: $milliseconds ms" -ForegroundColor Yellow
    Write-Host "$label Latency: $seconds seconds" -ForegroundColor Yellow
}

Clear-Host

Write-Host "========================================"
Write-Host " AWS SERVERLESS PERFORMANCE TEST"
Write-Host "========================================"
Write-Host "Function : attendance-processor"
Write-Host "Region   : ap-southeast-2"
Write-Host "Memory   : 128 MB"
Write-Host "========================================"

Test-Latency "Cold"

Test-Latency "Warm"

Write-Host ""
Write-Host "========================================"
Write-Host " PERFORMANCE TEST COMPLETED" -ForegroundColor Green
Write-Host "========================================"