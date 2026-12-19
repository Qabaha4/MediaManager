<div align="center">
  <img src="docs/assets/logo-with-text.svg" alt="MediaManager" width="680" />
  <h1>MediaManager — Bilingual Fork (English / العربية)</h1>
  <p>
    A personal fork of <a href="https://github.com/maxdorninger/MediaManager">maxdorninger/MediaManager</a>
    with a fully bilingual Arabic/English interface, localized metadata, a redesigned UI,
    runtime admin settings and modern authentication.
  </p>
  <p>
    <a href="#screenshots"><strong>Screenshots</strong></a>
    &middot;
    <a href="#whats-new-in-this-fork"><strong>Fork Features</strong></a>
    &middot;
    <a href="#quick-start-docker"><strong>Docker Quick Start</strong></a>
    &middot;
    <a href="#build--publish-the-docker-image"><strong>Build &amp; Publish</strong></a>
  </p>
  <p>
    <img alt="Fork: Qabaha4" src="https://img.shields.io/badge/fork-Qabaha4-blue">
    <img alt="UI: English & Arabic" src="https://img.shields.io/badge/UI-English%20%7C%20%D8%A7%D9%84%D8%B9%D8%B1%D8%A8%D9%8A%D8%A9-green">
    <img alt="Docker image: GHCR" src="https://img.shields.io/badge/image-ghcr.io%2Fqabaha4%2Fmediamanager-2496ED">
    <img alt="License: AGPL-3.0" src="https://img.shields.io/badge/license-AGPL--3.0-lightgrey">
  </p>
</div>

> واجهة عربية/إنجليزية كاملة مع دعم RTL، بيانات وصفية مترجمة، إعدادات أدمن من الواجهة، مفاتيح مرور (Passkeys)، إشعارات Web Push، وصفحة تنزيلات مباشرة.

---

## Screenshots

| Dashboard — English & dark mode | Dashboard — Arabic & light mode |
| --- | --- |
| ![Dashboard in English, dark theme](docs/assets/screenshots/dashboard-dark.jpg) | ![Dashboard in Arabic, light theme](docs/assets/screenshots/dashboard-arabic-light.jpg) |
| **Admin appearance editor** | **Live downloads** |
| ![Admin appearance settings](docs/assets/screenshots/admin-appearance.jpg) | ![Live downloads page](docs/assets/screenshots/downloads-live.jpg) |

---

## What's New in This Fork

### Bilingual UI & localized metadata
- **Full English/Arabic interface** with automatic RTL/LTR layout (`dir="rtl"` for Arabic), a compact language switcher, persisted locale and translated dialogs, validation messages and navigation.
- **Localized metadata storage** for movies, shows, seasons and episodes. English remains the canonical base record while translations are stored in `metadata_translations` JSON columns (added through Alembic migrations).
- **TMDB & TVDB localization**: language-aware search, recommendations and metadata refresh, plus localized poster files (`{uuid}.{language}.jpg`).
- **Season/episode translations** including localized titles, overviews and air dates, with actions on media pages to load missing metadata in the current UI language.
- **Metadata language** follows the selected UI language; use the metadata refresh button on a movie, show, season or episode page to fetch missing translations.

### Redesigned interface
- New token-driven design system with bundled fonts, refined spacing, radii, shadows, animations and reduced-motion support.
- **Light/dark mode** with clear, solid surfaces (no blurry backgrounds) and smooth color-token transitions when switching modes.
- **Admin-controlled appearance**: six presets (`screening-room`, `midnight`, `emerald`, `rosewood`, `violet`, `slate`), optional custom accent color (with automatic contrast foreground) and corner-radius slider, with live preview.
- Redesigned sidebar, dashboard hero, media cards, library stats, dialogs, tables, login/signup shell and About page.
- Responsive mobile layout with bottom navigation, plus a **command palette** (`Cmd/Ctrl + K`).

