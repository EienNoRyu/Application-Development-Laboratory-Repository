// NyaasiControlCenter.cpp — Self-Contained Native Win32 + OS WebView2 Desktop Host
// Opens the Nyaa.si AniList Control Center v4.1 in a native dark Windows desktop window
// with ZERO external web browser, ZERO URL bar, ZERO browser tabs, and automatic
// Win32 Job Object child-process cleanup.
//
// Build (MSVC x64 with Microsoft.Web.WebView2 static loader):
//   cl /std:c++20 /O2 /EHsc /DUNICODE /D_UNICODE /I"<wv2>\build\native\include" ^
//      NyaasiControlCenter.cpp "<wv2>\build\native\x64\WebView2LoaderStatic.lib" ^
//      user32.lib ole32.lib shell32.lib shlwapi.lib advapi32.lib dwmapi.lib ^
//      /link /SUBSYSTEM:WINDOWS /OUT:NyaasiControlCenter.exe

#define WIN32_LEAN_AND_MEAN
#define IDI_APPICON 101
#include <windows.h>
#include <dwmapi.h>
#include <shellapi.h>
#include <shlobj.h>
#include <shlwapi.h>
#include <wincrypt.h>
#include <objbase.h>
#include <WebView2.h>

#include <atomic>
#include <cstdio>
#include <string>
#include <vector>

#pragma comment(lib, "user32.lib")
#pragma comment(lib, "gdi32.lib")
#pragma comment(lib, "ole32.lib")
#pragma comment(lib, "shell32.lib")
#pragma comment(lib, "shlwapi.lib")
#pragma comment(lib, "advapi32.lib")
#pragma comment(lib, "dwmapi.lib")

// Minimal COM callback template (zero WIL / ATL / WRL dependency!)
template <typename Interface, typename Arg1, typename Arg2, typename Fn>
class SimpleCallback final : public Interface {
public:
    explicit SimpleCallback(Fn fn) : m_ref(1), m_fn(std::move(fn)) {}
    ULONG STDMETHODCALLTYPE AddRef() override { return ++m_ref; }
    ULONG STDMETHODCALLTYPE Release() override {
        ULONG r = --m_ref;
        if (r == 0) delete this;
        return r;
    }
    HRESULT STDMETHODCALLTYPE QueryInterface(REFIID riid, void** ppv) override {
        if (!ppv) return E_POINTER;
        if (riid == IID_IUnknown || riid == __uuidof(Interface)) {
            *ppv = static_cast<Interface*>(this);
            AddRef();
            return S_OK;
        }
        *ppv = nullptr;
        return E_NOINTERFACE;
    }
    HRESULT STDMETHODCALLTYPE Invoke(Arg1 a1, Arg2 a2) override {
        return m_fn(a1, a2);
    }
private:
    std::atomic<ULONG> m_ref;
    Fn m_fn;
};

template <typename Interface, typename Arg1, typename Arg2, typename Fn>
Interface* MakeCallback(Fn fn) {
    return new SimpleCallback<Interface, Arg1, Arg2, Fn>(std::move(fn));
}

static ICoreWebView2Controller* g_controller = nullptr;
static ICoreWebView2* g_webview = nullptr;
static HANDLE g_job = nullptr;
static HANDLE g_pyProc = nullptr;
static std::wstring g_targetUrl;

static std::wstring RandomHexToken(size_t bytes = 16) {
    std::vector<BYTE> buf(bytes);
    HCRYPTPROV prov = 0;
    if (CryptAcquireContextW(&prov, nullptr, nullptr, PROV_RSA_FULL, CRYPT_VERIFYCONTEXT)) {
        CryptGenRandom(prov, static_cast<DWORD>(bytes), buf.data());
        CryptReleaseContext(prov, 0);
    } else {
        for (size_t i = 0; i < bytes; ++i) buf[i] = static_cast<BYTE>((GetTickCount64() + i * 31) & 0xFF);
    }
    static const wchar_t* hex = L"0123456789abcdef";
    std::wstring out;
    out.reserve(bytes * 2);
    for (BYTE b : buf) {
        out.push_back(hex[(b >> 4) & 0xF]);
        out.push_back(hex[b & 0xF]);
    }
    return out;
}

