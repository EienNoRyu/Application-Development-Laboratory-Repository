# Security Policy

## Credential Hygiene
- `nyaasi_anilist_auth.json` contains your private AniList OAuth2 token and is stored locally with restricted permissions (`0600` on POSIX). It is strictly excluded from Git via `.gitignore`.
- All test caches stored in `test_data/` or `qbt-settings-cache` are anonymized (`user_id: 0`, `username: "lbbdsa_test_user"`) and contain zero credentials.
- Automated GitHub Actions runners terminate all spawned qBittorrent processes (`taskkill /F /T`) immediately upon completing verification.

## Reporting a Vulnerability
Please open a private security advisory on GitHub or report the issue without attaching raw OAuth tokens or personal credentials.
