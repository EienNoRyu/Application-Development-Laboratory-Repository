# Changelog

## [3.2.0] - 2026-12-06
### Added
- **3-Edge-Case Hardened Matching Engine:**
  - `ANILIST_STRICT_SEASON_MATCH = True` to prevent completed Season 1 entries from bleeding into un-added later seasons (e.g. *JoJo: Steel Ball Run*).
  - `ANILIST_CUSTOM_ALIASES` and `ANILIST_BLOCKLIST` in `USER SETTINGS` for instant 1-line user overrides.
  - Safe single-show colon/subtitle prefix extraction (exact head/segment equality only, deduplicated against multi-entry franchise prefixes).
  - Deterministic Synonym Quality Gate rejecting pure-numeric (`"2"`), 1-char Latin, comma-split fragment (`"3 & Plus 1"`), and stopword community synonyms.
  - Traceable `DEBUG` match logs (`AniList MATCH (100.0% via '<term>' (id=..., STATUS)): ...`).
- **Windows VM qBittorrent LBBDSA CI/CD Pipeline:**
  - Automated `windows-latest` portable qBittorrent installation, real `nova2.py` complex search verification, live GUI screenshot capture, and permanent branch caching (`qbt-install-cache`, `qbt-settings-cache`, `qbt-lbbdsa-logs`).

### Fixed
- Eliminated `Ranma 1/2 (2024) 3rd Season` false positives caused by bare `"2"` synonym in `CØDE:BREAKER (OVA)`.
- Recovered omitted `[ToonsHub] Magic Repo Man S01E10 1080p BILI WEB-DL AAC2.0 H.265 (Multi-Subs)` release.
- Eliminated `JoJo no Kimyou na Bouken: Steel Ball Run` fuzzy false positives caused by arc-truncating sliding word windows (and sped up 105-torrent replay by 6.1x).

## [3.1.0] - 2026-12-06
- Initial short-synonym guard, colon-prefix extraction, and matched-term logging.

## [3.0.0] - 2026-12-05
- Added 7-tier logging (`TRACE`–`OFF`), `CURRENT`/`COMPLETED`/`PLANNING` status support, and separate `al_load`/`seek` timing metrics.
