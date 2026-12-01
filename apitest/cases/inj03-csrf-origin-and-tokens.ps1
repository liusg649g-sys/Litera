# INJ-03: check each missing or invalid write credential against the API contract.
. "$PSScriptRoot\..\lib\common.ps1"
. "$PSScriptRoot\..\lib\fixtures.ps1"
$global:CaseName = 'inj03-csrf-origin-and-tokens'
$c = Require-AccountA

function Check-Rejection {
    param([string]$Name, $Response, [string]$ExpectedCode)
    Check "$Name -> 403" $Response.Status 403
    $code = ''
    try { $code = ($Response.Text | ConvertFrom-Json).error.code } catch { }
    Check "$Name error code" $code $ExpectedCode
}

$id = $null
$payload = $null
$pdf = New-Variant (Fixture-Path 'normal.pdf') ([guid]::NewGuid().ToString('N').Substring(0, 6))
try {
    $up = Upload-Pdf $c $pdf
    if ($up.Status -ne 201) { throw "fixture upload failed: HTTP $($up.Status)" }
    $id = ($up.Text | ConvertFrom-Json).id
    $before = Api-Req $c 'GET' "/documents/$id"
    if ($before.Status -ne 200) { throw "fixture read failed: HTTP $($before.Status)" }
    $original = $before.Text | ConvertFrom-Json
    $payload = Write-JsonTmp @{ title = "Changed $id"; version = $original.version }
    $request = @('-X', 'PATCH', '-b', $c.Jar, '-H', 'Content-Type: application/json',
        '--data-binary', "@$payload", "$script:Base/documents/$id")

    $missingOrigin = Invoke-Curl ($request + @('-H', "x-csrf-token: $($c.Csrf)"))
    Check-Rejection 'missing Origin' $missingOrigin 'INVALID_ORIGIN'

    $wrongOrigin = Invoke-Curl ($request + @('-H', 'Origin: https://other.example', '-H', "x-csrf-token: $($c.Csrf)"))
    Check-Rejection 'invalid Origin' $wrongOrigin 'INVALID_ORIGIN'

    $missingCsrf = Invoke-Curl ($request + @('-H', "Origin: $script:Origin"))
    Check-Rejection 'missing CSRF token' $missingCsrf 'INVALID_CSRF_TOKEN'

    $after = Api-Req $c 'GET' "/documents/$id"
    Check 'document still readable' $after.Status 200
    $saved = $after.Text | ConvertFrom-Json
    Check 'title unchanged' $saved.title $original.title
    Check 'version unchanged' $saved.version $original.version
} finally {
    if ($payload) { Remove-Item -LiteralPath $payload -Force -ErrorAction SilentlyContinue }
    Remove-Item -LiteralPath $pdf -Force -ErrorAction SilentlyContinue
    Remove-Doc $c $id
}
Complete-Case
