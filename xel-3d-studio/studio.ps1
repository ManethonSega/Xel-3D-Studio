# Xel 3D Studio, local MCP stdio. Windows PowerShell 5.1. No network or child processes.
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3
$utf8 = New-Object System.Text.UTF8Encoding($false)
[Console]::InputEncoding = $utf8
[Console]::OutputEncoding = $utf8
$culture = [Globalization.CultureInfo]::InvariantCulture
$uri = 'ui://xel-3d-studio/plate-v1.html'
$mime = 'text/html;profile=mcp-app'
$template = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'plate.step.in')).Replace([string][char]13,"")
$view = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'workspace.html'))
$jobs = @{}
$payloads = @{}
$ui = @{ui=@{resourceUri=$uri}}
$appOnly = @{ui=@{visibility=@('app')}}
$jobId = @{type='string';pattern='^[a-f0-9]{32}$'}
function New-Tool($name,$description,$properties,$required,$meta,$readOnly) {
    return @{name=$name;description=$description;inputSchema=@{type='object';properties=$properties
        required=$required;additionalProperties=$false};_meta=$meta
        annotations=@{readOnlyHint=$readOnly;destructiveHint=$false;openWorldHint=$false}}
}
$tools = @(
    New-Tool 'show_plate' 'Open the interactive 80 x 50 x 6 mm plate. Choose a through-hole diameter in mm. The view advances the build.' @{
        diameter=@{type='number';minimum=2;maximum=40;default=8}
    } @() $ui $false
    New-Tool 'plate_job' 'Read progress or run one stage. Pause, resume or cancel between stages. Session only.' @{
        job_id=$jobId;action=@{type='string';enum=@('status','advance','pause','resume','cancel')}
    } @('job_id','action') @{} $false
    New-Tool 'plate_file' 'Get the completed STEP for host download.' @{job_id=$jobId} @('job_id') $appOnly $true
    New-Tool 'reopen_plate' 'Reopen the unchanged STEP exported by this build.' @{
        job_id=$jobId;blob=@{type='string';maxLength=65536}
    } @('job_id','blob') $appOnly $true
)

function New-PlateStep([double]$diameter) {
    # Two circular rims, the bore surface, seam vertices and both planar trim curves.
    $r = $diameter / 2.0
    $v = $r * [Math]::Sqrt(3)
    $values = @{r=$r;left=40-$r;up=25+$v;half=40+$r/2;upper=25+$v/2
                right=40+2*$r;lower=25-$v/2;down=25-$v}
    $s = $template
    foreach ($key in $values.Keys) {
        $s = $s.Replace('{'+$key+'}',([double]$values[$key]).ToString('0.0#############',$culture))
    }
    return $s
}

function Read-PlateStep([string]$text,[double]$diameter) {
    # Deliberately narrow STEP reader. Only this known, single-body topology is accepted.
    if (!$text.StartsWith('ISO-10303-21;') -or !$text.TrimEnd().EndsWith('END-ISO-10303-21;') -or
        [regex]::Matches($text,'MANIFOLD_SOLID_BREP\(').Count -ne 1 -or
        [regex]::Matches($text,'ADVANCED_FACE\(').Count -ne 7) { throw 'Unexpected STEP structure' }
    $walls = [regex]::Matches($text,"(CYLINDRICAL_SURFACE|CIRCLE)\('',#\d+,([0-9.]+)\);")
    if ($walls.Count -ne 3) { throw 'Expected a bore and two rims' }
    foreach ($surface in $walls) {
        $measured = 2 * [double]::Parse($surface.Groups[2].Value,$culture)
        if ([Math]::Abs($measured - $diameter) -gt 0.000001) { throw 'Diameter mismatch' }
    }
    $corners = [regex]::Matches($text,"CARTESIAN_POINT\('',\((-?40\.),(-?25\.),(-?3\.)\)\);")
    $unique = @($corners | ForEach-Object { $_.Value } | Sort-Object -Unique)
    if ($unique.Count -ne 8) { throw 'Plate corners are missing' }
    $vol = (80*50 - [Math]::PI * $measured * $measured / 4) * 6
    return @{solids=1;hole=$measured;size=@(80,50,6);volume=[Math]::Round($vol,5)}
}

