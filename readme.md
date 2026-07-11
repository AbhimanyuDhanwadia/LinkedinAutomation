# LinkedIn Automation Agent — Influence OS

> **Author:** [Abhimanyu Dhanwadia](https://github.com/AbhimanyuDhanwadia)
> **Repository:** https://github.com/AbhimanyuDhanwadia/LinkedinAutomation

A **FastAPI** backend that combines AI content generation, multi-platform social media publishing (LinkedIn, Instagram, Reddit), AI image generation, AI video generation, and cloud storage into one unified API.

---

## 🔄 Profile Inputs

No `Profile.csv` upload is required to get started. The API will:

- Use the latest profile row in the `user_details` table if you upload one via `POST /upload-csv` *(optional)*
- Fall back to sensible default placeholder values if no profile is stored

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11 |
| Framework | FastAPI + Uvicorn |
| Database | PostgreSQL via Neon (serverless) |
| DB Driver | Psycopg2 |
| LLM | OpenRouter (any model) |
| Image Generation | Pollinations AI |
| Image / Video Hosting | Cloudinary |
| Video Generation | ffmpeg + gTTS |
| Social APIs | LinkedIn, Instagram Graph API, Reddit |
| Deployment | Vercel / Railway / Render / fly.io |

---

## 📦 Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/AbhimanyuDhanwadia/LinkedinAutomation.git
cd LinkedinAutomation
```

### 2. Python Version

This project requires **Python 3.11**.

```bash
python --version
```

### 3. Create a Virtual Environment

```bash
python3.11 -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

> If `psycopg2-binary` fails on macOS, try:
> `pip install psycopg2-binary --no-binary :all:`

### 5. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

See the **Environment Variable Reference** section below for full details.

### 6. Database Setup

This project uses **Neon** (serverless Postgres). Tables are **auto-created** on first request — no migration step needed.

If you prefer a local Postgres instance instead:

```bash
psql -U postgres -c "CREATE DATABASE influence;"
```

Then set your `NEON_CONNECTION_STRING` to:

```
postgresql://postgres:mypassword@localhost:5432/influence
```

### 7. Run the Server

```bash
uvicorn api.index:app --reload --port 8000
```

Server runs at: **http://127.0.0.1:8000**

Interactive API docs (Swagger UI): **http://127.0.0.1:8000/docs**

---

## 📍 API Endpoints

### Health & Status

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Health check |
| `GET` | `/health` | Database connectivity check |
| `GET` | `/user` | Fetch latest stored user details |

---

### Content Generation

#### `POST /makepost`
Generate AI content for a LinkedIn carousel post using the stored user profile.

```json
{
  "contentRequirements": "Share a list of AI productivity tools",
  "targetAudience": "Entrepreneurs and tech enthusiasts",
  "postTone": "Professional and engaging",
  "context": ""
}
```

#### `POST /makepost/automated`
Generate a post without a stored user profile — useful for sheet-based automation flows.

```json
{
  "projectName": "My Startup",
  "projectDescription": "We build AI tools for marketers",
  "targetAudience": "Marketing professionals",
  "contentTone": "Professional",
  "imageType": "normal"
}
```

---

### LinkedIn

#### `POST /connectLinkedin`
Exchange a LinkedIn OAuth authorization code for an access token.

```json
{ "code": "<linkedin-oauth-code>" }
```

#### `POST /postcontent`
Publish prepared content to LinkedIn on behalf of the authenticated user.

```json
{
  "content_data": "Generated post text",
  "image_urls": ["https://example.com/image1.jpg"],
  "post_type": "carousel",
  "access_token": "<linkedin-oauth-token>"
}
```

---

### Instagram (Graph API)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/oauth/instagram/url` | Get Instagram OAuth login URL |
| `POST` | `/oauth/instagram/token` | Exchange code for access token |
| `GET` | `/instagram/pages?user_token=...` | List Facebook pages for the user |
| `POST` | `/instagram/publish` | Publish image, carousel, or story |
| `POST` | `/instagram/publish-video` | Publish a Reel (video) to Instagram |

**Publish body example (carousel):**
```json
{
  "page_token": "<page_access_token>",
  "ig_user_id": "<instagram_user_id>",
  "image_urls": ["https://...", "https://..."],
  "caption": "Check this out! 🚀"
}
```

---

### Video Generation

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/video/start` | Start async video generation job |
| `GET` | `/video/status?job_id=...` | Poll job status & progress |
| `POST` | `/video/generate` | Synchronous video generation (blocking) |

**Start body:**
```json
{
  "prompt": "A day in the life of a software engineer",
  "shot_count": 8
}
```

> ⚠️ Use async `/video/start` + `/video/status` for production. The synchronous endpoint will time out on Vercel's free plan.

---

### Reddit

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/oauth/reddit/url` | Get Reddit OAuth login URL |
| `POST` | `/oauth/reddit/token` | Exchange code for access/refresh tokens |
| `POST` | `/reddit/post` | Submit a self or link post to a subreddit |

**Post body example:**
```json
{
  "subreddit": "programming",
  "title": "My new open-source tool",
  "kind": "link",
  "url": "https://github.com/AbhimanyuDhanwadia/LinkedinAutomation"
}
```

---

### User Management

#### `POST /signup`
Create a new user account.

```json
{
  "full_name": "Alice Johnson",
  "email": "alice@example.com",
  "password": "mypassword"
}
```

#### `POST /login`
Authenticate and return user ID.

```json
{
  "email": "alice@example.com",
  "password": "mypassword"
}
```

#### `POST /upload-csv`
Upload a LinkedIn profile export CSV to populate the `user_details` table.

- **Form field:** `file` (CSV file)
- **Form field:** `user_id` (integer — must exist in `users` table)

**Expected CSV columns:** `First Name`, `Last Name`, `Summary`, `Industry`, `Websites`

---

## 🔑 Environment Variable Reference

| Variable | Required | Default | Description |
|---|---|---|---|
| `OPENROUTER_API_KEY` | ✅ | — | OpenRouter API key for LLM |
| `OPENROUTER_MODEL` | ❌ | `xiaomi/mimo-v2-flash:free` | Model to use |
| `OPENROUTER_BASE_URL` | ❌ | `https://openrouter.ai/api/v1` | OpenRouter base URL |
| `POLLINATIONS_TOKEN` | ✅ images | — | Pollinations AI token |
| `POLLINATIONS_MODEL` | ✅ images | `flux` | Image model |
| `CLOUDINARY_CLOUD_NAME` | ✅ images | — | Cloudinary cloud name |
| `CLOUDINARY_API_KEY` | ✅ images | — | Cloudinary API key |
| `CLOUDINARY_API_SECRET` | ✅ images | — | Cloudinary API secret |
| `CLOUDINARY_FOLDER` | ❌ | `linkedin-agent` | Upload subfolder |
| `NEON_CONNECTION_STRING` | ✅ | — | PostgreSQL connection string |
| `CLIENT_ID` | ✅ LinkedIn | — | LinkedIn app client ID |
| `CLIENT_SECRET` | ✅ LinkedIn | — | LinkedIn app client secret |
| `REDIRECT_URI` | ✅ LinkedIn | `http://localhost:3000/callback` | LinkedIn OAuth redirect |
| `IG_APP_ID` | ❌ optional | — | Facebook / Instagram app ID |
| `IG_APP_SECRET` | ❌ optional | — | Facebook / Instagram app secret |
| `IG_REDIRECT_URI` | ❌ optional | — | Instagram OAuth redirect URI |
| `REDDIT_CLIENT_ID` | ❌ optional | — | Reddit app client ID |
| `REDDIT_CLIENT_SECRET` | ❌ optional | — | Reddit app client secret |
| `REDDIT_REDIRECT_URI` | ❌ optional | — | Reddit OAuth redirect URI |
| `USERNAME` | ❌ optional | — | Reddit username (script apps) |
| `PASSWORD` | ❌ optional | — | Reddit password (script apps) |
| `USER_AGENT` | ❌ optional | `InfluenceOS/1.0` | Reddit user-agent string |
| `IMAGE_GEN_MAX_RETRIES` | ❌ | `5` | Image generation retry count |
| `IMAGE_GEN_RETRY_DELAY_SEC` | ❌ | `2` | Delay between retries (seconds) |
| `VIDEO_SHOT_COUNT` | ❌ | `8` | Default shots per video |
| `VIDEO_WIDTH` | ❌ | `1080` | Video width in pixels |
| `VIDEO_HEIGHT` | ❌ | `1920` | Video height in pixels |
| `TTS_LANG` | ❌ | `en` | Text-to-speech language |

---

## 🌐 Deploy to Vercel

The project ships with a `vercel.json` that routes all traffic through `api/index.py`.

```bash
npm i -g vercel
vercel --prod
```

Set environment variables via the Vercel dashboard or CLI:

```bash
vercel env add OPENROUTER_API_KEY
```

> ⚠️ Vercel has a **10-second function timeout** on the free plan. Video generation will time out. Use Railway, Render, or fly.io for video endpoints.

---

## 🐳 Docker

```bash
docker build -t influence-os .
docker run -p 8000:8000 --env-file .env influence-os
```

---

## 📌 Notes

- All endpoints accept and return **JSON** unless otherwise noted.
- CORS is enabled for all origins (`*`) — configure for production as needed.
- Database tables are created automatically on first request.
- `ffmpeg` is required for video generation (`brew install ffmpeg` on macOS).

---

## 📜 License

This project is proprietary. All rights reserved. © Abhimanyu Dhanwadia