static bool FileExistsW(const std::wstring& path) {
    DWORD a = GetFileAttributesW(path.c_str());
    return (a != INVALID_FILE_ATTRIBUTES) && !(a & FILE_ATTRIBUTE_DIRECTORY);
}

static std::wstring FindNyaasiScript(int argc, LPWSTR* argv) {
    for (int i = 1; i + 1 < argc; ++i) {
        if (wcscmp(argv[i], L"--script") == 0 && FileExistsW(argv[i + 1])) {
            return argv[i + 1];
        }
    }
    wchar_t exePath[MAX_PATH] = {};
    GetModuleFileNameW(nullptr, exePath, MAX_PATH);
    PathRemoveFileSpecW(exePath);

    std::wstring beside = std::wstring(exePath) + L"\\nyaasi.py";
    if (FileExistsW(beside)) return beside;

    wchar_t appData[MAX_PATH] = {};
    if (SUCCEEDED(SHGetFolderPathW(nullptr, CSIDL_APPDATA, nullptr, 0, appData))) {
        std::wstring qbtPlugin = std::wstring(appData) + L"\\qBittorrent\\nova3\\engines\\nyaasi.py";
        if (FileExistsW(qbtPlugin)) return qbtPlugin;
    }
    wchar_t localAppData[MAX_PATH] = {};
    if (SUCCEEDED(SHGetFolderPathW(nullptr, CSIDL_LOCAL_APPDATA, nullptr, 0, localAppData))) {
        std::wstring qbtLocal = std::wstring(localAppData) + L"\\qBittorrent\\nova3\\engines\\nyaasi.py";
        if (FileExistsW(qbtLocal)) return qbtLocal;
    }
    return L"";
}

static bool LaunchBackendServer(const std::wstring& scriptPath, const std::wstring& token, std::wstring& outUrl, std::wstring& outErr) {
    SECURITY_ATTRIBUTES sa{};
    sa.nLength = sizeof(sa);
    sa.bInheritHandle = TRUE;

    HANDLE hRead = nullptr, hWrite = nullptr;
    if (!CreatePipe(&hRead, &hWrite, &sa, 0)) {
        outErr = L"Failed to create stdout pipe for nyaasi.py backend.";
        return false;
    }
    SetHandleInformation(hRead, HANDLE_FLAG_INHERIT, 0);

    g_job = CreateJobObjectW(nullptr, nullptr);
    if (g_job) {
        JOBOBJECT_EXTENDED_LIMIT_INFORMATION jeli{};
        jeli.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
        SetInformationJobObject(g_job, JobObjectExtendedLimitInformation, &jeli, sizeof(jeli));
    }

    std::wstring cmd = L"python.exe -u \"" + scriptPath + L"\" --gui-server --port 0 --token " + token;
    std::vector<wchar_t> cmdBuf(cmd.begin(), cmd.end());
    cmdBuf.push_back(L'\0');

    STARTUPINFOW si{};
    si.cb = sizeof(si);
    si.dwFlags = STARTF_USESTDHANDLES | STARTF_USESHOWWINDOW;
    si.hStdOutput = hWrite;
    si.hStdError = hWrite;
    si.wShowWindow = SW_HIDE;

    PROCESS_INFORMATION pi{};
    BOOL ok = CreateProcessW(
        nullptr, cmdBuf.data(), nullptr, nullptr, TRUE,
        CREATE_NO_WINDOW, nullptr, nullptr, &si, &pi
    );
    CloseHandle(hWrite);

    if (!ok) {
        CloseHandle(hRead);
        outErr = L"Could not launch python.exe. Ensure Python 3 is installed and on PATH.";
        return false;
    }

    if (g_job) AssignProcessToJobObject(g_job, pi.hProcess);
    g_pyProc = pi.hProcess;
    CloseHandle(pi.hThread);

    // Read lines until "READY http://127.0.0.1:<port>/?token=..."
    std::string acc;
    char buf[512];
    DWORD startTick = GetTickCount();
    while (GetTickCount() - startTick < 15000) {
        DWORD avail = 0;
        if (PeekNamedPipe(hRead, nullptr, 0, nullptr, &avail, nullptr) && avail > 0) {
            DWORD rd = 0;
            if (ReadFile(hRead, buf, sizeof(buf) - 1, &rd, nullptr) && rd > 0) {
                buf[rd] = '\0';
                acc.append(buf, rd);
                size_t pos = acc.find("READY http://");
                if (pos != std::string::npos) {
                    size_t nl = acc.find('\n', pos);
                    if (nl != std::string::npos) {
                        std::string line = acc.substr(pos + 6, nl - (pos + 6));
                        while (!line.empty() && (line.back() == '\r' || line.back() == ' ')) line.pop_back();
                        int wlen = MultiByteToWideChar(CP_UTF8, 0, line.c_str(), -1, nullptr, 0);
                        outUrl.resize(wlen > 0 ? wlen - 1 : 0);
                        MultiByteToWideChar(CP_UTF8, 0, line.c_str(), -1, outUrl.data(), wlen);
                        CloseHandle(hRead);
                        return true;
                    }
                }
            }
        } else {
            DWORD ec = STILL_ACTIVE;
            if (GetExitCodeProcess(g_pyProc, &ec) && ec != STILL_ACTIVE) {
                break;
            }
            Sleep(40);
        }
    }
    CloseHandle(hRead);
    outErr = L"Timed out waiting for nyaasi.py --gui-server to report READY.";
    return false;
}

