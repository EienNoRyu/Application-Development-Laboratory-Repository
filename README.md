# Nyaa.si + AniList qBittorrent Search Plugin (`nyaasi.py` v3.2)

![Version](https://img.shields.io/badge/version-3.2-3db4f2?style=for-the-badge)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-0078d4?style=for-the-badge)
![Python](https://img.shields.io/badge/python-3.8%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)
![qBittorrent](https://img.shields.io/badge/qBittorrent-nova3%20Plugin-2f67ba?style=for-the-badge)
![License](https://img.shields.io/badge/license-GPL--3.0-2ea44f?style=for-the-badge)
![CI](https://img.shields.io/github/actions/workflow/status/EienNoRyu/Dev-Repo/qbt_windows_lbbdsa.yml?branch=Master&label=Windows%20qBittorrent%20LBBDSA&style=for-the-badge)

High-precision qBittorrent search plugin for **Nyaa.si** featuring automatic **AniList OAuth2** authentication, exclusive `-al` filtering across your AniList categories, parallel date-range bisecting, 7-tier diagnostics (`TRACE`–`OFF`), and the **v3.2 3-Edge-Case Hardened Matching Engine** — verified end-to-end on a live **Windows Server VM** running real **qBittorrent** under **LBBDSA** (Loop-Based Biphasic Dual-System Audit).

## Architecture Overview

```mermaid
flowchart LR
    QBT["qBittorrent Search Box"] -->|"query + -al + -f/-t"| PARSER["Query & UTC Date Filter"]
    PARSER -->|"al=OFF"| NYAA["Parallel Nyaa.si Fetcher & Bisect"]
    PARSER -->|"al=ON"| CACHE["AniList OAuth2 + Local Cache"]
    CACHE --> MATCHER["v3.2 Hardened Title Matcher"]
    NYAA --> MATCHER
    MATCHER -->|"1. Colon Prefix + Custom Aliases"| GATE1["Edge Case 1 Defense"]
    MATCHER -->|"2. Whole-Segment Fuzzy + Strict Season"| GATE2["Edge Case 2 Defense"]
    MATCHER -->|"3. Synonym Quality Gate + Blocklist"| GATE3["Edge Case 3 Defense"]
    GATE1 & GATE2 & GATE3 -->|"100% Verified Hits"| OUT["qBittorrent Search Results + DEBUG Trace"]
```

## Feature Matrix

| Capability | Description |
| :--- | :--- |
| **Exclusive `-al` Flag** | Passing `-al` returns **only** torrents matching your configured AniList lists; omitting `-al` returns **all** Nyaa.si torrents matching your other search flags. |
| **Multi-Category AniList Sync** | Supports any combination of `CURRENT`, `COMPLETED`, `PLANNING`, `REPEATING`, `PAUSED`, `DROPPED` via `ANILIST_STATUSES`. |
| **Edge Case 1 Defense (Missing Shorthand)** | Extracts distinctive single-show colon/subtitle prefixes (`Magic Repo Man: Dumped by My Party...` → `Magic Repo Man`) via exact head/segment matching + user-editable `ANILIST_CUSTOM_ALIASES`. |
| **Edge Case 2 Defense (Multi-Season Bleed)** | Replaces arc-truncating sliding windows with whole-segment fuzzy matching, deduplicates multi-entry franchise prefixes, and enforces `ANILIST_STRICT_SEASON_MATCH = True` (blocks un-added *JoJo: Steel Ball Run* against completed Season 1). |
| **Edge Case 3 Defense (Dirty Synonyms)** | Filters pure-numeric (`"2"`), 1-char Latin, comma-split fragment (`"3 & Plus 1"`), and stopword AniList synonyms; locks `<=3`-char acronyms to exact head equality; provides `ANILIST_BLOCKLIST` and `via '<term>' (id=..., STATUS)` log traceability. |
| **Fast Parallel Date Seek** | Parallel page fetch + k-ary UTC timestamp bisection (`-f DD-MM-YYYY -t DD-MM-YYYY`). |
| **7-Tier Diagnostics** | `TRACE`, `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`, `OFF` in `nyaasi_plugin.log` with rotating file handler. |

## Quickstart

1. Download **`nyaasi_anilist_plugin_v3_2.zip`** from the latest [GitHub Release](https://github.com/EienNoRyu/Dev-Repo/releases/latest) and extract `nyaasi.py` into your qBittorrent `nova3/engines/` folder:
   - **Windows:** `%LOCALAPPDATA%\qBittorrent\nova3\engines\nyaasi.py`
2. Run `python nyaasi.py` once to complete automatic browser OAuth2 authorization with AniList and build your local title cache (`nyaasi_anilist_cache.json`).
3. Search in qBittorrent:
   - All releases in date range: `erai-raws | subsplease | toonshub | varyg 1080p -batch -f 06-12-2026 -t 05-12-2026`
   - Only your AniList shows: `erai-raws | subsplease | toonshub | varyg 1080p -al -batch -f 06-12-2026 -t 05-12-2026`

## Permanent Cache Branches

| Branch | Archived Asset | Purpose |
| :--- | :--- | :--- |
| `Master` | Source & CI | `nyaasi.py` v3.2, verification harness, and Windows VM LBBDSA workflow |
| `qbt-install-cache` | `qbt_portable_win64.zip` | Permanent portable Windows 64-bit qBittorrent installation cache |
| `qbt-settings-cache` | `qbt_settings_and_cache.zip` | Portable qBittorrent `qBittorrent.ini`, `nyaasi.py`, and sanitized AniList cache (zero auth tokens) |
| `qbt-lbbdsa-logs` | `qbt_lbbdsa_logs_and_screenshots.zip` | Windows VM LBBDSA programmatic JSON report, `nyaasi_plugin.log`, and live desktop GUI screenshots |

## Security & Privacy

- OAuth credentials (`nyaasi_anilist_auth.json`) and GitHub PATs are strictly excluded via `.gitignore` and are **never** stored in this repository or its cache branches.
- Automated Windows VM GUI runs use an anonymized title cache and perform strict process-tree teardown (`taskkill /F /T`) immediately after capture. See [SECURITY.md](SECURITY.md).

## License

Licensed under the [GNU General Public License v3.0](LICENSE).
