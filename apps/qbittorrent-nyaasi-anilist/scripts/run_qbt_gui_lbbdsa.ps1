param(
    [Parameter(Mandatory=$true)][string]$QbtExe,
    [Parameter(Mandatory=$true)][string]$OutDir,
    [string]$GuiExe = ""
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

function Run-QbtSearch([IntPtr]$Hwnd, [string]$Query, [int]$WaitSec, [string]$OutPng, [switch]$SortByName) {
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
    [Win32Helper]::SetForegroundWindow($Hwnd) | Out-Null
    [Win32Helper]::LeftClick(425, 206)
    Start-Sleep -Milliseconds 400
    [Win32Helper]::LeftClick(425, 228)
    Start-Sleep -Milliseconds 600
    if ($SortByName) {
        [Win32Helper]::LeftClick(120, 238)
        Start-Sleep -Milliseconds 800
    }
    Start-Sleep -Seconds 1
    Capture-Screen $OutPng
}

$videoPath = Join-Path $OutDir "qbt_lbbdsa_gui_recording.mp4"
$ffmpegCmd = Get-Command ffmpeg -ErrorAction SilentlyContinue
$ffmpegProc = $null
if ($ffmpegCmd) {
    Write-Host "[VIDEO] Starting ffmpeg gdigrab desktop recording -> $videoPath"
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $ffmpegCmd.Source
    $psi.Arguments = "-y -f gdigrab -framerate 4 -i desktop -vf pad=ceil(iw/2)*2:ceil(ih/2)*2 -c:v libx264 -preset ultrafast -crf 26 -pix_fmt yuv420p -movflags +faststart `"$videoPath`""
    $psi.UseShellExecute = $false
    $psi.RedirectStandardInput = $true
    $psi.RedirectStandardError = $true
    $psi.RedirectStandardOutput = $true
    $psi.CreateNoWindow = $true
    $ffmpegProc = [System.Diagnostics.Process]::Start($psi)
    Start-Sleep -Seconds 2
}

try {
    # PART A: Live Windows qBittorrent v5.3.1 GUI Verification
    Write-Host "[GUI] Launching portable Windows qBittorrent: $QbtExe"
    $proc = Start-Process -FilePath $QbtExe -PassThru
    $hwnd = [IntPtr]::Zero
    for ($i = 0; $i -lt 90; $i++) {
        Start-Sleep -Milliseconds 500
        $proc.Refresh()
        if ($proc.HasExited) { throw "qBittorrent exited prematurely with code $($proc.ExitCode)" }
        if ($proc.MainWindowHandle -ne [IntPtr]::Zero) { $hwnd = $proc.MainWindowHandle; break }
    }
    if ($hwnd -eq [IntPtr]::Zero) { throw "Timed out waiting for qBittorrent main window handle." }

    [Win32Helper]::ShowWindow($hwnd, 3) | Out-Null
    [Win32Helper]::SetForegroundWindow($hwnd) | Out-Null
    Start-Sleep -Seconds 4
    Capture-Screen (Join-Path $OutDir "01_qbt_main_window.png")

    [Win32Helper]::SetForegroundWindow($hwnd) | Out-Null
    [Win32Helper]::LeftClick(152, 100)
    Start-Sleep -Seconds 2

    Run-QbtSearch $hwnd "erai-raws | subsplease | toonshub | varyg 1080p -al -batch -f 07-12-2026 -t 06-12-2026" 16 (Join-Path $OutDir "02_qbt_dec6_7_with_al.png")
    Run-QbtSearch $hwnd "erai-raws | subsplease | toonshub | varyg 1080p -al -batch -f 06-12-2026 -t 05-12-2026" 18 (Join-Path $OutDir "03_qbt_dec5_6_with_al.png")
    Run-QbtSearch $hwnd "erai-raws | subsplease | toonshub | varyg 1080p -batch -f 06-12-2026 -t 05-12-2026" 16 (Join-Path $OutDir "04_qbt_dec5_6_no_al.png") -SortByName
    Run-QbtSearch $hwnd "subsplease 1080p -al -f 05-11-2026 -t 01-11-2026" 18 (Join-Path $OutDir "05_qbt_deep_30d_bisect_al.png")
    Run-QbtSearch $hwnd "subsplease 1080p -f 99-99-2026" 6 (Join-Path $OutDir "06_qbt_alarm_invalid_date.png")

    & taskkill /F /T /IM qbittorrent.exe 2>$null | Out-Null
    Start-Sleep -Seconds 2

    # PART B: Live Self-Contained Native Desktop Control Center (NyaasiControlCenter.exe — ZERO Browser!)
    if ($GuiExe -and (Test-Path $GuiExe)) {
        Write-Host "[GUI] Launching self-contained native NyaasiControlCenter.exe: $GuiExe"
        $guiProc = Start-Process -FilePath $GuiExe -PassThru
        $ghwnd = [IntPtr]::Zero
        for ($i = 0; $i -lt 60; $i++) {
            Start-Sleep -Milliseconds 500
            $guiProc.Refresh()
            if ($guiProc.HasExited) { throw "NyaasiControlCenter.exe exited prematurely with code $($guiProc.ExitCode)" }
            if ($guiProc.MainWindowHandle -ne [IntPtr]::Zero) { $ghwnd = $guiProc.MainWindowHandle; break }
        }
        if ($ghwnd -eq [IntPtr]::Zero) { throw "Timed out waiting for NyaasiControlCenter.exe window handle." }

        [Win32Helper]::ShowWindow($ghwnd, 3) | Out-Null
        [Win32Helper]::SetForegroundWindow($ghwnd) | Out-Null
        Start-Sleep -Seconds 6
        Capture-Screen (Join-Path $OutDir "07_gui_overview.png")

        # Click Search & Display tab in left sidebar (~x=110, y=155)
        [Win32Helper]::LeftClick(110, 155)
        Start-Sleep -Seconds 2
        Capture-Screen (Join-Path $OutDir "08_gui_search_settings.png")

        # Click Title Tester & Doctor tab (~x=110, y=340)
        [Win32Helper]::LeftClick(110, 340)
        Start-Sleep -Seconds 2
        Capture-Screen (Join-Path $OutDir "09_gui_tester_doctor.png")

        # Click Centralized Logs tab (~x=110, y=380)
        [Win32Helper]::LeftClick(110, 380)
        Start-Sleep -Seconds 2
        Capture-Screen (Join-Path $OutDir "10_gui_centralized_logs.png")

        & taskkill /F /T /IM NyaasiControlCenter.exe 2>$null | Out-Null
        Start-Sleep -Seconds 2
    }
}
finally {
    $ErrorActionPreference = "Continue"
    Write-Host "[GUI] Executing strict process-tree teardown..."
    if (Get-Process -Name qbittorrent -ErrorAction SilentlyContinue) { & taskkill /F /T /IM qbittorrent.exe 2>$null | Out-Null }
    if (Get-Process -Name NyaasiControlCenter -ErrorAction SilentlyContinue) { & taskkill /F /T /IM NyaasiControlCenter.exe 2>$null | Out-Null }
    Start-Sleep -Seconds 2
    Write-Host "[GUI] All GUI processes terminated cleanly."

    if ($ffmpegProc -ne $null) {
        try {
            if (-not $ffmpegProc.HasExited) {
                $ffmpegProc.StandardInput.WriteLine("q")
                $ffmpegProc.StandardInput.Flush()
                if (-not $ffmpegProc.WaitForExit(15000)) { $ffmpegProc.Kill() }
            }
        } catch {
            try { $ffmpegProc.Kill() } catch {}
        }
        if (Test-Path $videoPath) {
            $vsz = (Get-Item $videoPath).Length
            Write-Host "[VIDEO] Saved MP4 recording: $videoPath ($vsz bytes)"
        }
    }
}
