# Telegram Gemini Article Summarizer

A Python Telegram bot that accepts plain text or a public HTML article URL and returns exactly five concise bullet points using the Gemini API.

## Features

- Telegram webhook integration with secret-token verification.
- Plain-text and public HTML article summarization.
- Gemini API integration with configurable model.
- Bounded input and article download size.
- HTTP timeouts, friendly errors and basic per-user cooldown.
- SQLite update deduplication that survives process restarts.
- Health endpoint for hosting platforms.
- Environment-variable configuration; no secrets committed.

## Requirements

- Python 3.12+
- A Telegram bot token from [@BotFather](https://t.me/BotFather)
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)
- A public HTTPS deployment URL for Telegram webhooks

Gemini free-tier eligibility and quotas vary by model, account and region. This project does not guarantee unlimited free usage. Hosting providers can also charge for compute, storage or bandwidth. Verify current plan limits before deployment.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env`, then run:

```bash
set -a
source .env
set +a
uvicorn app:app --reload --port 8000
```

Health check: `http://localhost:8000/health`

Telegram requires a publicly reachable HTTPS webhook, so local testing of incoming Telegram messages requires a secure tunnel or a deployed service.

## Railway deployment

1. Push this folder to a GitHub repository.
2. In Railway, create a project and deploy from that GitHub repository.
3. Add these Railway variables:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_WEBHOOK_SECRET` (1-256 characters: letters, numbers, `_` or `-`)
   - `GEMINI_API_KEY`
   - `GEMINI_MODEL` (choose a model available to your API project)
4. Generate a public HTTPS domain.
5. Set `PUBLIC_BASE_URL` locally to that domain and run `python set_webhook.py`, or call Telegram's `setWebhook` API with:
   - URL: `https://YOUR-DOMAIN/telegram/webhook`
   - `secret_token`: same value as `TELEGRAM_WEBHOOK_SECRET`
6. Open the bot in Telegram and send `/start`.

Railway's plan and usage rules change. Confirm the current Free plan and your account's spending settings before deploying. Do not assume a service is permanently free or always-on.

## Environment variables

| Variable | Required | Description |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Yes | BotFather token |
| `TELEGRAM_WEBHOOK_SECRET` | Yes | Telegram webhook secret |
| `GEMINI_API_KEY` | Yes | Google AI Studio API key |
| `GEMINI_MODEL` | No | Defaults to `gemini-2.5-flash` |
| `DATABASE_PATH` | No | Defaults to `bot_state.sqlite3` |
| `MAX_INPUT_CHARS` | No | Defaults to 12,000 |
| `LOG_LEVEL` | No | Defaults to `INFO` |

## Run tests

```bash
pytest -q
```

Tests use mocks and do not call Telegram or Gemini.

## Limitations and production hardening

- SQLite is appropriate for a single small instance. Use persistent storage for the database; ephemeral files can be lost on redeploy/restart.
- Run one replica when using SQLite. Multi-replica deployments need a shared database and distributed idempotency/rate limiting.
- The article fetcher rejects private IP resolutions and redirects, but DNS can change between validation and connection. For a public production service, add network-level egress controls or a fetch proxy that pins validated destination IPs.
- Some sites block bots, require login, render content with JavaScript, or expose little article text. Users can paste the text instead.
- The webhook processes updates inline. For higher traffic, move work to a durable queue and acknowledge webhooks quickly.
- This demo is not intended for confidential documents or high-volume commercial workloads without further privacy, security, monitoring and reliability review.
