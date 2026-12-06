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
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int X, int Y);
    [DllImport("user32.dll")] public static extern void mouse_event(uint dwFlags, uint dx, uint dy, uint dwData, UIntPtr dwExtraInfo);
    public const uint MOUSEEVENTF_LEFTDOWN = 0x0002;
    public const uint MOUSEEVENTF_LEFTUP   = 0x0004;
    public static void LeftClick(int x, int y) {
        SetCursorPos(x, y);
        System.Threading.Thread.Sleep(150);
        mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, UIntPtr.Zero);
        System.Threading.Thread.Sleep(80);
        mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, UIntPtr.Zero);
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

function Run-QbtSearch([IntPtr]$Hwnd, [string]$Query, [int]$WaitSec, [string]$OutPng) {
    [Win32Helper]::SetForegroundWindow($Hwnd) | Out-Null
    [Win32Helper]::LeftClick(280, 132)
    Start-Sleep -Milliseconds 350
    [System.Windows.Forms.Clipboard]::SetText($Query)
    [System.Windows.Forms.SendKeys]::SendWait("^a")
    Start-Sleep -Milliseconds 150
    [System.Windows.Forms.SendKeys]::SendWait("^v")
    Start-Sleep -Milliseconds 250
    [System.Windows.Forms.SendKeys]::SendWait("{ENTER}")
    Write-Host "[GUI] Submitted: $Query (waiting ${WaitSec}s)..."
    Start-Sleep -Seconds $WaitSec
    # Switch "Search in:" dropdown at (425, 206) from "Torrent names only" -> "Everywhere" so all rows are visible!
    [Win32Helper]::SetForegroundWindow($Hwnd) | Out-Null
    [Win32Helper]::LeftClick(425, 206)
    Start-Sleep -Milliseconds 400
    [Win32Helper]::LeftClick(425, 228)
    Start-Sleep -Seconds 1
    Capture-Screen $OutPng
}

Write-Host "[GUI] Launching portable Windows qBittorrent: $QbtExe"
$proc = Start-Process -FilePath $QbtExe -PassThru

try {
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

    [Win32Helper]::ShowWindow($hwnd, 3) | Out-Null
    [Win32Helper]::SetForegroundWindow($hwnd) | Out-Null
    Start-Sleep -Seconds 4
    Capture-Screen (Join-Path $OutDir "01_qbt_main_window.png")

    # Click the "Search" tab directly at (152, 100)
    [Win32Helper]::SetForegroundWindow($hwnd) | Out-Null
    [Win32Helper]::LeftClick(152, 100)
    Start-Sleep -Seconds 2

    # 4 Complex Live Stress Searches inside real Windows qBittorrent v5.3.1 GUI
    Run-QbtSearch $hwnd "erai-raws | subsplease | toonshub | varyg 1080p -batch -f 06-12-2026 -t 30-11-2026" 16 (Join-Path $OutDir "02_qbt_7day_no_al.png")
    Run-QbtSearch $hwnd "erai-raws | subsplease | toonshub | varyg 1080p -al -batch -f 06-12-2026 -t 30-11-2026" 18 (Join-Path $OutDir "03_qbt_7day_with_al.png")
    Run-QbtSearch $hwnd "judas | ember | asw 1080p -al -f 06-12-2026 -t 01-11-2026" 16 (Join-Path $OutDir "04_qbt_judas_ember_asw_al.png")
    Run-QbtSearch $hwnd "subsplease 1080p -al -f 05-11-2026 -t 01-11-2026" 18 (Join-Path $OutDir "05_qbt_deep_30d_bisect_al.png")
    # Live Fail-Fast UI Alarm visual proof inside real Windows qBittorrent v5.3.1
    Run-QbtSearch $hwnd "subsplease 1080p -f 99-99-2026" 6 (Join-Path $OutDir "06_qbt_alarm_invalid_date.png")
}
finally {
    Write-Host "[GUI] Executing strict process-tree teardown (taskkill /F /T /IM qbittorrent.exe)..."
    & taskkill /F /T /IM qbittorrent.exe 2>$null | Out-Null
    Start-Sleep -Seconds 2
    Write-Host "[GUI] qBittorrent terminated cleanly."
}
