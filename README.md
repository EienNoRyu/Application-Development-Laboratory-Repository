# Application-Development-Laboratory-Repository

![Scope](https://img.shields.io/badge/scope-Multi--App%20Dev%20%26%20Testing%20Lab-6f42c1?style=for-the-badge)
![Runners](https://img.shields.io/badge/CI%2FCD-Windows%20%26%20Linux%20VMs-0078d4?style=for-the-badge)
![Methodology](https://img.shields.io/badge/audit-LBBDSA%20(Programmatic%20%2B%20Visual)-2ea44f?style=for-the-badge)
![License](https://img.shields.io/badge/license-GPL--3.0-blue?style=for-the-badge)
![qBittorrent LBBDSA](https://img.shields.io/github/actions/workflow/status/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/qbt_windows_lbbdsa.yml?branch=Master&label=qBittorrent%20VM%20LBBDSA&style=for-the-badge)

A centralized, general-purpose **Application Development Laboratory** for prototyping, testing, and verifying tools, plugins, scripts, and applications in development that do not belong to a standalone single-purpose repository — powered by automated **Windows & Linux VM CI/CD** and **LBBDSA** (Loop-Based Biphasic Dual-System Audit).

## Lab Architecture

```mermaid
flowchart TB
    ROOT["Application-Development-Laboratory-Repository (Master)"] --> APPS["apps/ (Isolated App Modules)"]
    ROOT --> WF[".github/workflows/ (Path-Scoped CI/CD)"]
    APPS --> MOD1["apps/qbittorrent-nyaasi-anilist/"]
    APPS --> MODN["apps/<future-app-in-dev>/"]
    WF --> VM["GitHub Actions Windows / Linux VM Runners"]
    VM --> PROG["Programmatic Verification Suite"]
    VM --> GUI["Live GUI Capture + Process-Tree Teardown"]
    PROG & GUI --> CACHE["Permanent Cache & Artifact Branches"]
    CACHE --> B1["<app>-install-cache"]
    CACHE --> B2["<app>-settings-cache"]
    CACHE --> B3["<app>-lbbdsa-logs"]
```

## Active Development & Test Modules

| Module Path | Description | Workflow | Permanent Cache Branches |
| :--- | :--- | :--- | :--- |
| [`apps/qbittorrent-nyaasi-anilist/`](apps/qbittorrent-nyaasi-anilist/) | Nyaa.si + AniList qBittorrent search plugin (`v3.5`, single-word exact-match & 3-edge-case hardened matcher) | `qbt_windows_lbbdsa.yml` | `qbt-install-cache`, `qbt-settings-cache`, `qbt-lbbdsa-logs` |

## Branch & Cache Conventions

- **`Master`** — Clean source code, per-app isolated directories under `apps/<app-slug>/`, and path-scoped GitHub Actions workflows.
- **`<app>-install-cache`** — Permanent archived portable tool/runtime installations so VM runs skip slow re-installs.
- **`<app>-settings-cache`** — Permanent archived portable settings, configs, and anonymized test caches (strictly zero credentials).
- **`<app>-lbbdsa-logs`** — Permanent archived LBBDSA programmatic JSON reports, runtime logs, and live GUI verification screenshots.

## Security & VM Hygiene

- Personal tokens, OAuth credentials (`nyaasi_anilist_auth.json`, `github_token*.json`, `.env`), and private keys are strictly excluded via `.gitignore`.
- Every Windows/Linux VM GUI test runs against isolated/anonymized configs and executes strict process-tree teardown (`taskkill /F /T` / `SIGKILL`) before shutting down. See [SECURITY.md](SECURITY.md).

## License

Licensed under the [GNU General Public License v3.0](LICENSE) unless noted otherwise inside an individual `apps/<app-slug>/` module.