static LRESULT CALLBACK WndProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam) {
    switch (msg) {
        case WM_SIZE:
            if (g_controller) {
                RECT rc{};
                GetClientRect(hwnd, &rc);
                g_controller->put_Bounds(rc);
            }
            return 0;
        case WM_DESTROY:
            if (g_controller) {
                g_controller->Close();
                g_controller->Release();
                g_controller = nullptr;
            }
            if (g_webview) {
                g_webview->Release();
                g_webview = nullptr;
            }
            PostQuitMessage(0);
            return 0;
    }
    return DefWindowProcW(hwnd, msg, wParam, lParam);
}

int WINAPI wWinMain(HINSTANCE hInst, HINSTANCE, PWSTR, int nCmdShow) {
    SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
    CoInitializeEx(nullptr, COINIT_APARTMENTTHREADED);

    int argc = 0;
    LPWSTR* argv = CommandLineToArgvW(GetCommandLineW(), &argc);
    std::wstring scriptPath = FindNyaasiScript(argc, argv);
    if (argv) LocalFree(argv);

    if (scriptPath.empty()) {
        MessageBoxW(
            nullptr,
            L"Could not locate nyaasi.py beside NyaasiControlCenter.exe or in qBittorrent's nova3\\engines folder.\n\nPlace NyaasiControlCenter.exe next to nyaasi.py and try again.",
            L"Nyaa.si AniList Control Center v4.1",
            MB_OK | MB_ICONERROR
        );
        CoUninitialize();
        return 1;
    }

    std::wstring token = RandomHexToken(16);
    std::wstring err;
    if (!LaunchBackendServer(scriptPath, token, g_targetUrl, err)) {
        MessageBoxW(nullptr, err.c_str(), L"Nyaa.si AniList Control Center v4.1", MB_OK | MB_ICONERROR);
        if (g_job) CloseHandle(g_job);
        if (g_pyProc) CloseHandle(g_pyProc);
        CoUninitialize();
        return 1;
    }

    const wchar_t* clsName = L"NyaasiControlCenterWndClass";
    WNDCLASSEXW wc{};
    wc.cbSize = sizeof(wc);
    wc.lpfnWndProc = WndProc;
    wc.hInstance = hInst;
    HICON hIconBig = static_cast<HICON>(LoadImageW(hInst, MAKEINTRESOURCEW(IDI_APPICON), IMAGE_ICON, GetSystemMetrics(SM_CXICON), GetSystemMetrics(SM_CYICON), LR_DEFAULTCOLOR));
    HICON hIconSmall = static_cast<HICON>(LoadImageW(hInst, MAKEINTRESOURCEW(IDI_APPICON), IMAGE_ICON, GetSystemMetrics(SM_CXSMICON), GetSystemMetrics(SM_CYSMICON), LR_DEFAULTCOLOR));
    wc.hIcon = hIconBig;
    wc.hIconSm = hIconSmall;
    wc.hCursor = LoadCursorW(nullptr, IDC_ARROW);
    wc.hbrBackground = CreateSolidBrush(RGB(11, 17, 27));
    wc.lpszClassName = clsName;
    RegisterClassExW(&wc);

    int winW = 1220, winH = 820;
    int scrW = GetSystemMetrics(SM_CXSCREEN);
    int scrH = GetSystemMetrics(SM_CYSCREEN);
    int posX = (scrW > winW) ? (scrW - winW) / 2 : 20;
    int posY = (scrH > winH) ? (scrH - winH) / 2 : 20;

    HWND hwnd = CreateWindowExW(
        0, clsName, L"Nyaa.si AniList Control Center v4.1",
        WS_OVERLAPPEDWINDOW, posX, posY, winW, winH,
        nullptr, nullptr, hInst, nullptr
    );

    // Bind custom Nyaa.si + AniList icon to window titlebar, taskbar, and Alt+Tab
    if (hIconBig) SendMessageW(hwnd, WM_SETICON, ICON_BIG, reinterpret_cast<LPARAM>(hIconBig));
    if (hIconSmall) SendMessageW(hwnd, WM_SETICON, ICON_SMALL, reinterpret_cast<LPARAM>(hIconSmall));

    // Native Windows 10/11 dark titlebar
    BOOL darkMode = TRUE;
    DwmSetWindowAttribute(hwnd, 20, &darkMode, sizeof(darkMode));

    ShowWindow(hwnd, nCmdShow ? nCmdShow : SW_SHOWNORMAL);
    UpdateWindow(hwnd);

    // Dedicated isolated WebView2 user-data directory (never touches any user web browser)
    wchar_t localApp[MAX_PATH] = {};
    SHGetFolderPathW(nullptr, CSIDL_LOCAL_APPDATA, nullptr, 0, localApp);
    std::wstring userDataDir = std::wstring(localApp) + L"\\NyaasiControlCenter\\WebView2";

    HRESULT hr = CreateCoreWebView2EnvironmentWithOptions(
        nullptr, userDataDir.c_str(), nullptr,
        MakeCallback<ICoreWebView2CreateCoreWebView2EnvironmentCompletedHandler, HRESULT, ICoreWebView2Environment*>(
            [hwnd](HRESULT res, ICoreWebView2Environment* env) -> HRESULT {
                if (FAILED(res) || !env) {
                    MessageBoxW(hwnd, L"Windows WebView2 Runtime is not available on this machine.\nRun 'python nyaasi.py --gui-tk' for the built-in desktop fallback.", L"Nyaa.si Control Center", MB_OK | MB_ICONWARNING);
                    DestroyWindow(hwnd);
                    return res;
                }
                env->CreateCoreWebView2Controller(
                    hwnd,
                    MakeCallback<ICoreWebView2CreateCoreWebView2ControllerCompletedHandler, HRESULT, ICoreWebView2Controller*>(
                        [hwnd](HRESULT cRes, ICoreWebView2Controller* ctrl) -> HRESULT {
                            if (FAILED(cRes) || !ctrl) {
                                DestroyWindow(hwnd);
                                return cRes;
                            }
                            g_controller = ctrl;
                            g_controller->AddRef();
                            g_controller->get_CoreWebView2(&g_webview);

                            if (g_webview) {
                                ICoreWebView2Settings* settings = nullptr;
                                if (SUCCEEDED(g_webview->get_Settings(&settings)) && settings) {
                                    settings->put_AreDefaultContextMenusEnabled(FALSE);
                                    settings->put_AreDevToolsEnabled(FALSE);
                                    settings->put_IsStatusBarEnabled(FALSE);
                                    settings->put_AreDefaultScriptDialogsEnabled(TRUE);
                                    settings->Release();
                                }
                            }

                            RECT rc{};
                            GetClientRect(hwnd, &rc);
                            g_controller->put_Bounds(rc);
                            g_controller->put_IsVisible(TRUE);
                            if (g_webview) g_webview->Navigate(g_targetUrl.c_str());
                            return S_OK;
                        }
                    )
                );
                return S_OK;
            }
        )
    );

    if (FAILED(hr)) {
        MessageBoxW(hwnd, L"Failed to initialize WebView2 host.", L"Nyaa.si Control Center", MB_OK | MB_ICONERROR);
        DestroyWindow(hwnd);
    }

    MSG m{};
    while (GetMessageW(&m, nullptr, 0, 0) > 0) {
        TranslateMessage(&m);
        DispatchMessageW(&m);
    }

    if (g_job) CloseHandle(g_job); // Automatically terminates python backend immediately!
    if (g_pyProc) CloseHandle(g_pyProc);
    CoUninitialize();
    return 0;
}
