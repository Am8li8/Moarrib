# install_extension.ps1 - Moarrib browser extension helper - Malek ElMasry (Am8li8)
# Opens the install guide in the user's DEFAULT browser (as set in Windows) and the
# extension folder in Explorer, and copies the browser's extensions-page address to the
# clipboard. (Browsers refuse to open chrome:// pages when launched by another program,
# so the guide asks the user to paste the address into the address bar.)
# (ASCII only on purpose: Windows PowerShell 5.1 reads BOM-less files as ANSI.)

$ErrorActionPreference = 'SilentlyContinue'

$ext   = Split-Path -Parent $MyInvocation.MyCommand.Path
$guide = Join-Path $ext 'install_guide.html'

# 2) find the default browser: https handler chosen by the user in Windows
$progId = $null
foreach ($scheme in 'https', 'http') {
    $progId = (Get-ItemProperty "HKCU:\Software\Microsoft\Windows\Shell\Associations\UrlAssociations\$scheme\UserChoice").ProgId
    if ($progId) { break }
}

$exe = $null
if ($progId) {
    $cmd = (Get-Item "Registry::HKEY_CLASSES_ROOT\$progId\shell\open\command").GetValue('')
    if ($cmd) {
        $cmd = [Environment]::ExpandEnvironmentVariables($cmd)
        if     ($cmd -match '^\s*"([^"]+)"') { $exe = $Matches[1] }
        elseif ($cmd -match '^\s*(\S+)')     { $exe = $Matches[1] }
    }
    if ($exe -and -not (Test-Path -LiteralPath $exe)) { $exe = $null }
}

# 3) which browser family is it?
$kind = 'unknown'
switch -Regex ($progId) {
    '^Chrom'   { $kind = 'chrome';  break }   # ChromeHTML, ChromiumHTM, Chrome Beta/Dev/Canary
    '^MSEdge'  { $kind = 'edge';    break }
    '^Brave'   { $kind = 'brave';   break }
    '^Opera'   { $kind = 'opera';   break }
    '^Vivaldi' { $kind = 'vivaldi'; break }
    '^Firefox' { $kind = 'firefox'; break }
}
$pages = @{
    chrome  = 'chrome://extensions'
    edge    = 'edge://extensions'
    brave   = 'brave://extensions'
    opera   = 'opera://extensions'
    vivaldi = 'vivaldi://extensions'
}

# 4) put the extensions-page address on the clipboard (user pastes it in the address bar)
$addr = 'chrome://extensions'
if ($pages.ContainsKey($kind)) { $addr = $pages[$kind] }
try { Set-Clipboard -Value $addr } catch { }

# 5) open the guide in the default browser
$guideUri = ([Uri]$guide).AbsoluteUri + '?b=' + $kind
if ($exe) {
    Start-Process -FilePath $exe -ArgumentList ('"' + $guideUri + '"')
} else {
    Start-Process -FilePath $guide   # let Windows pick the default handler
}

# 6) open the extension folder in Explorer
Start-Process -FilePath 'explorer.exe' -ArgumentList ('"' + $ext + '"')