function Invoke-PlateTool($params) {
    $a = if ($params.PSObject.Properties['arguments']) { $params.arguments } else { $null }
    $tool = $params.name
    $extra = @{}
    if ($tool -eq 'show_plate') {
        $d = 8.0
        if ($null -ne $a -and $a.PSObject.Properties['diameter']) {
            if ($a.diameter -isnot [decimal] -and $a.diameter -isnot [double] -and $a.diameter -isnot [long] -and $a.diameter -isnot [int]) {
                throw 'Enter a diameter in millimeters'
            }
            $d = [double]$a.diameter
        }
        if ([double]::IsNaN($d) -or $d -lt 2 -or $d -gt 40) { throw 'Use a hole from 2 to 40 mm' }
        if ($jobs.Count -ge 32) {
            $old = $jobs.Values | Where-Object { $_.state -in @('complete','cancelled') } |
                Sort-Object created | Select-Object -First 1
            if (!$old) { throw 'Finish or cancel an existing build first' }
            $jobs.Remove($old.id)
            $payloads.Remove($old.id)
        }
        $id = [guid]::NewGuid().ToString('N')
        $job = @{id=$id;diameter=[Math]::Round($d,3);size=@(80,50,6);percent=0
                 state='running';stage='Ready to build';created=[DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()}
        $jobs[$id] = $job
    } else {
        $id = [string]$a.job_id
        if (!$jobs.ContainsKey($id)) { throw 'Job expired. Open a new plate.' }
        $job = $jobs[$id]
        if ($tool -eq 'plate_job') {
            if ($a.action -ne 'status' -and $job.state -in @('complete','cancelled')) { throw 'Job has ended' }
            switch ($a.action) {
                status {}
                pause { $job.state='paused' }
                resume { $job.state='running' }
                cancel { $job.state='cancelled'; $payloads.Remove($id) }
                advance {
                    if ($job.state -ne 'running') { throw 'Resume before advancing' }
                    switch ($job.percent) {
                        0 {
                            $job.edgeClearance = 25.0 - $job.diameter / 2.0
                            $job.percent=25; $job.stage='Dimensions checked'
                        }
                        25 {
                            $payloads[$id] = New-PlateStep $job.diameter
                            $job.percent=50; $job.stage='Solid generated'
                        }
                        50 {
                            $job.readback = Read-PlateStep $payloads[$id] $job.diameter
                            $job.percent=75; $job.stage='Bore measured'
                        }
                        75 {
                            $bytes = $utf8.GetBytes($payloads[$id])
                            $sha = [Security.Cryptography.SHA256]::Create()
                            try { $job.sha256 = [BitConverter]::ToString($sha.ComputeHash($bytes)).Replace('-','').ToLowerInvariant() }
                            finally { $sha.Dispose() }
                            $job.percent=100; $job.stage='STEP checked'; $job.state='complete'
                        }
                    }
                }
                default { throw 'Invalid build action' }
            }
        } elseif ($tool -in @('plate_file','reopen_plate')) {
            if ($job.state -ne 'complete') { throw 'Finish the build first' }
            if ($tool -eq 'plate_file') {
                $extra = @{filename=('Xel-plate-'+$job.diameter.ToString($culture)+'mm.step')
                           blob=[Convert]::ToBase64String($utf8.GetBytes($payloads[$id]))}
            } else {
                if ($a.blob.Length -gt 65536) { throw 'File too large' }
                $incoming = [Convert]::FromBase64String($a.blob)
                $file = $utf8.GetString($incoming)
                if (![string]::Equals($file,$payloads[$id],[StringComparison]::Ordinal)) {
                    throw 'Select the original STEP file from this build.'
                }
                $job.reopened = Read-PlateStep $file $job.diameter
            }
        } else { throw 'Unknown tool' }
    }
    $summary = "Plate $id, hole $($job.diameter) mm, $($job.stage) ($($job.percent)%), $($job.state)"
    if ($job.ContainsKey('reopened')) { $summary += '. Downloaded STEP reopened and measured.' }
    return @{content=@(@{type='text';text=$summary});structuredContent=$job;_meta=$extra}
}

function Invoke-XelRequest($request) {
    switch -CaseSensitive ($request.method) {
        'initialize' {
            $version = $request.params.protocolVersion
            if ($version -notin @('2024-11-05','2025-03-26','2025-06-18','2025-11-25','2026-07-28')) {
                $version = '2025-11-25'
            }
            return @{protocolVersion=$version;capabilities=@{tools=@{};resources=@{}}
                     serverInfo=@{name='xel-3d-studio';version='0.1.0'}}
        }
        'ping' { return @{} }
        'resources/templates/list' { return @{resourceTemplates=@()} }
        'resources/list' { return @{resources=@(@{uri=$uri;name='Xel plate';mimeType=$mime})} }
        'resources/read' {
            if ($request.params.uri -cne $uri) { throw 'Unknown resource' }
            return @{contents=@(@{uri=$uri;mimeType=$mime;text=$view;_meta=@{ui=@{prefersBorder=$true}}})}
        }
        'tools/list' { return @{tools=$tools} }
        'tools/call' {
            try { return Invoke-PlateTool $request.params }
            catch { return @{isError=$true;content=@(@{type='text';text=$_.Exception.Message})} }
        }
        default { throw 'Unknown method' }
    }
}

while ($null -ne ($line = [Console]::ReadLine())) {
    $answer = @{jsonrpc='2.0';id=$null}
    try {
        $request = ConvertFrom-Json -InputObject $line
        if (!$request.PSObject.Properties['id']) { continue }
        $answer.id = $request.id
        $answer.result = Invoke-XelRequest $request
    } catch {
        $code = if ($_.Exception.Message -eq 'Unknown method') { -32601 } else { -32602 }
        $answer.error = @{code=$code;message=$_.Exception.Message}
    }
    [Console]::WriteLine((ConvertTo-Json -InputObject $answer -Depth 20 -Compress))
}
