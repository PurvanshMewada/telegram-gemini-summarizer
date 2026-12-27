import os
import re
import sys
import httpx

token = os.getenv("TELEGRAM_BOT_TOKEN", "")
secret = os.getenv("TELEGRAM_WEBHOOK_SECRET", "")
base_url = os.getenv("PUBLIC_BASE_URL", "").rstrip("/")

if not token or not secret or not base_url:
    sys.exit("Set TELEGRAM_BOT_TOKEN, TELEGRAM_WEBHOOK_SECRET and PUBLIC_BASE_URL.")
if not re.fullmatch(r"[A-Za-z0-9_-]{1,256}", secret):
    sys.exit("TELEGRAM_WEBHOOK_SECRET has an invalid format.")
if not base_url.startswith("https://"):
    sys.exit("PUBLIC_BASE_URL must start with https://")

response = httpx.post(
    f"https://api.telegram.org/bot{token}/setWebhook",
    json={
        "url": f"{base_url}/telegram/webhook",
        "secret_token": secret,
        "allowed_updates": ["message", "edited_message"],
        "drop_pending_updates": False,
    },
    timeout=20,
)
response.raise_for_status()
data = response.json()
if not data.get("ok"):
    sys.exit(f"Telegram rejected webhook setup: {data}")
print("Webhook configured successfully.")
