# Telegram AI Article Summarizer

A customizable Telegram AI assistant with conversational chat, article summarization, English/Hindi preferences, personal history and scheduled database backups.

**Live demo:** [@Gemini_Article_Summarizer_Bot](https://t.me/Gemini_Article_Summarizer_Bot)  
**Source code:** https://github.com/PurvanshMewada/telegram-gemini-summarizer

## What it does

1. A user sends a text passage or a public article URL in Telegram.
2. The bot extracts readable text from supported HTML pages.
3. Gemini creates a 3-, 5- or 8-point summary in the user's selected language.
4. The bot saves the user's latest summaries and sends the result back in Telegram.

## Features

- Telegram bot with `/start` and `/help` commands.
- Normal conversational AI chat with follow-up context (`/chat`).\n- Switch back to article summarization with `/summary`; `/summarize TEXT` forces a one-off summary.\n- `/newchat` clears the recent conversation context.\n- Plain-text and supported public HTML article summarization.
- Quick (3-point), standard (5-point) and detailed (8-point) summaries.
- English and Hindi output preferences, saved per Telegram user.
- Personal summary history: latest five can be viewed; up to ten are retained per user.\n- Scheduled SQLite snapshots: immediate snapshot at startup, then every 24 hours by default, with seven-day local retention.\n- Optional off-site copies to a client-owned S3-compatible bucket.
- `/clearhistory` command to delete a user's saved summaries.
- Gemini model configurable through environment variables.
- Webhook secret verification.
- Input and download size limits, request timeouts and per-user cooldown.
- SQLite update deduplication for a single-instance deployment.
- Friendly error messages and health endpoint.
- No API keys or bot tokens stored in source code.

## Freelance setup packages

These are fixed-scope starting packages. Final scope is confirmed in writing before work begins.

| Package | Price | Includes |
|---|---:|---|
| Starter | ₹2,000 / US$25 | Configure the existing Telegram summarizer for one client, connect their Telegram bot and Gemini API key, and test text + supported article URLs. |
| Standard | ₹3,000 / US$35 | Starter, plus agreed branding/text changes, deployment to the client's hosting account, and setup handover notes. |
| Client-ready | ₹5,000 / custom quote | Branded bot, all three summary styles, English/Hindi preferences, personal history, deployment assistance, source code, handover guide and one revision round. |

**Not included unless separately agreed:** paid API usage, hosting bills, ongoing maintenance, high-volume processing, custom dashboards, login-protected sites, PDF extraction, or third-party subscriptions.

## Live demo

Open [@Gemini_Article_Summarizer_Bot](https://t.me/Gemini_Article_Summarizer_Bot) and send:
- `/start`
- A short text passage
- A public article URL

The demo is a shared demonstration instance. Do not send confidential, personal, copyrighted bulk, or sensitive material.

## Persistent storage requirement

Summary history, preferences and chat context are stored in SQLite. Attach a persistent volume and set `DATABASE_PATH=/data/bot_state.sqlite3` and `BACKUP_DIR=/data/backups`. The scheduled job snapshots SQLite immediately at startup and every 24 hours by default, keeping seven days of local snapshots. **The backup folder must be on persistent storage.** Local snapshots on an ephemeral filesystem can disappear with the container and are not a disaster-recovery backup. For off-site backups, configure the optional S3-compatible settings below using a bucket owned by the client. Keep a single application replica when using SQLite. No bucket is created and no cloud-storage charges are incurred automatically.

## Important operating limits

- Article links must be publicly accessible HTML pages. Some publishers block automated requests, require login, render content with JavaScript, or provide too little readable text. In those cases, users can paste the article text.
- PDFs, private pages and login-protected content are not supported by the current version.
- Gemini free-tier availability, quotas, model access and rate limits vary by account and can change. There is no unlimited-usage guarantee.
- Hosting providers can impose usage limits or charges. The client should review their provider's current plan and billing controls.
- This project is a lightweight starting point, not a claim of enterprise-grade or high-volume production readiness.

## Client-owned accounts and costs

For a client deployment, the client supplies and controls:
- A Telegram bot token created with [@BotFather](https://t.me/BotFather).
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).
- Their hosting account and any required billing or usage settings.

Never send API keys or bot tokens in public messages, GitHub issues, or source code. Configure them as private environment variables in the client's hosting dashboard. The client is responsible for third-party service terms, quotas and charges.

## Technical stack

- Python 3.12+
- FastAPI
- Telegram Bot API (webhook)
- Google Gemini API
- HTTPX
- BeautifulSoup
- SQLite

## Self-hosting

### Requirements

- Python 3.12+
- Telegram bot token
- Telegram webhook secret (1-256 characters: letters, numbers, `_` or `-`)
- Gemini API key
- Public HTTPS URL for the webhook

### Local setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
```

Set the required values in `.env`, then run:

```bash
set -a
source .env
set +a
uvicorn app:app --reload --port 8000
```

Health check: `http://localhost:8000/health`

Telegram webhooks require a publicly reachable HTTPS endpoint. Local incoming-message testing therefore needs a secure tunnel or deployed service.

### Railway deployment

1. Import the GitHub repository into the client's Railway account.
2. Add these private service variables:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_WEBHOOK_SECRET`
   - `GEMINI_API_KEY`
   - `GEMINI_MODEL` (optional; select a model available to the client's API project)
3. Generate a public HTTPS domain.
4. Register `https://YOUR-DOMAIN/telegram/webhook` as the Telegram webhook, using the same value as `TELEGRAM_WEBHOOK_SECRET` for Telegram's `secret_token`.
5. Open the bot in Telegram and test `/start`, plain text and a supported public article URL.

Review the hosting provider's current pricing, usage limits and billing controls before deployment. Do not assume any plan is permanently free or always-on.

## Environment variables

| Variable | Required | Description |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Yes | Token from BotFather |
| `TELEGRAM_WEBHOOK_SECRET` | Yes | Telegram webhook verification secret |
| `GEMINI_API_KEY` | Yes | Google AI Studio API key |
| `GEMINI_MODEL` | No | Model name; current code default is `gemini-3.5-flash-lite` |
| `DATABASE_PATH` | No | SQLite path; defaults to `bot_state.sqlite3`; set it on a persistent volume |\n| `BACKUP_DIR` | No | Local backup folder; defaults to `backups`; set it on persistent storage |\n| `BACKUP_INTERVAL_SECONDS` | No | Backup interval; defaults to 86400 (24 hours) |\n| `BACKUP_RETENTION_DAYS` | No | Local snapshot retention; defaults to 7 days |\n| `BACKUP_S3_BUCKET` | No | Optional client-owned S3-compatible bucket name |\n| `BACKUP_S3_ENDPOINT_URL` | No | Optional S3-compatible endpoint (leave blank for AWS S3) |\n| `BACKUP_S3_REGION` | No | S3 region; defaults to `auto` |\n| `BACKUP_S3_ACCESS_KEY_ID` | No | Optional off-site backup access key |\n| `BACKUP_S3_SECRET_ACCESS_KEY` | No | Optional off-site backup secret |
| `MAX_INPUT_CHARS` | No | Maximum input length; defaults to 12,000 |
| `LOG_LEVEL` | No | Logging level; defaults to `INFO` |

## Tests

Run:

```bash
pytest -q
```

The automated tests use mocks and do not consume Telegram or Gemini API quota.

## Production considerations

- SQLite is suitable for one small application instance. Use persistent storage for both the database and local backup directory. Configure an S3-compatible destination for off-site disaster recovery.
- Keep a single replica when using SQLite. Multiple replicas require shared storage and distributed idempotency/rate limiting.
- The fetcher blocks private IP destinations and redirects, but robust public deployment should add network-level egress controls or a fetch proxy that pins validated destination IPs.
- The webhook currently processes updates inline. Higher-traffic use should move work to a durable queue and acknowledge webhooks quickly.
- Before handling sensitive or confidential material, conduct a privacy, security, retention and compliance review.

## Customization

The bot can be adapted with agreed changes such as:
- Different summary length or tone.
- Custom welcome/help messages and bot branding.
- Additional Telegram commands.
- Client-specific output formatting.

Custom work is scoped and quoted before implementation. No third-party API, hosting plan or ongoing cost is included by default.
