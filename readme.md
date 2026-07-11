# Influence OS — LinkedIn Automation Agent

**Author:** [Abhimanyu Dhanwadia](https://github.com/AbhimanyuDhanwadia)  
**Repository:** https://github.com/AbhimanyuDhanwadia/LinkedinAutomation  
**License:** Proprietary — All Rights Reserved

---

## Overview

Influence OS is a production-grade REST API backend that orchestrates AI-driven content generation and multi-platform social media publishing. Built on FastAPI and PostgreSQL, the system integrates large language models, AI image generation, AI video synthesis, and cloud media hosting into a single unified service.

**Supported platforms:** LinkedIn, Instagram (Graph API), Reddit  
**Deployment targets:** Vercel, Railway, Render, fly.io, Docker

---

## Technology Stack

| Layer | Technology | Version |
|---|---|---|
| Language | Python | 3.11 |
| Framework | FastAPI + Uvicorn | Latest |
| Database | PostgreSQL (Neon serverless) | 13+ |
| DB Driver | Psycopg2 | Latest |
| LLM Gateway | OpenRouter | v1 |
| Image Generation | Pollinations AI | — |
| Media Hosting | Cloudinary | v2 |
| Video Synthesis | ffmpeg + gTTS | Any |
| Reddit Client | PRAW | Latest |

---

## Installation

### Prerequisites

| Requirement | Version | Verification Command |
|---|---|---|
| Python | 3.11 | `python --version` |
| pip | Latest | `pip --version` |
| ffmpeg | Any | `ffmpeg -version` |
| PostgreSQL | 13+ or Neon cloud | `psql --version` |

**ffmpeg installation:**

```bash
# macOS
brew install ffmpeg

# Ubuntu / Debian
sudo apt install ffmpeg

# Windows
# https://ffmpeg.org/download.html
```

### Step 1 — Clone the Repository

```bash
git clone https://github.com/AbhimanyuDhanwadia/LinkedinAutomation.git
cd LinkedinAutomation
```

### Step 2 — Create a Virtual Environment

```bash
python3.11 -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows
```

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

> If `psycopg2-binary` fails on macOS, use:
> `pip install psycopg2-binary --no-binary :all:`

### Step 4 — Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and supply values for the required variables. Refer to the **Environment Variable Reference** section for full details.

### Step 5 — Database Setup

The application uses **Neon** (serverless PostgreSQL). All tables are created automatically on first request — no manual migration is required.

To use a local PostgreSQL instance instead:

```bash
psql -U postgres -c "CREATE DATABASE influence;"
```

Set `NEON_CONNECTION_STRING` to:

```
postgresql://postgres:<password>@localhost:5432/influence
```

### Step 6 — Start the Server

```bash
uvicorn api.index:app --reload --port 8000
```

| Resource | URL |
|---|---|
| Base API | http://127.0.0.1:8000 |
| Interactive Docs (Swagger UI) | http://127.0.0.1:8000/docs |

---

## API Reference

All endpoints accept and return JSON unless otherwise specified. CORS is enabled for all origins.

### Health

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Service health check |
| GET | `/health` | Database connectivity check |
| GET | `/user` | Retrieve latest stored user profile |

---

### Content Generation

#### POST `/makepost`

Generates AI content for a LinkedIn carousel post using the stored user profile.

**Request body:**

```json
{
  "contentRequirements": "Share a list of AI productivity tools",
  "targetAudience": "Entrepreneurs and technology professionals",
  "postTone": "Professional and engaging",
  "context": ""
}
```

#### POST `/makepost/automated`

Generates a post without a stored user profile. Designed for sheet-based or batch automation flows.

**Request body:**

```json
{
  "projectName": "My Startup",
  "projectDescription": "AI tools for marketing professionals",
  "targetAudience": "Marketing professionals",
  "contentTone": "Professional",
  "imageType": "normal",
  "instagramPostType": "posts"
}
```

---

### LinkedIn

#### POST `/connectLinkedin`

Exchanges a LinkedIn OAuth authorization code for an access token.

```json
{ "code": "<linkedin-oauth-authorization-code>" }
```

#### POST `/postcontent`

Publishes prepared content to LinkedIn on behalf of the authenticated user.

```json
{
  "content_data": "Post body text",
  "image_urls": ["https://example.com/image1.jpg"],
  "post_type": "carousel",
  "access_token": "<linkedin-oauth-token>"
}
```

---

### Instagram

| Method | Endpoint | Description |
|---|---|---|
| GET | `/oauth/instagram/url` | Returns the Instagram OAuth login URL |
| POST | `/oauth/instagram/token` | Exchanges authorization code for an access token |
| GET | `/instagram/pages` | Lists Facebook pages for the authenticated user |
| POST | `/instagram/publish` | Publishes image, carousel, or story post |
| POST | `/instagram/publish-video` | Publishes a Reel (video) to Instagram |

**Carousel publish example:**

```json
{
  "page_token": "<page-access-token>",
  "ig_user_id": "<instagram-business-user-id>",
  "image_urls": ["https://...", "https://..."],
  "caption": "Post caption text"
}
```

---

### Video Generation

| Method | Endpoint | Description |
|---|---|---|
| POST | `/video/start` | Starts an asynchronous video generation job |
| GET | `/video/status` | Polls job status and progress percentage |
| POST | `/video/generate` | Synchronous video generation (blocking) |

**Async job — start request:**

```json
{
  "prompt": "A day in the life of a software engineer",
  "shot_count": 8
}
```

**Async job — status response:**

```json
{
  "status": "ready",
  "progress": 100,
  "video_url": "https://res.cloudinary.com/..."
}
```

> Note: Use `/video/start` with `/video/status` polling in production. The synchronous `/video/generate` endpoint will time out on Vercel's free plan (10-second limit).

---

### Reddit

| Method | Endpoint | Description |
|---|---|---|
| GET | `/oauth/reddit/url` | Returns the Reddit OAuth login URL |
| POST | `/oauth/reddit/token` | Exchanges code for access and refresh tokens |
| POST | `/reddit/post` | Submits a self or link post to a subreddit |

**Post submission example:**

```json
{
  "subreddit": "programming",
  "title": "Post title",
  "kind": "link",
  "url": "https://github.com/AbhimanyuDhanwadia/LinkedinAutomation"
}
```

---

### User Management

#### POST `/signup`

Creates a new user account.

```json
{
  "full_name": "Alice Johnson",
  "email": "alice@example.com",
  "password": "password123"
}
```

#### POST `/login`

Authenticates a user and returns their ID.

```json
{
  "email": "alice@example.com",
  "password": "password123"
}
```

#### POST `/upload-csv`

Uploads a LinkedIn profile export CSV to populate the `user_details` table.

| Form Field | Type | Description |
|---|---|---|
| `file` | CSV file | LinkedIn profile export |
| `user_id` | Integer | Must exist in the `users` table |

**Expected CSV columns:** `First Name`, `Last Name`, `Summary`, `Industry`, `Websites`

---

## Environment Variable Reference

| Variable | Required | Default | Description |
|---|---|---|---|
| `OPENROUTER_API_KEY` | Yes | — | API key for OpenRouter LLM gateway |
| `OPENROUTER_MODEL` | No | `xiaomi/mimo-v2-flash:free` | Model identifier |
| `OPENROUTER_BASE_URL` | No | `https://openrouter.ai/api/v1` | OpenRouter base URL |
| `POLLINATIONS_TOKEN` | Yes (images) | — | Pollinations AI access token |
| `POLLINATIONS_MODEL` | Yes (images) | `flux` | Image generation model |
| `CLOUDINARY_CLOUD_NAME` | Yes (images) | — | Cloudinary cloud name |
| `CLOUDINARY_API_KEY` | Yes (images) | — | Cloudinary API key |
| `CLOUDINARY_API_SECRET` | Yes (images) | — | Cloudinary API secret |
| `CLOUDINARY_FOLDER` | No | `linkedin-agent` | Cloudinary upload subfolder |
| `NEON_CONNECTION_STRING` | Yes | — | PostgreSQL connection string |
| `CLIENT_ID` | Yes (LinkedIn) | — | LinkedIn application client ID |
| `CLIENT_SECRET` | Yes (LinkedIn) | — | LinkedIn application client secret |
| `REDIRECT_URI` | Yes (LinkedIn) | `http://localhost:3000/callback` | LinkedIn OAuth redirect URI |
| `IG_APP_ID` | No | — | Facebook / Instagram application ID |
| `IG_APP_SECRET` | No | — | Facebook / Instagram application secret |
| `IG_REDIRECT_URI` | No | — | Instagram OAuth redirect URI |
| `REDDIT_CLIENT_ID` | No | — | Reddit application client ID |
| `REDDIT_CLIENT_SECRET` | No | — | Reddit application client secret |
| `REDDIT_REDIRECT_URI` | No | — | Reddit OAuth redirect URI |
| `USERNAME` | No | — | Reddit username (script-type apps) |
| `PASSWORD` | No | — | Reddit password (script-type apps) |
| `USER_AGENT` | No | `InfluenceOS/1.0` | Reddit API user-agent string |
| `IMAGE_GEN_MAX_RETRIES` | No | `5` | Maximum image generation retry attempts |
| `IMAGE_GEN_RETRY_DELAY_SEC` | No | `2` | Delay between retries in seconds |
| `VIDEO_SHOT_COUNT` | No | `8` | Default number of shots per generated video |
| `VIDEO_WIDTH` | No | `1080` | Video width in pixels |
| `VIDEO_HEIGHT` | No | `1920` | Video height in pixels |
| `TTS_LANG` | No | `en` | Text-to-speech language code |

---

## Deployment

### Vercel

The repository includes a `vercel.json` configuration that routes all traffic through `api/index.py`.

```bash
npm i -g vercel
vercel --prod
```

Set environment variables via the Vercel dashboard or CLI:

```bash
vercel env add OPENROUTER_API_KEY
```

> **Important:** Vercel imposes a 10-second function timeout on the free plan. Video generation endpoints will exceed this limit. For video functionality, deploy to Railway, Render, or fly.io.

### Docker

```bash
docker build -t influence-os .
docker run -p 8000:8000 --env-file .env influence-os
```

---

## Troubleshooting

| Error | Resolution |
|---|---|
| `POLLINATIONS_TOKEN missing` | Set `POLLINATIONS_TOKEN` in `.env` |
| `Cloudinary credentials missing` | Set all three `CLOUDINARY_*` variables |
| `database connection failed` | Verify `NEON_CONNECTION_STRING` or confirm local PostgreSQL is running |
| `ffmpeg: command not found` | Install ffmpeg per the Prerequisites section |
| `No JSON found in response` | LLM returned malformed output — retry or change model via `OPENROUTER_MODEL` |
| LinkedIn `403` on post | Access token has expired or is missing the `w_member_social` scope |

---

## License

This project is proprietary software. All rights reserved.  
Copyright (c) 2024 Abhimanyu Dhanwadia
