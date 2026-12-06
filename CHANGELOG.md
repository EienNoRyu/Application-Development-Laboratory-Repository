# Changelog

## [v3.3-lbbdsa-verified] — 2026-12-06
- Hardened `apps/qbittorrent-nyaasi-anilist/nyaasi.py` (`v3.3`): routed single-word Latin titles (`Another`, `Monster`, `Orange`, `Gate`, etc.) into exact-only head/segment matching (`[exact-word]`) to eliminate multi-word isekai substring collisions (#5).
- Verified 12/12 Windows qBittorrent `v5.3.1` LBBDSA stress scenarios (471 live torrents, 0 FP / 0 FN) and removed stale root report from `Master`.

## [2026-12-06]
- Structured `Application-Development-Laboratory-Repository` as a general-purpose multi-application development & LBBDSA testing laboratory (`apps/<app-slug>/` modular layout + path-scoped CI/CD + permanent cache branches).
- Added Module #1: `apps/qbittorrent-nyaasi-anilist/` (`nyaasi.py` v3.2) with Windows VM qBittorrent LBBDSA workflow (`qbt_windows_lbbdsa.yml`) and permanent branches (`qbt-install-cache`, `qbt-settings-cache`, `qbt-lbbdsa-logs`).
- Upgraded `apps/qbittorrent-nyaasi-anilist/` to **`v3.4`** (fixes #11): fixed `NyaasiParser` HTML title truncation when Nyaa.si serves unescaped quotes in `<a title="...">` (recovering all 5 `[Judas] Kashita Maryoku wa ...` releases) and sanitized literal `|` characters before `prettyPrinter()`.
- Upgraded `apps/qbittorrent-nyaasi-anilist/` to **`v3.5`** (fixes #13): added 7-trigger Fail-Fast qBittorrent UI Alarm System (`ENABLE_UI_ALARM_SYSTEM`, `ENABLE_UNMATCHED_ADVISORY_ALARM`, `ALARM_ABORT_ON_CRITICAL`) that halts fetching immediately and renders prominent alarm/action banners directly inside qBittorrent's Search UI on outages, rate limits, HTML schema changes, Cloudflare blocks, missing AniList auth/cache, malformed date filters, un-added franchise seasons, close near-misses, or unexpected runtime exceptions.