### Admin settings from the web UI
Superusers can configure most of MediaManager without editing files by hand:
- **Appearance**: presets, accent color, corner radius, live preview, save/discard/reset.
- **Integrations**: qBittorrent, Jackett, Prowlarr, Transmission and SABnzbd with per-service connection tests.
- **Notifications**: SMTP/email, Gotify, Ntfy and Pushover with connection tests.
- **Scoring rules**: title keywords, indexer flags and scoring rulesets.
- **Libraries & auth**: custom TV/movie libraries, OIDC, registration and the **forgot-password toggle**.
- **System**: integration health checks, database backup download, `config.toml` import, download-folder file listing and an audit log of admin changes.
- Changes are validated, persisted atomically back to `config.toml` (secrets are never returned and blank secrets keep the stored value) and recorded in the audit log.

### Security & authentication
- **Passkeys (WebAuthn)**: register/manage passkeys in account settings and sign in with a passkey from the login page.
- **Forgot-password guard**: `[auth] forgot_password_enabled = false` hides the UI flow and rejects reset endpoints with `403`.
- **Login rate limiting** (30 attempts per minute per IP) and hardened CORS handling (wildcard origins are not used with credentialed requests).
- Optional `COOKIE_SECURE` support for HTTPS deployments.

### Downloads, notifications & PWA
- **Live Downloads page** with progress, download/upload speeds, ETA, transferred size, auto-refresh, search, pause/resume and delete from qBittorrent or Transmission.
- **Web Push notifications** via VAPID keys (generated automatically at `config/vapid_keys.json`) with subscription management in settings; push delivery is wired into the notification service.
- **PWA support**: web manifest, icons and a service worker for an offline app shell and push handling.
- Refreshed notifications page and torrent tables with localized statuses.

### Other backend improvements
- Live torrent telemetry endpoint (`GET /api/v1/torrent/live`) and admin pause/resume endpoints.
- Improved Jackett integration: broader capability checks and reliable free-text queries to the aggregate indexer so trackers without ID support are not skipped.
- New Alembic migrations for passkeys/push subscriptions/audit log/episode air dates and localized metadata.

---

## Core Features

- Manage, discover and automate your TV and movie libraries from one interface.
- Movie and TV metadata from **TMDB** and **TVDB**.
- Download clients: **qBittorrent**, **Transmission** and **SABnzbd**.
- Indexers: **Prowlarr** and **Jackett**.
- Notifications: Email/SMTP, Gotify, Ntfy, Pushover and Web Push.
- Authentication: local accounts, **Passkeys/WebAuthn**, and **OpenID Connect (OAuth 2.0)**.
- Custom libraries, title/flag scoring rules and rulesets.
- Import existing media and automatic post-processing/renaming.
- Docker-first deployment with a TOML configuration file and environment-variable overrides.
- PostgreSQL database with Alembic migrations.

---

## Quick Start (Docker)

The fork publishes a ready-to-use image (no local code or build required):

```text
ghcr.io/qabaha4/mediamanager:latest
```

### 1. Download the compose file and example config

```bash
mkdir -p ~/mediamanager && cd ~/mediamanager

curl -fsSL -o docker-compose.yaml \
  https://raw.githubusercontent.com/Qabaha4/MediaManager/master/docker-compose.yaml

mkdir -p config
curl -fsSL -o config/config.toml \
  https://raw.githubusercontent.com/Qabaha4/MediaManager/master/config.example.toml
```

### 2. Edit `config/config.toml`

At minimum set:
- `[misc]` → `frontend_url`, `cors_urls` and your `image_directory`, `tv_directory`, `movie_directory`, `torrent_directory` paths.
- `[auth]` → `admin_emails` and a random `token_secret` (`openssl rand -hex 32`).

Make sure the media paths in `docker-compose.yaml` match your `config.toml`.

### 3. Start

```bash
docker compose up -d
```

Open **http://localhost:8000** and sign in.

### Update to the latest image

```bash
docker compose pull
docker compose up -d
```

> **Note:** If `docker pull ghcr.io/qabaha4/mediamanager:latest` fails with access denied, the GHCR package is still private. Make it public once under **GitHub → your profile → Packages → mediamanager → Package settings → Change visibility → Public**, or log in with `docker login ghcr.io`. You can also trigger a fresh build manually from the repository's **Actions** tab.

---

## Build & Publish the Docker Image

