# ▶️ Running Guide — LinkedIn Automation Agent

> Complete step-by-step to get the backend running locally.

---

## Prerequisites

| Requirement | Version | Check |
|---|---|---|
| Python | 3.11 | `python --version` |
| pip | latest | `pip --version` |
| ffmpeg | any | `ffmpeg -version` |
| PostgreSQL | 13+ (or use Neon cloud) | `psql --version` |

> **ffmpeg** is required for video generation. Install via:
> - macOS: `brew install ffmpeg`
> - Ubuntu: `sudo apt install ffmpeg`
> - Windows: https://ffmpeg.org/download.html

---

## 1. Clone & Enter the Repo

```bash
git clone https://github.com/AbhimanyuDhanwadia/LinkedinAutomation.git
cd LinkedinAutomation
```

---

## 2. Create a Virtual Environment

```bash
python3.11 -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

> If `psycopg2-binary` fails on macOS, try: `pip install psycopg2-binary --no-binary :all:`

---

## 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
# ── LLM / AI ──────────────────────────────────────────
OPENROUTER_API_KEY=<your_openrouter_key>
OPENROUTER_MODEL=xiaomi/mimo-v2-flash:free          # or any OpenRouter model
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

# ── Image Generation ──────────────────────────────────
POLLINATIONS_TOKEN=<your_pollinations_token>
POLLINATIONS_MODEL=flux                              # or any Pollinations model

# ── Cloudinary (image/video hosting) ──────────────────
CLOUDINARY_CLOUD_NAME=<your_cloud_name>
CLOUDINARY_API_KEY=<your_api_key>
CLOUDINARY_API_SECRET=<your_api_secret>
CLOUDINARY_FOLDER=linkedin-agent                    # optional subfolder

# ── Database ───────────────────────────────────────────
NEON_CONNECTION_STRING=postgresql://<user>:<pass>@<host>/<db>?sslmode=require

# ── LinkedIn OAuth ─────────────────────────────────────
CLIENT_ID=<linkedin_app_client_id>
CLIENT_SECRET=<linkedin_app_client_secret>
REDIRECT_URI=http://localhost:3000/callback          # must match LinkedIn app settings

# ── Instagram (optional) ───────────────────────────────
IG_APP_ID=<facebook_app_id>
IG_APP_SECRET=<facebook_app_secret>
IG_REDIRECT_URI=https://yourapp.com/instagram/callback

# ── Reddit (optional) ──────────────────────────────────
REDDIT_CLIENT_ID=<reddit_app_id>
REDDIT_CLIENT_SECRET=<reddit_app_secret>
REDDIT_REDIRECT_URI=https://yourapp.com/reddit/callback
USERNAME=<reddit_username>
PASSWORD=<reddit_password>
USER_AGENT=InfluenceOS/1.0

# ── Image Gen Tuning (optional) ────────────────────────
IMAGE_GEN_MAX_RETRIES=5
IMAGE_GEN_RETRY_DELAY_SEC=2

# ── Video Tuning (optional) ────────────────────────────
VIDEO_SHOT_COUNT=8
VIDEO_WIDTH=1080
VIDEO_HEIGHT=1920
TTS_LANG=en
```

---

## 5. Database Setup

The app uses **Neon** (serverless Postgres). Tables are **auto-created** on first request — no migration step needed.

If you prefer a local Postgres instance instead:

```bash
psql -U postgres -c "CREATE DATABASE influence;"
```

Then set your `NEON_CONNECTION_STRING` to:
```
postgresql://postgres:mypassword@localhost:5432/influence
```

---

## 6. Start the Server

```bash
uvicorn api.index:app --reload --port 8000
```

Server runs at: **http://127.0.0.1:8000**

Interactive API docs (Swagger UI): **http://127.0.0.1:8000/docs**

---

## 7. Verify It's Running

```bash
curl http://127.0.0.1:8000/
# → {"status":"healthy","message":"API is running"}

curl http://127.0.0.1:8000/health
# → {"status":"healthy","database":"connected"}
```

---

## 8. Quick API Smoke Tests

### Sign up a user
```bash
curl -X POST http://127.0.0.1:8000/signup \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Abhimanyu Dhanwadia","email":"abhi@example.com","password":"secret123"}'
```

### Log in
```bash
curl -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"email":"abhi@example.com","password":"secret123"}'
```

### Generate a LinkedIn post
```bash
curl -X POST http://127.0.0.1:8000/makepost \
  -H "Content-Type: application/json" \
  -d '{
    "contentRequirements": "Share insights on AI productivity tools",
    "targetAudience": "Entrepreneurs and developers",
    "postTone": "Professional and engaging"
  }'
```

---

## 9. Deploy to Vercel

The project ships with a [`vercel.json`](./vercel.json) that routes all traffic through `api/index.py`.

```bash
npm i -g vercel
vercel --prod
```

Set all `.env` keys as Vercel environment variables via the dashboard or:
```bash
vercel env add OPENROUTER_API_KEY
```

> ⚠️ Vercel has a 10s function timeout on the free plan — video generation will time out. Use a long-running host (Railway, Render, fly.io) for video endpoints.

---

## 10. Common Issues

| Error | Fix |
|---|---|
| `POLLINATIONS_TOKEN missing` | Set `POLLINATIONS_TOKEN` in `.env` |
| `Cloudinary credentials missing` | Set all three `CLOUDINARY_*` vars |
| `database connection failed` | Check `NEON_CONNECTION_STRING` or local Postgres is running |
| `ffmpeg: command not found` | Install ffmpeg (see Prerequisites) |
| `No JSON found in response` | LLM returned malformed output — retry or switch model via `OPENROUTER_MODEL` |
| LinkedIn `403` on post | Access token expired or missing `w_member_social` scope |

---

## Environment Variable Reference (Quick)

| Variable | Required | Default |
|---|---|---|
| `OPENROUTER_API_KEY` | ✅ | — |
| `OPENROUTER_MODEL` | ❌ | `xiaomi/mimo-v2-flash:free` |
| `POLLINATIONS_TOKEN` | ✅ for images | — |
| `POLLINATIONS_MODEL` | ✅ for images | — |
| `CLOUDINARY_CLOUD_NAME` | ✅ for images | — |
| `CLOUDINARY_API_KEY` | ✅ for images | — |
| `CLOUDINARY_API_SECRET` | ✅ for images | — |
| `NEON_CONNECTION_STRING` | ✅ | hardcoded fallback (dev only) |
| `CLIENT_ID` | ✅ for LinkedIn | — |
| `CLIENT_SECRET` | ✅ for LinkedIn | — |
| `REDIRECT_URI` | ✅ for LinkedIn | — |
| `IG_APP_ID` / `IG_APP_SECRET` | ❌ optional | — |
| `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` | ❌ optional | — |
