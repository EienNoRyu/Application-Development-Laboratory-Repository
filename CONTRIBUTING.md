# Contributing

1. Fork the repository and create a feature branch off `Master`.
2. Keep all user-configurable knobs inside the top `USER SETTINGS` block of `nyaasi.py`.
3. Never commit personal tokens (`nyaasi_anilist_auth.json`, `github_token*.json`, `.env`).
4. Run the programmatic LBBDSA verification suite before opening a PR:
   ```bash
   python scripts/verify_matching_suite.py
   ```
5. Ensure all 170 logged regression cases and all 3 edge-case defense unit tests pass with `0` false positives and `0` false negatives.
