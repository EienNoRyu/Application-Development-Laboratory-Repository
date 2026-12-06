# Security Policy

- **Zero Secrets in Git:** OAuth tokens (`nyaasi_anilist_auth.json`), PATs (`github_token*.json`), and `.env` files are strictly excluded via `.gitignore`.
- **Anonymized Test Fixtures:** All test caches stored under `apps/*/test_data/` or `*-settings-cache` branches are anonymized and contain zero credentials.
- **Strict Process-Tree Teardown:** Automated VM workflows launch GUI applications strictly for the verification window and immediately terminate the entire process tree (`taskkill /F /T`) before exit.
