# Contributing to Application-Development-Laboratory-Repository

1. Place every new uncategorized project or experiment inside its own isolated directory: `apps/<app-slug>/`.
2. Add a dedicated path-scoped workflow under `.github/workflows/<app>_lbbdsa.yml` targeting `apps/<app-slug>/**` so unrelated apps do not trigger each other's builds.
3. Store reusable portable tool caches, settings, and LBBDSA logs on dedicated `<app>-install-cache`, `<app>-settings-cache`, and `<app>-lbbdsa-logs` branches.
4. Never commit secrets, OAuth tokens, PATs, or personal user sessions.
