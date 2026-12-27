# Freelance Sales Kit — Telegram AI Article Summarizer

Use this page to describe and sell the existing demo. Keep the scope and third-party costs clear.

## Short service listing

**Telegram AI Article Summarizer Bot — Custom Setup**

I can set up a Telegram AI assistant that supports natural conversations with recent follow-up context, plus quick (3-point), standard (5-point) or detailed (8-point) article summaries using Google Gemini. It includes English/Hindi preferences, personal summary history and scheduled backups.

**Included**
- Telegram bot setup and commands.
- Normal AI chat mode with recent conversation context and `/newchat` reset.\n- Plain-text summarization.
- Extraction and summarization of supported public HTML article pages.
- Three summary lengths: 3, 5 or 8 points.
- English/Hindi output preferences.
- Personal summary history and clear-history command.\n- Scheduled SQLite backups with local retention; optional off-site backup to a client-owned S3-compatible bucket.
- Client-specific welcome/help branding.
- Basic error handling and webhook security.
- Deployment to the client's hosting account and handover notes, depending on package.

**Demo:** https://t.me/Gemini_Article_Summarizer_Bot  
**Code:** https://github.com/PurvanshMewada/telegram-gemini-summarizer

**Starting fixed prices**
- Starter — ₹2,000.
- Standard — ₹3,500.
- Client-ready — ₹5,000.

Exact deliverables are agreed before work starts. API usage, hosting, subscriptions, maintenance and paid services are not included. The client owns and supplies their API keys and hosting account. Free-tier quotas and hosting availability are not guaranteed.

## Short outreach DM (under five lines)

Hi! I can build or customize a Telegram AI assistant with natural chat, follow-up context and article summarization.
Here's a live demo: https://t.me/Gemini_Article_Summarizer_Bot
Source: https://github.com/PurvanshMewada/telegram-gemini-summarizer
Fixed-price setup starts at ₹2,000 / $25. What features would you need?

## Scope questions before quoting

Ask the client in text:
1. Do they need Telegram only, or another platform too?
2. Should it summarize pasted text, public web articles, or both?
3. What summary length, tone or language do they want?
4. Do they already have Telegram, Gemini and hosting accounts?
5. Are any extra commands, branding or integrations required?

Do not promise support for every website. Some publishers block automated fetching; login-protected pages, PDFs and JavaScript-only pages are outside the current implementation.

## Package scope

### Starter — ₹2,000 / US$25
- Configure the existing bot for one client.
- Connect the client's Telegram bot token and Gemini API key.
- Test text input and supported public HTML article links.
- Provide basic usage instructions.

### Standard — ₹3,000 / US$35
- Everything in Starter.
- Agreed welcome/help text and basic branding.
- Deploy in the client's hosting account.
- Provide setup and handover notes.

### Client-ready — ₹5,000
- Everything in Standard.
- Quick, standard and detailed summary modes.
- English and Hindi language preferences.
- Personal history (latest 10 retained) and clear-history command.\n- Conversational AI mode with recent context and `/newchat` reset.\n- Scheduled local database backups; optional off-site backups using the client's own storage bucket.
- Custom welcome/help text and bot branding.
- Deployment assistance, source code and handover guide.
- One agreed revision round.

Large features, additional platforms, dashboards, databases, queues, complex scraping, maintenance and ongoing support require a separate written quote.

## Delivery and acceptance checklist

Before starting:
- Agree on exact features, package, price, delivery estimate and revision scope in writing.
- Confirm the client controls the Telegram, Gemini and hosting accounts.
- Never request secrets in public chat or commit secrets to GitHub.
- Have the client enter secrets directly into their private hosting environment variables.

Before handover:
- Test /start and /help.
- Test a short text input.
- Test at least one supported public article URL.
- Confirm each selected summary mode returns the correct number of points.
- Confirm language preferences, history retrieval and clear-history work.
- Confirm persistent storage is configured for both the SQLite database and local backup directory.\n- If off-site backup is part of the order, test upload to the client's S3-compatible bucket and agree its lifecycle/retention policy.
- Confirm errors are understandable for unsupported or blocked pages.
- Give the client source/deployment instructions and list any known limitations.

Do not promise a fixed delivery time until the requested scope and access are clear. A small setup may often take 1–2 days after requirements and access are ready, but custom work can take longer.

## Payment and communication safeguards

- Keep client communication in text; do not agree to voice/video calls.
- For Indian clients, use an appropriate UPI arrangement with guardian/bank involvement.
- For international clients, use a parent's PayPal account only with their permission and involvement.
- Be transparent about age and account ownership wherever a platform or payment provider requires it. Do not create accounts in violation of platform age rules.
- Do not pay a client to receive work, buy gift cards, share OTPs, install remote-access software, or disclose passwords/API keys.
- Do not start custom work until scope and payment milestones are agreed in writing.

## Honest product limitations

- Public HTML article pages only; publisher blocks, redirects, login walls, PDFs and JavaScript-rendered pages may not work.
- Gemini free-tier quotas, availability and model access vary and can change.
- Hosting providers may impose usage limits or charges. No unlimited or permanently free hosting/API usage is promised.
- The current lightweight SQLite design is for a single small instance, not high-volume multi-replica service. Persistent storage is required for the database and local backups. Off-site backup requires a client-owned S3-compatible bucket and may incur storage charges; it is not enabled by default.
