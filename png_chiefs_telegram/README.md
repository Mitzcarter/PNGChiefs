# PNG Chiefs official website → Telegram (free)

**Verified source**: https://nrlpng.co/news/ — publicly readable article listing and articles as of 30 November 2026. This is **not** an official Facebook reposting integration. Facebook was not verified as a reliable accessible post source, so it is deliberately NOT enabled.

## Setup
1. Create a free Telegram bot at https://t.me/BotFather using `/newbot`. Copy its token and do not disclose it.
2. Add your new bot to your Telegram group. Give it the right to post.
3. To discover your group ID: send a message to your group; if it is a group with bot privacy enabled, send a command mentioning your bot or temporarily disable privacy in BotFather and remove/re-add the bot. Then in a PRIVATE browser window visit `https://api.telegram.org/botYOUR_TOKEN/getUpdates` (replace YOUR_TOKEN). Find `chat.id`, commonly starting `-100`. Never share the full URL or token.
4. Create a **public** repository in GitHub. Upload `bot.py`, `requirements.txt`, and `.github/workflows/hourly.yml`. Preserve the folders.
5. In GitHub repository Settings > Secrets and variables > Actions > New repository secret, add `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`.
6. In GitHub > Actions > PNG Chiefs website to Telegram, choose Run workflow. The first successful run records current article URLs but intentionally **sends no old news**.
7. New articles detected at the hourly checks will then appear in the group with headline, short preview, source link, and possibly a publicly accessible article image. No Facebook content is collected.

## Troubleshooting
- If Actions is missing: ensure `.github/workflows/hourly.yml` is on the default branch and GitHub Actions is enabled.
- If GitHub cannot commit `seen.json`: set repository Settings > Actions > General > Workflow permissions > Read and write permissions (if permitted by your account), then rerun. The workflow requests `contents: write`.
- If `getUpdates` reports no group: send a new command from the group to the bot, then retry.
- If messages don't post: check Actions run logs; confirm bot is in the right group with posting permissions and chat ID is correct.
- If no news appears: first run only establishes a baseline, and later runs only send articles newly detected in the top listing.
- GitHub scheduled jobs are best-effort; runs may be delayed. Public-repository scheduled workflows can be disabled after 60 days without repository activity. New announcements generate commits, but long inactive periods may require reopening Actions and re-enabling the workflow.
- This does not guarantee complete site coverage, article images, direct videos, or exact hour delivery. It only polls the current visible first news listing page.
- Article photos may be licensed; source attribution and links are included. Do not redistribute media without appropriate rights.
