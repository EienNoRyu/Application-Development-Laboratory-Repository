param(
    [Parameter(Mandatory=$true)][string]$QbtExe,
    [Parameter(Mandatory=$true)][string]$OutDir
)

$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

Add-Type @"
using System;
using System.Runtime.InteropServices;
public class Win32Helper {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);
    [StructLayout(LayoutKind.Sequential)] public struct RECT {
        public int Left; public int Top; public int Right; public int Bottom;
    }
}
"@

function Capture-Screen([string]$Path) {
    $bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap($bounds.Width, $bounds.Height)
    $gfx = [System.Drawing.Graphics]::FromImage($bmp)
    $gfx.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
    $bmp.Save($Path, [System.Drawing.Imaging.ImageFormat]::Png)
    $gfx.Dispose()
    $bmp.Dispose()
    Write-Host "[GUI] Saved screenshot: $Path ($($bounds.Width)x$($bounds.Height))"
}

Write-Host "[GUI] Launching portable Windows qBittorrent: $QbtExe"
$proc = Start-Process -FilePath $QbtExe -PassThru

try {
    # Wait for main window handle (up to 45s)
    $hwnd = [IntPtr]::Zero
    for ($i = 0; $i -lt 90; $i++) {
        Start-Sleep -Milliseconds 500
        $proc.Refresh()
        if ($proc.HasExited) { throw "qBittorrent exited prematurely with code $($proc.ExitCode)" }
        if ($proc.MainWindowHandle -ne [IntPtr]::Zero) {
            $hwnd = $proc.MainWindowHandle
            break
        }
    }
    if ($hwnd -eq [IntPtr]::Zero) {
        throw "Timed out waiting for qBittorrent main window handle."
    }

    # Maximize & bring to foreground
    [Win32Helper]::ShowWindow($hwnd, 3) | Out-Null
    [Win32Helper]::SetForegroundWindow($hwnd) | Out-Null
    Start-Sleep -Seconds 4

    # Screenshot 1: Initial main window (Search tab should be enabled via qBittorrent.ini)
    Capture-Screen (Join-Path $OutDir "01_qbt_main_window.png")

    # Switch to Search tab via Alt+V -> Search or Ctrl+F (in qBittorrent, Ctrl+F focuses Search tab when enabled)
    [Win32Helper]::SetForegroundWindow($hwnd) | Out-Null
    Start-Sleep -Milliseconds 500
    [System.Windows.Forms.SendKeys]::SendWait("^f")
    Start-Sleep -Seconds 2

    # Run Complex Query 1 (No -al): erai-raws | subsplease | toonshub | varyg 1080p -batch -f 06-12-2026 -t 05-12-2026
    [System.Windows.Forms.Clipboard]::SetText("erai-raws | subsplease | toonshub | varyg 1080p -batch -f 06-12-2026 -t 05-12-2026")
    [System.Windows.Forms.SendKeys]::SendWait("^a")
    Start-Sleep -Milliseconds 200
    [System.Windows.Forms.SendKeys]::SendWait("^v")
    Start-Sleep -Milliseconds 300
    [System.Windows.Forms.SendKeys]::SendWait("{ENTER}")
    Write-Host "[GUI] Submitted Query 1 (no -al); waiting 12s for live Nyaa.si results..."
    Start-Sleep -Seconds 12
    Capture-Screen (Join-Path $OutDir "02_qbt_search_no_al.png")

    # Run Complex Query 2 (With -al): erai-raws | subsplease | toonshub | varyg 1080p -al -batch -f 06-12-2026 -t 05-12-2026
    [Win32Helper]::SetForegroundWindow($hwnd) | Out-Null
    [System.Windows.Forms.SendKeys]::SendWait("^f")
    Start-Sleep -Milliseconds 500
    [System.Windows.Forms.Clipboard]::SetText("erai-raws | subsplease | toonshub | varyg 1080p -al -batch -f 06-12-2026 -t 05-12-2026")
    [System.Windows.Forms.SendKeys]::SendWait("^a")
    Start-Sleep -Milliseconds 200
    [System.Windows.Forms.SendKeys]::SendWait("^v")
    Start-Sleep -Milliseconds 300
    [System.Windows.Forms.SendKeys]::SendWait("{ENTER}")
    Write-Host "[GUI] Submitted Query 2 (with -al); waiting 14s for live AniList-filtered results..."
    Start-Sleep -Seconds 14
    Capture-Screen (Join-Path $OutDir "03_qbt_search_with_al.png")
}
finally {
    Write-Host "[GUI] Executing strict process-tree teardown (taskkill /F /T /IM qbittorrent.exe)..."
    & taskkill /F /T /IM qbittorrent.exe 2>$null | Out-Null
    Start-Sleep -Seconds 2
    Write-Host "[GUI] qBittorrent terminated cleanly."
}
