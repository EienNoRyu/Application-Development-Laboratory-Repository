# Build & Installation Guide — Nyaa.si AniList Plugin & Control Center (`v4.1`)

This archive includes both the ready-to-use binaries (`nyaasi.py`, `NyaasiControlCenter.exe`) and the complete source code (`gui_host/NyaasiControlCenter.cpp`, `gui_host/resource.rc`, `gui_host/nyaasi_anilist.ico`) so you can audit or rebuild the native Windows executable from scratch.

---

## 1. Quick Installation (Pre-Built)

1. Copy `nyaasi.py` into your qBittorrent search plugin folder:
   - **Standard Windows install:** `%LOCALAPPDATA%\qBittorrent\nova3\engines\` (or `%APPDATA%\qBittorrent\nova3\engines\`)
   - **Portable qBittorrent:** `<qBittorrent>\profile\qBittorrent\data\nova3\engines\`
2. Place `NyaasiControlCenter.exe` in the same folder next to `nyaasi.py` (or anywhere on disk — it automatically locates `nyaasi.py` beside itself or inside qBittorrent's `nova3\engines` folder).
3. Double-click `NyaasiControlCenter.exe` to configure all 55 settings, manage AniList OAuth2 sync, test torrent titles, and inspect centralized logs in a native Windows desktop window (zero web browser required).

---

## 2. Building `NyaasiControlCenter.exe` from Source (Windows x64)

### Prerequisites
- **Windows 10 / 11 (64-bit)** with Microsoft Edge WebView2 Runtime (pre-installed on Windows 11 and modern Windows 10)
- **Visual Studio 2022 Build Tools** (Desktop development with C++ workload, providing `cl.exe` and `rc.exe`)
- **Python 3.10+** on `PATH` (for running `nyaasi.py`)
- **Microsoft.Web.WebView2 NuGet Package** (`1.0.2903.40` or newer)

### Step-by-Step Build Commands (PowerShell)

```powershell
# 1. Download and extract Microsoft.Web.WebView2 static SDK
$wvDir = "$PWD\wv2_sdk"
New-Item -ItemType Directory -Force -Path $wvDir | Out-Null
Invoke-WebRequest -Uri "https://www.nuget.org/api/v2/package/Microsoft.Web.WebView2/1.0.2903.40" `
  -OutFile "$wvDir\webview2.zip" -UseBasicParsing
Expand-Archive -Path "$wvDir\webview2.zip" -DestinationPath "$wvDir\pkg" -Force

# 2. Locate Visual Studio x64 Developer Environment
$vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
$vsPath  = & $vswhere -latest -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
$vcvars  = Join-Path $vsPath "VC\Auxiliary\Build\vcvars64.bat"

# 3. Compile Win32 icon/version resource (resource.rc -> resource.res) and link NyaasiControlCenter.exe
cmd /c @"
call "$vcvars" >nul
rc /nologo /fo "gui_host\resource.res" "gui_host\resource.rc"
cl /nologo /std:c++20 /O2 /EHsc /MT /DUNICODE /D_UNICODE ^
   /I"$wvDir\pkg\build\native\include" ^
   "gui_host\NyaasiControlCenter.cpp" ^
   "gui_host\resource.res" ^
   "$wvDir\pkg\build\native\x64\WebView2LoaderStatic.lib" ^
   user32.lib gdi32.lib ole32.lib shell32.lib shlwapi.lib advapi32.lib dwmapi.lib ^
   /link /SUBSYSTEM:WINDOWS /OUT:"NyaasiControlCenter.exe"
"@
```

### Verification
- Run `python nyaasi.py --doctor` to verify plugin health, Python runtime, config schema, and AniList cache status.
- Run `python nyaasi.py --test "[Erai-raws] Ao no Hako Season 2 - 09 [1080p].mkv"` to test sequel-aware AniList title matching.
- Launch `NyaasiControlCenter.exe` and verify the custom Nyaa.si + AniList icon in the window titlebar, taskbar, and Explorer.