The repository includes a multi-stage `Dockerfile` that builds the SvelteKit frontend (Node 24) and bundles it with the Python 3.13 backend. The GitHub Actions workflow **Build and Push Backend Docker Image** automatically builds `linux/amd64` and `linux/arm64` images and pushes them to GHCR.

### Option A — Build locally

```bash
git clone https://github.com/Qabaha4/MediaManager.git
cd MediaManager

# Build the final production stage
docker build -t ghcr.io/qabaha4/mediamanager:latest .

# Run it with the compose file
docker compose up -d
```

Optional build arguments:
```bash
docker build \
  --build-arg VERSION=local \
  --build-arg BASE_PATH= \
  -t ghcr.io/qabaha4/mediamanager:local .
```

### Option B — Publish a multi-architecture image to GHCR

```bash
# Log in with a GitHub token that has write:packages (or use `gh auth token`)
echo YOUR_GITHUB_TOKEN | docker login ghcr.io -u Qabaha4 --password-stdin

# One-time builder setup
docker buildx create --use --name mediamanager-builder

# Build and push for both amd64 and arm64
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  --build-arg VERSION=latest \
  -t ghcr.io/qabaha4/mediamanager:latest \
  --push .
```

After pushing, open the package on GitHub and set its visibility to **Public** so anyone can `docker pull` it without an account.

### Option C — Publish to Docker Hub (optional)

```bash
docker login

docker buildx build \
  --platform linux/amd64,linux/arm64 \
  --build-arg VERSION=latest \
  -t YOUR_DOCKERHUB_USER/mediamanager:latest \
  --push .
```

Then change the image in `docker-compose.yaml` to `YOUR_DOCKERHUB_USER/mediamanager:latest`. Anyone can now run the stack with just the compose file and a config file — no source code or local build needed.

### Automatic builds with GitHub Actions

- Pushing changes to `master` (touching backend, frontend, Dockerfile, dependencies or the workflow) builds and publishes `master`, `dev-<date>-<run>`, `sha-<commit>` and `latest` tags.
- Publishing a GitHub **release** (or pushing a `v*` tag) publishes semver tags and updates `latest`.
- You can also run **Actions → Build and Push Backend Docker Image → Run workflow** manually.
- Images are published to `ghcr.io/<owner>/mediamanager` (for this fork: `ghcr.io/qabaha4/mediamanager`).

---

## Configuration Highlights

### `[appearance]` — server-wide theme

```toml
[appearance]
preset = "screening-room" # screening-room | midnight | emerald | rosewood | violet | slate
accent = ""               # optional hex color, e.g. "#c07a2c"
radius = 0.75             # 0.0 (square) to 1.5 (very round)
```

The current theme is exposed publicly at `GET /api/v1/theme` so every browser applies the admin's chosen appearance. Admins can change it live from **Settings → Appearance**.

### `[auth]` — forgot password

```toml
[auth]
forgot_password_enabled = true # default: show the forgot-password flow
```

Set to `false` to hide the forgot-password link/pages and reject reset API requests.

### Web Push keys

VAPID keys are generated automatically on first use in the config directory (`config/vapid_keys.json`). Keep this file when backing up or migrating your config so existing push subscriptions keep working.

### Configuration file & environment overrides

- `config.toml` lives in the directory mounted to `/app/config` (default `CONFIG_DIR=/app/config`).
- Most settings can now be edited in **Dashboard → Settings**; manual edits to `config.toml` still work.
- Every config value can also be set with environment variables using the `MEDIAMANAGER_` prefix and `__` for nesting, e.g. `MEDIAMANAGER_AUTH__TOKEN_SECRET`.
- See [`config.example.toml`](config.example.toml) and the [`docs/`](docs/) folder for the full inherited configuration reference.

---

## Documentation

- [Configuration overview](docs/configuration/README.md)
- [Authentication](docs/configuration/authentication.md)
- [Docker Compose installation](docs/installation/docker.md)
- [Upstream documentation](https://maxdorninger.github.io/MediaManager/)

---

## Credits & License

This project is a fork of [maxdorninger/MediaManager](https://github.com/maxdorninger/MediaManager). Thanks to Maximilian Dorninger and all upstream contributors for the original project and documentation.

Distributed under the **AGPL 3.0** license. See [`LICENSE`](LICENSE) for details.
