# Portfolio readiness checklist

- [x] Add GitHub Actions CI and verify the test suite passes (10 tests passed on the upgrade branch).
- [ ] Create a Telegram bot using BotFather.
- [ ] Create a Gemini API key and verify current free-tier eligibility and quota.
- [ ] Deploy from GitHub to a Railway plan whose cost and usage limits you have checked.
- [ ] Attach persistent storage for SQLite or move state to a managed database; verify history survives a redeploy.
- [ ] Register the Telegram webhook with its secret token.
- [ ] Test text and supported article URLs end-to-end on a client test bot.
- [ ] Test `/short`, `/standard`, `/detailed`, `/hindi`, `/english`, `/history` and `/clearhistory` in Telegram.
- [ ] Test long input, inaccessible URL, bad key, quota exhaustion and duplicate updates.
- [ ] Capture real screenshots/video of the working bot.
- [ ] Publish the gig only with truthful claims and a clear scope.
- [ ] Never ask clients to send API secrets in public chat; have them enter secrets directly in their hosting dashboard.
