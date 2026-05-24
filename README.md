<div align="center">

![PRism Banner](./assets/banner.png)

<br/>

**PRism** is a self-hosted AI code review agent that connects to GitHub via OAuth, fetches pull request diffs, and runs structured analysis using **Llama 3.3 70B on Groq** — surfacing bugs, security vulnerabilities, performance bottlenecks, and code smells in seconds.

<br/>

[![CI](https://github.com/wizardwithcodehazard/PRism/actions/workflows/ci.yml/badge.svg)](https://github.com/wizardwithcodehazard/PRism/actions/workflows/ci.yml)
[![Deploy](https://github.com/wizardwithcodehazard/PRism/actions/workflows/deploy.yml/badge.svg)](https://github.com/wizardwithcodehazard/PRism/actions/workflows/deploy.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16-black?logo=next.js&logoColor=white)
![License](https://img.shields.io/github/license/wizardwithcodehazard/PRism)
![Status](https://img.shields.io/badge/status-beta-orange)

</div>

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Configuration Reference](#configuration-reference)
- [CI/CD Pipeline](#cicd-pipeline)
- [ChatOps Integration](#chatops-integration)
- [API Reference](#api-reference)
- [Engineering Concepts](#engineering-concepts)
- [Scalability & Roadmap](#scalability--roadmap)
- [Future Scope](#future-scope)
- [Demo Guide](#demo-guide)
- [Repository Structure](#repository-structure)
- [Contributing](#contributing)

---

## Overview

Modern engineering teams review hundreds of pull requests each week. Human reviewers are expensive, inconsistent, and slow — especially for cross-cutting concerns like security, performance, and code hygiene. Static analysis tools generate noise without context. AI code review tools charge per seat at enterprise prices.

**PRism takes a different approach.**

It is a lightweight, self-hostable AI review agent built around a single principle: **bring review intelligence directly into the developer's existing workflow**, without requiring new tools, integrations, or process changes.

A developer opens a PR. PRism fetches the diff, passes it to a 70-billion-parameter language model with a structured prompt, and posts an actionable review directly on the GitHub PR — with severity levels, file locations, line numbers, explanations, and concrete fix suggestions. A Discord notification lands in the team channel simultaneously.

No polling. No manual triggers from CI. No subscription per seat.

**Engineering philosophy:**

- **Occam's Razor** — The simplest architecture that solves the real problem is the right one. PRism avoids distributed queues and microservices until the load demands it.
- **Automation-first** — Zero friction from commit to review. The system does the work; the developer stays in flow.
- **ChatOps as a first-class citizen** — Reviews surface in Discord channels where the team already communicates, not buried in another dashboard.
- **Structured AI output** — The model is constrained to return typed JSON (`severity`, `category`, `file`, `line`, `message`, `description`, `suggestion`), making results machine-parseable and UI-renderable without prompt fragility.

---

## Key Features

| Feature | Description | Status |
|---|---|---|
| **GitHub OAuth** | Full OAuth 2.0 flow — connect any repo with `repo` + `read:user` scopes | ✅ Live |
| **AI PR Analysis** | Llama 3.3 70B via Groq analyzes unified diffs for bugs, security issues, performance and code smells | ✅ Live |
| **Structured Review Output** | JSON schema enforced: `severity`, `category`, `file`, `line`, `message`, `description`, `suggestion` | ✅ Live |
| **Quality Score** | 0–100 code quality score with visual progress bar | ✅ Live |
| **GitHub Comment Posting** | Auto-posts formatted Markdown review comment directly on the PR | ✅ Live |
| **Discord ChatOps** | Rich embed notifications with score, severity breakdown, and PR link | ✅ Live |
| **Language Detection** | Detects 15+ languages from file extensions, scopes AI analysis accordingly | ✅ Live |
| **Async Background Reviews** | Reviews run in FastAPI BackgroundTasks — non-blocking request response | ✅ Live |
| **Review History** | Persistent SQLite storage of all reviews with metadata | ✅ Live |
| **Configurable Analysis** | Per-user toggles: security, performance, code smell checks, auto-post | ✅ Live |
| **Dynamic CI Linting** | GitHub Actions detects changed file types and runs language-specific linters | ✅ Live |
| **Auto-Deploy Pipeline** | Push-to-main triggers Vercel (frontend) + Render (backend) deploys | ✅ Live |
| **Slack Integration** | Parallel notification channel support | 🔜 Planned |
| **Webhook Trigger Mode** | Trigger reviews from GitHub Actions on PR open | 🔜 Planned |
| **RBAC & Multi-Tenant** | Organization-level access control | 🔬 Experimental |

---

## System Architecture

### Overall Architecture

```mermaid
graph TB
    subgraph Client["Client Layer"]
        UI[Next.js 16 Frontend<br/>shadcn/ui + Tailwind]
    end

    subgraph API["API Layer"]
        FA[FastAPI Backend<br/>Python 3.12]
        AUTH[Auth Router<br/>/auth/*]
        GH[GitHub Router<br/>/github/*]
        REV[Reviews Router<br/>/reviews/*]
        USR[Users Router<br/>/users/*]
    end

    subgraph AI["AI Engine"]
        GROQ[Groq API<br/>Llama 3.3 70B]
        AREV[ai_reviewer.py<br/>Prompt Builder + Parser]
    end

    subgraph External["External Services"]
        GHA[GitHub API<br/>OAuth + REST v3]
        DISC[Discord<br/>Webhook API]
    end

    subgraph Storage["Persistence"]
        DB[(SQLite<br/>aiosqlite async)]
    end

    UI -->|REST + JWT Bearer| FA
    FA --> AUTH
    FA --> GH
    FA --> REV
    FA --> USR
    AUTH -->|OAuth Code Exchange| GHA
    GH -->|List Repos + PRs| GHA
    REV -->|Fetch Diff + Files| GHA
    REV -->|Post Review Comment| GHA
    REV -->|BackgroundTask| AREV
    AREV -->|Structured Prompt| GROQ
    GROQ -->|JSON Response| AREV
    REV -->|Rich Embed| DISC
    FA <-->|async SQLAlchemy| DB
```

### User Flow

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant UI as Next.js Frontend
    participant API as FastAPI Backend
    participant GH as GitHub API
    participant AI as Groq / Llama 3.3
    participant DB as SQLite
    participant DC as Discord

    Dev->>UI: Opens PRism, clicks "Connect GitHub"
    UI->>API: GET /auth/login
    API->>GH: Redirect → github.com/login/oauth/authorize
    GH-->>Dev: GitHub consent screen
    Dev->>GH: Approves OAuth scopes
    GH->>API: GET /auth/callback?code=...
    API->>GH: POST /login/oauth/access_token
    GH-->>API: access_token
    API->>GH: GET /user (profile)
    API->>DB: Upsert user record
    API-->>UI: Redirect /dashboard?token=<JWT>
    UI->>UI: Store JWT in localStorage

    Dev->>UI: Selects repo + PR → "Start Review"
    UI->>API: POST /reviews/trigger {repo, pr_number}
    API->>GH: GET /repos/{repo}/pulls/{pr} (metadata)
    API->>DB: Insert Review (status=pending)
    API-->>UI: {review_id, status: "pending"}
    Note over API: BackgroundTask spawned

    API->>GH: GET /repos/{repo}/pulls/{pr} (diff)
    API->>GH: GET /repos/{repo}/pulls/{pr}/files
    API->>AI: Chat completion (system prompt + diff)
    AI-->>API: {summary, score, comments[]}
    API->>DB: Update Review (status=reviewed)
    API->>GH: POST /repos/{repo}/issues/{pr}/comments
    API->>DC: POST webhook (rich embed)

    Dev->>UI: Views /dashboard/review/{id}
    UI->>API: GET /reviews/{review_id}
    API->>DB: Query review record
    API-->>UI: Full review JSON
```

### GitHub OAuth Flow

```mermaid
flowchart LR
    A[User] -->|"GET /auth/login"| B[FastAPI]
    B -->|"302 redirect"| C["github.com/login/oauth/authorize<br/>scope: repo, read:user, user:email"]
    C -->|"User grants access"| D["GitHub → callback URL<br/>?code=XXXXX"]
    D -->|"GET /auth/callback?code="| E[FastAPI]
    E -->|"POST access_token exchange"| F[GitHub OAuth]
    F -->|"access_token"| E
    E -->|"GET /user"| G[GitHub API]
    G -->|"User profile"| E
    E -->|"Upsert user<br/>Issue JWT (HS256, 7d)"| H[(SQLite)]
    E -->|"302 /dashboard?token=JWT"| I[Next.js]
    I -->|"localStorage.setItem"| J[Client Session]
    J -->|"Authorization: Bearer JWT"| K[Subsequent API calls]
```

### AI Review Pipeline

```mermaid
flowchart TD
    A[POST /reviews/trigger] --> B[Fetch PR metadata from GitHub]
    B --> C[Create Review record — status: pending]
    C --> D[Return 202 immediately to client]
    D --> E[BackgroundTask: _run_review]

    E --> F[Fetch unified diff\nAccept: application/vnd.github.v3.diff]
    F --> G[Fetch changed file list\nGET /pulls/:n/files]
    G --> H[detect_languages\nFile extension mapping — 15+ langs]
    H --> I[Build structured prompt\nSystem: PRISM persona + JSON schema\nUser: diff + languages + enabled checks]
    I --> J[Groq API\nmodel: llama-3.3-70b-versatile\ntemp: 0.1 / max_tokens: 4096]
    J --> K[Strip markdown fences\nParse JSON response]
    K --> L{Parse OK?}
    L -->|Yes| M[Extract summary, score, comments]
    L -->|No| N[Fallback: score=50, empty comments]
    M --> O[Update Review record — status: reviewed]
    N --> O
    O --> P{auto_post_comments?}
    P -->|Yes| Q[Format GitHub Markdown comment\nbuild_github_comment]
    Q --> R[POST /repos/.../issues/.../comments]
    P --> S{discord_webhook_url?}
    S -->|Yes| T[Build rich Discord embed\ncolor coded by severity]
    T --> U[POST webhook URL]
```

### CI/CD Pipeline

```mermaid
flowchart LR
    subgraph Trigger
        A[git push / PR]
    end

    subgraph CI["GitHub Actions: ci.yml"]
        B[Backend Job\nPython 3.12]
        C[Frontend Job\nNode.js 20]
        D[Language-Aware Linting\nOn PRs only]

        B --> B1[pip install deps]
        B1 --> B2[ruff check]
        B2 --> B3[pytest tests/]

        C --> C1[npm install]
        C1 --> C2[eslint]
        C2 --> C3[next build]

        D --> D1[Detect changed extensions\n.py .js .ts .go Dockerfile .tf]
        D1 --> D2[Conditional linting\nruff / ESLint / hadolint / golangci]
        D2 --> D3[Job Summary output]
    end

    subgraph Deploy["GitHub Actions: deploy.yml (main only)"]
        E[Frontend → Vercel\nvercel pull + build + deploy]
        F[Backend → Render\ncurl deploy hook]
    end

    A --> CI
    CI --> Deploy
```

### ChatOps Event Pipeline

```mermaid
flowchart TD
    A[AI Review Completes] --> B{discord_webhook_url\nconfigured?}
    B -->|No| Z[Skip]
    B -->|Yes| C[Build Discord embed]
    C --> D{critical_count > 0?}
    D -->|Yes| E[color: Red 0xFF4444\nstatus: Needs Attention 🔴]
    D -->|No| F{warning_count > 0?}
    F -->|Yes| G[color: Amber 0xFFAA00\nstatus: Warnings Found 🟡]
    F -->|No| H[color: Green 0x22CC88\nstatus: Looks Good ✅]
    E --> I[Embed fields:\nRepo · Status · Quality Score bar · Issues breakdown]
    G --> I
    H --> I
    I --> J[POST webhook_url\ntimeout: 10s]
    J --> K{HTTP 200 or 204?}
    K -->|Yes| L[✅ Notification delivered]
    K -->|No| M[Silently fail — non-blocking]
```

---

## Tech Stack

### Backend

| Layer | Technology | Purpose |
|---|---|---|
| **Runtime** | Python 3.12 | Async-first, type-annotated |
| **Framework** | FastAPI 0.115 | High-performance async REST API, OpenAPI docs |
| **AI** | Groq SDK + Llama 3.3 70B | Low-latency LLM inference for diff analysis |
| **ORM** | SQLAlchemy 2.0 (async) | Async database sessions with type safety |
| **Database** | SQLite + aiosqlite | Zero-config persistence, swappable to Postgres |
| **Auth** | GitHub OAuth 2.0 + JWT (HS256) | Stateless session management |
| **HTTP Client** | httpx (async) | Non-blocking GitHub API + Groq calls |
| **Settings** | pydantic-settings | Type-validated env var configuration |
| **Deployment** | Render.com | Container-based web service |

### Frontend

| Layer | Technology | Purpose |
|---|---|---|
| **Framework** | Next.js 16 (App Router) | SSR/SSG, file-system routing |
| **Language** | TypeScript 5 | Type safety across all components |
| **UI Library** | shadcn/ui | Headless, accessible component primitives |
| **Styling** | Tailwind CSS v4 | Utility-first, design-token driven |
| **Icons** | Lucide React | Consistent icon system |
| **HTTP** | Axios | API client with interceptors |
| **Deployment** | Vercel | Edge-optimized, automatic preview deploys |

### DevOps & Infrastructure

| Layer | Technology | Purpose |
|---|---|---|
| **CI/CD** | GitHub Actions | Test, lint, deploy pipeline |
| **Containerization** | Docker | Backend container for consistent deploys |
| **Python Linting** | Ruff | Fast Rust-based linter replacing flake8/isort |
| **JS/TS Linting** | ESLint 9 | Next.js optimized lint rules |
| **Dockerfile Linting** | hadolint | Dockerfile best practice enforcement |
| **Secret Management** | GitHub Secrets | VERCEL_TOKEN, RENDER_DEPLOY_HOOK_URL |
| **Monitoring** | `/health` endpoint | Render health check compatibility |

---

## Getting Started

### Prerequisites

- Python **3.12+**
- Node.js **20+**
- A **GitHub OAuth App** (free, takes 2 minutes)
- A **Groq API key** (free tier available at [console.groq.com](https://console.groq.com))

---

### Step 1 — Create a GitHub OAuth App

1. Navigate to **GitHub → Settings → Developer Settings → OAuth Apps → New OAuth App**
2. Fill in the form:
   - **Application name**: `PRism` (or any name)
   - **Homepage URL**: `http://localhost:3000`
   - **Authorization callback URL**: `http://localhost:3000/auth/callback`
3. Click **Register application**
4. Copy your **Client ID** and generate a **Client Secret**

> **Production note:** Update the callback URL to your deployed frontend URL before going live.

---

### Step 2 — Backend Setup

```bash
# Clone the repository
git clone https://github.com/wizardwithcodehazard/PRism.git
cd PRism/backend

# Copy and configure environment variables
cp .env.example .env
```

Edit `backend/.env`:

```env
GITHUB_CLIENT_ID=your_github_client_id
GITHUB_CLIENT_SECRET=your_github_client_secret
GROQ_API_KEY=your_groq_api_key_from_console.groq.com
SECRET_KEY=generate-a-random-32-char-secret
FRONTEND_URL=http://localhost:3000
DATABASE_URL=sqlite+aiosqlite:///./prism.db
```

```bash
# Install dependencies
pip install -r requirements.txt

# Start the development server
uvicorn main:app --reload --port 8000
```

Backend runs at `http://localhost:8000`
Interactive API docs: `http://localhost:8000/docs`

---

### Step 3 — Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Configure environment
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Start the development server
npm run dev
```

Frontend runs at `http://localhost:3000`

---

### Step 4 — Run Tests

```bash
cd backend
PYTHONPATH=. \
GITHUB_CLIENT_ID=test \
GITHUB_CLIENT_SECRET=test \
GROQ_API_KEY=test \
SECRET_KEY=test_secret_key \
DATABASE_URL=sqlite+aiosqlite:///./test.db \
FRONTEND_URL=http://localhost:3000 \
pytest tests/ -v
```

---

### Docker Setup (Backend)

```bash
cd backend

# Build the container
docker build -t prism-backend .

# Run with environment variables
docker run -p 8000:8000 \
  -e GITHUB_CLIENT_ID=your_id \
  -e GITHUB_CLIENT_SECRET=your_secret \
  -e GROQ_API_KEY=your_groq_key \
  -e SECRET_KEY=your_secret_key \
  -e FRONTEND_URL=http://localhost:3000 \
  prism-backend
```

---

### Troubleshooting

<details>
<summary><strong>OAuth callback returns 422 or redirect loop</strong></summary>

The `Authorization callback URL` in your GitHub OAuth App settings must exactly match what the backend sends. For local dev, this must be `http://localhost:3000/auth/callback`. Trailing slashes and `https` vs `http` mismatches will cause failures.

</details>

<details>
<summary><strong>Groq API returns empty or malformed response</strong></summary>

PRism handles JSON parse failures gracefully with a fallback response (`score: 50, comments: []`). If reviews consistently return the fallback, verify your `GROQ_API_KEY` is valid and has available quota at [console.groq.com](https://console.groq.com).

</details>

<details>
<summary><strong>SQLite "database is locked" on concurrent requests</strong></summary>

SQLite has limited concurrency. For production workloads with multiple concurrent review triggers, migrate to PostgreSQL by changing `DATABASE_URL` to a `postgresql+asyncpg://` connection string and adding `asyncpg` to `requirements.txt`. The async SQLAlchemy ORM is already compatible.

</details>

<details>
<summary><strong>CORS errors in browser</strong></summary>

Ensure `FRONTEND_URL` in `backend/.env` exactly matches the origin your frontend is served from (including port). The CORS middleware uses this value directly.

</details>

---

## Configuration Reference

### Backend Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `GITHUB_CLIENT_ID` | ✅ | — | GitHub OAuth App client ID |
| `GITHUB_CLIENT_SECRET` | ✅ | — | GitHub OAuth App client secret |
| `GROQ_API_KEY` | ✅ | — | Groq API key for Llama inference |
| `SECRET_KEY` | ✅ | `changeme` | JWT signing secret — use a strong random value |
| `FRONTEND_URL` | ✅ | `http://localhost:3000` | Frontend origin for CORS and OAuth redirect |
| `DATABASE_URL` | ✅ | `sqlite+aiosqlite:///./prism.db` | SQLAlchemy async database URL |

### User Settings (Per-User, Stored in DB)

| Setting | Type | Default | Description |
|---|---|---|---|
| `auto_post_comments` | bool | `true` | Automatically post AI review as GitHub PR comment |
| `check_security` | bool | `true` | Include security vulnerability detection |
| `check_performance` | bool | `true` | Include performance bottleneck detection |
| `check_code_smells` | bool | `true` | Include code smell and style analysis |
| `discord_webhook_url` | string | `null` | Discord channel webhook for ChatOps notifications |
| `block_on_critical` | int | `1` | *(Future)* Block PR merge if >= N critical issues |
| `block_on_warnings` | int | `10` | *(Future)* Block PR merge if >= N warnings |

---

## CI/CD Pipeline

PRism ships with two GitHub Actions workflows:

### `ci.yml` — Continuous Integration

Triggers on push to `main`/`develop` and on pull requests to `main`.

| Job | Runner | Steps |
|---|---|---|
| **Backend (FastAPI)** | ubuntu-latest | Install deps → `ruff check` → `pytest tests/` |
| **Frontend (Next.js)** | ubuntu-latest | `npm install` → `eslint` → `next build` |
| **Language-Aware Linting** | ubuntu-latest | Detect changed extensions → conditional linting per language |

The **Language-Aware Linting** job is a meta-linter — it detects what types of files changed in a PR and runs only the relevant tools:

```
.py          → ruff (E, F, W rules)
.js/.jsx     → ESLint (Next.js config)
.ts/.tsx     → ESLint (Next.js config)
Dockerfile   → hadolint (warning threshold)
.tf          → tflint (planned)
.go          → golangci-lint (planned)
```

### `deploy.yml` — Continuous Deployment

Triggers on push to `main`. Both jobs are opt-in via repository variables:

```bash
# Enable Vercel deployment
gh variable set VERCEL_ENABLED --body "true"

# Enable Render deployment
gh variable set RENDER_ENABLED --body "true"
```

Required GitHub Secrets:

| Secret | Required For |
|---|---|
| `VERCEL_TOKEN` | Frontend deploy |
| `VERCEL_ORG_ID` | Frontend deploy |
| `VERCEL_PROJECT_ID` | Frontend deploy |
| `RENDER_DEPLOY_HOOK_URL` | Backend deploy |

---

## Deployment

### Frontend → Vercel

```bash
# Option A: GitHub integration (recommended)
# 1. Import the repo in Vercel
# 2. Set root directory to "frontend"
# 3. Set environment variable: NEXT_PUBLIC_API_URL=https://your-backend.onrender.com

# Option B: CLI deploy
cd frontend
npm install -g vercel
vercel --prod
```

### Backend → Render

1. Create a new **Web Service** in Render, pointing to the `backend/` directory
2. Set build command: `pip install -r requirements.txt`
3. Set start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Add all environment variables from `.env.example`
5. Set the health check path to `/health`

Update your GitHub OAuth App's callback URL to `https://your-backend.onrender.com/auth/callback` for production. Wait — actually the callback is handled on the frontend: update it to `https://your-frontend.vercel.app/auth/callback` and ensure `FRONTEND_URL` in Render env vars matches your Vercel domain.

---

## ChatOps Integration

### Discord Setup

1. In your Discord server, go to **Channel Settings → Integrations → Webhooks → New Webhook**
2. Name it `PRism`, assign it to your `#code-reviews` channel
3. Copy the webhook URL
4. In PRism, navigate to **Dashboard → Settings** and paste the webhook URL

Every completed review will send a rich embed to your channel:

```
🔮 PRism Review — fix: authentication bypass in login handler
─────────────────────────────────────────
Repository    │ myorg/api-service
Status        │ 🔴 Needs Attention
Quality Score │ 63/100 [██████░░░░]
Issues Found  │ 🔴 2 Critical · 🟡 4 Warnings · 🔵 1 Info
─────────────────────────────────────────
The PR introduces a session fixation vulnerability...
[View PR →]
```

Color coding: 🔴 Red (critical issues) · 🟡 Amber (warnings only) · 🟢 Green (clean)

---

## API Reference

The FastAPI backend auto-generates interactive Swagger UI at `/docs` and ReDoc at `/redoc`.

### Authentication Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/auth/login` | Redirect to GitHub OAuth consent screen |
| `GET` | `/auth/callback` | Handle OAuth callback, set JWT session |
| `GET` | `/auth/me` | Return current authenticated user profile |
| `POST` | `/auth/logout` | Clear session cookie |

### GitHub Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/github/repos` | List repos accessible to authenticated user |
| `GET` | `/github/repos/{owner}/{repo}/pulls` | List open PRs for a specific repository |

### Review Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/reviews/trigger` | Trigger AI review for `{repo, pr_number}` — async |
| `GET` | `/reviews/` | List all reviews for current user (newest first, limit 50) |
| `GET` | `/reviews/{id}` | Full review detail including AI comments array |

### User Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/users/settings` | Fetch current user's review configuration |
| `PATCH` | `/users/settings` | Update review settings (toggles, webhook URL) |

### Review Response Schema

```json
{
  "id": 42,
  "repo": "owner/repo",
  "pr_number": 17,
  "pr_title": "feat: add rate limiting middleware",
  "pr_author": "alice",
  "pr_url": "https://github.com/owner/repo/pull/17",
  "base_branch": "main",
  "head_branch": "feat/rate-limit",
  "status": "reviewed",
  "issues_count": 3,
  "critical_count": 1,
  "warning_count": 2,
  "info_count": 0,
  "lines_added": 142,
  "lines_deleted": 18,
  "ai_summary": "The PR adds rate limiting middleware with Redis...",
  "detected_languages": ["Python", "YAML"],
  "comments": [
    {
      "severity": "critical",
      "category": "security",
      "file": "middleware/rate_limit.py",
      "line": 34,
      "message": "Hardcoded Redis password in source code",
      "description": "The Redis password is embedded directly in the source file...",
      "suggestion": "Move credentials to environment variables and use a secrets manager."
    }
  ],
  "created_at": "2025-06-15T09:42:11.000Z"
}
```

---

## Engineering Concepts

<details>
<summary><strong>ChatOps</strong></summary>

ChatOps brings operational workflows into team communication platforms. Instead of requiring developers to check dashboards, PRism pushes review results directly to Discord — where the team is already active. This reduces context-switching and ensures critical findings surface in the right place, at the right time, to the right audience.

</details>

<details>
<summary><strong>GitHub OAuth 2.0</strong></summary>

PRism uses GitHub's authorization code flow — the most secure OAuth grant type for server-side applications. The client never sees the access token; it is exchanged server-side and stored in the database. A short-lived JWT (`HS256`, 7-day expiry) is issued to the client for subsequent API authentication, decoupling session management from GitHub's token lifecycle.

</details>

<details>
<summary><strong>Structured LLM Output</strong></summary>

PRism constrains the LLM to return a strict JSON schema rather than free-form text. The system prompt enforces the exact shape of the response. Temperature is set to `0.1` (near-deterministic) to minimize hallucination and maximize consistency. A regex post-processor strips any markdown fences the model adds despite instructions — this is a known LLM behavior even with explicit prohibitions.

</details>

<details>
<summary><strong>Asynchronous Background Processing</strong></summary>

Review jobs are dispatched as FastAPI `BackgroundTask` instances — the HTTP response returns `202 Accepted` immediately while the actual diff-fetch → AI-call → GitHub-comment pipeline runs in the background. This keeps p99 request latency well under 1 second regardless of Groq response time. The frontend polls or re-fetches the review detail to show completion.

</details>

<details>
<summary><strong>Event-Driven Architecture</strong></summary>

The review pipeline is structured as a sequential event chain: trigger → fetch → analyze → persist → notify. Each stage is decoupled — the Discord notification has no knowledge of the AI module, and the GitHub comment post is gated by a user preference flag. This makes individual stages testable and replaceable without cascading changes.

</details>

<details>
<summary><strong>Dynamic Language Detection</strong></summary>

Rather than hardcoding language-specific prompts, PRism infers the programming languages in a PR from file extension mappings. This detection feeds both the AI prompt (scoping its analysis) and the CI pipeline (selecting which linters to invoke). It currently covers 15+ languages including Python, TypeScript, Go, Rust, Java, C#, PHP, and infrastructure-as-code formats.

</details>

<details>
<summary><strong>Diff Truncation Strategy</strong></summary>

LLM context windows are finite. PRism implements a symmetric truncation strategy for very large diffs: it preserves the first and last `N/2` characters and inserts a visible marker at the truncation point. This ensures both the beginning of the diff (where context and imports live) and the end (where recent changes typically are) remain visible to the model.

</details>

---

## Scalability & Roadmap

PRism's current architecture is intentionally simple — SQLite, single-process, BackgroundTasks. This is the correct starting point. Here is the migration path as load grows:

### Phase 1 — Current (Single Instance)

```
FastAPI (single process)
├── BackgroundTasks (in-process)
└── SQLite (file-based)
```

Handles: ~50 concurrent review triggers, single deployment region

### Phase 2 — Horizontally Scalable

```
FastAPI (multiple workers via gunicorn)
├── Redis + Celery (distributed task queue)
├── PostgreSQL (connection pooling via pgBouncer)
└── Shared volume or S3 for diff storage
```

Handles: ~500+ concurrent users, multi-region with read replicas

### Phase 3 — Enterprise / Kubernetes

```
Kubernetes cluster
├── FastAPI Deployment (3+ replicas, HPA)
├── Worker Deployment (Celery workers, auto-scaled)
├── PostgreSQL (managed — AWS RDS / Cloud SQL)
├── Redis (managed — Elasticache / Memorystore)
├── Ingress (nginx / Traefik with TLS)
└── Monitoring (Prometheus + Grafana)
```

Handles: multi-tenant organizations, SLA-bound response times, audit logging

### Integration Expansion

| Integration | Effort | Impact |
|---|---|---|
| **Slack** | Low — same webhook pattern as Discord | Reaches more enterprise teams |
| **Microsoft Teams** | Low — Adaptive Cards API | Enterprise prerequisite for many orgs |
| **GitHub Actions trigger** | Medium — GitHub App + webhook | Zero-touch automation on PR open |
| **Linear / Jira** | Medium — issue creation API | Auto-file tickets for critical findings |
| **PagerDuty** | Low — events API | Alert on-call for severity-critical PRs |

---

## Future Scope

The following features are not implemented but are architecturally straightforward extensions:

<details>
<summary><strong>Planned Features</strong></summary>

**GitHub Actions Auto-Trigger**
Convert PRism into a GitHub App that receives `pull_request.opened` webhook events, eliminating the need for manual review triggers. The backend would verify the webhook signature and enqueue a review job automatically.

**Merge Gate Enforcement**
The `block_on_critical` and `block_on_warnings` fields are already in the User model. The missing piece is a GitHub Check Run API integration — posting a failing check when thresholds are exceeded, which prevents merging without explicit override.

**Multi-Repository Organization Dashboard**
Aggregate review analytics across all repos in a GitHub organization — trending quality scores, most-common issue categories, top contributors by review quality.

**Review Diff Export**
Export review results as a structured report (PDF, JSON, or CSV) for compliance or retrospective use.

**Incremental Re-Review**
When a developer pushes new commits to an open PR, automatically re-run the review and diff only the new changes against the prior review — reducing API cost and noise.

</details>

<details>
<summary><strong>Experimental Ideas</strong></summary>

**Agentic PR Suggestions**
Rather than only commenting, an agentic mode would propose concrete code fixes as GitHub suggestions that developers can apply with one click.

**LLM Debugging Assistant**
A conversational interface on the review detail page — "explain this finding in more detail", "show me a fixed version", "is this a false positive?"

**Fine-Tuned Review Model**
Fine-tune a smaller, faster model on accepted/rejected PR comment history from the team to personalize review style and reduce false positives over time.

**RBAC for Organizations**
Role-based access: `admin` (configure org-wide settings), `reviewer` (trigger and view reviews), `viewer` (read-only dashboard access).

**Analytics Dashboard**
Time-series charts of quality scores per repo, issue category breakdown over time, PR merge time correlation with review score.

**Vector Search on Past Reviews**
Embed past review comments and enable semantic search — "show me all past findings similar to this one" — to build institutional code quality memory.

</details>

---

## Demo Guide

### Recommended Demo Flow (8 minutes)

**1. Architecture walkthrough (2 min)**
- Open the Mermaid architecture diagram in this README
- Walk through the data flow: GitHub OAuth → FastAPI → Groq → GitHub comment → Discord
- Highlight the async background task pattern — zero blocking on the API layer

**2. Live OAuth + Dashboard (1 min)**
- Click "Connect GitHub" from the landing page
- Show the GitHub consent screen with scopes (`repo`, `read:user`, `user:email`)
- Land on the dashboard — show the empty review history

**3. Trigger a real review (2 min)**
- Navigate to "New Review"
- Select a repo with open PRs
- Trigger a review — show the `status: pending` immediate response
- Watch the review complete and appear in the dashboard

**4. Review detail walkthrough (2 min)**
- Open the completed review
- Walk through the quality score, severity breakdown
- Show a critical finding: file path, line number, description, suggestion
- Open the actual GitHub PR — show the auto-posted comment in GitHub's UI

**5. Discord ChatOps (30 sec)**
- Pre-configure a webhook before the demo
- Show the Discord embed that appeared in the channel during step 3
- Highlight: color coding, score bar, direct PR link

**6. Scalability discussion (30 sec)**
- Reference the Phase 2/3 architecture in this README
- Mention the SQLite → PostgreSQL swap is a single config line change
- Mention the BackgroundTasks → Celery migration path

### What to Emphasize

- **Sub-30-second review time** — set expectations before triggering
- **Structured output** — the AI doesn't just write freeform text; every finding has a typed schema
- **Self-hostable** — this isn't a SaaS black box; you own the data and the deployment
- **The CI pipeline reviews PRism itself** — the repo dogfoods its own dynamic linting concept

---

## Repository Structure

```
PRism/
├── .github/
│   └── workflows/
│       ├── ci.yml              # Backend tests + Frontend build + Language-aware linting
│       └── deploy.yml          # Vercel (frontend) + Render (backend) deploy triggers
│
├── backend/
│   ├── routers/
│   │   ├── auth.py             # GitHub OAuth flow (/auth/*)
│   │   ├── github.py           # Repo + PR listing (/github/*)
│   │   ├── reviews.py          # Review trigger + history (/reviews/*)
│   │   └── users.py            # User settings (/users/*)
│   ├── tests/
│   │   └── test_api.py         # FastAPI TestClient integration tests
│   ├── ai_reviewer.py          # Groq/Llama prompt builder, response parser, GitHub comment formatter
│   ├── auth_utils.py           # JWT create + validate, get_current_user dependency
│   ├── config.py               # Pydantic Settings — all env vars
│   ├── database.py             # Async SQLAlchemy engine, session factory, Base
│   ├── discord_notify.py       # Discord webhook rich embed builder
│   ├── github_client.py        # GitHub OAuth helpers + REST API client
│   ├── main.py                 # FastAPI app, CORS, router registration, lifespan
│   ├── models.py               # SQLAlchemy ORM models: User, Review
│   ├── Dockerfile              # Production container for Render
│   ├── requirements.txt        # Python dependencies (pinned)
│   └── .env.example            # Environment variable template
│
├── frontend/
│   ├── app/
│   │   ├── auth/               # OAuth callback handler page
│   │   ├── dashboard/
│   │   │   ├── new-review/     # Repo + PR selector, review trigger
│   │   │   ├── review/         # Review detail — findings, score, comments
│   │   │   ├── reviews/        # Review history list
│   │   │   └── settings/       # User preferences, webhook config
│   │   ├── layout.tsx          # Root layout with theme provider
│   │   └── page.tsx            # Landing page — hero, features, how-it-works
│   ├── components/
│   │   └── ui/                 # shadcn/ui component primitives
│   ├── lib/                    # Shared utilities
│   └── public/                 # Static assets
│
├── assets/
│   └── banner.png              # Project banner (used in README)
│
├── LICENSE
└── README.md
```

### Suggested Improvements

<details>
<summary><strong>Folder structure additions</strong></summary>

```
PRism/
├── docs/                       # Extended documentation
│   ├── architecture.md         # Detailed system design
│   ├── contributing.md         # Contribution guidelines
│   └── deployment.md           # Detailed deployment runbook
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/
│       └── security.yml        # Dependabot + CodeQL scanning
├── backend/
│   └── migrations/             # Alembic migration scripts (for Postgres upgrade)
└── scripts/
    ├── setup.sh                # One-command local setup script
    └── seed_demo.py            # Seed DB with demo review data
```

</details>

---

## Contributing

Contributions are welcome. Please read the guidelines before opening a PR.

**Development setup:** Follow the [Getting Started](#getting-started) guide above.

**Before submitting a PR:**

1. Run `ruff check .` in `backend/` and fix any linting errors
2. Run `pytest tests/ -v` in `backend/` — all tests must pass
3. Run `npm run lint` in `frontend/` — no ESLint errors
4. Run `npm run build` in `frontend/` — production build must succeed
5. Update this README if you add or change any API endpoints, env vars, or configuration

**Commit message convention:** `type(scope): description`

```
feat(ai): add retry logic for Groq API failures
fix(auth): correct JWT expiry timezone handling
docs(readme): add Kubernetes deployment section
refactor(reviews): extract diff truncation to utility module
```

**Issue labels:**

| Label | Meaning |
|---|---|
| `bug` | Something broken in existing functionality |
| `enhancement` | New feature or improvement |
| `good first issue` | Suitable for first-time contributors |
| `security` | Security-related finding or fix |
| `devops` | CI/CD, deployment, infrastructure |

---

<div align="center">

Built with FastAPI · Next.js · Groq · GitHub API

</div>
