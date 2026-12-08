# alfred-media

ALFRED SYSTEM reklama videolari va Telegram avto-post navbati.

- `reels/` : videolar (ochiq havola orqali Instagram/Telegramga joylanadi)
- `queue/posts.json` : navbat. `status: "pending"` va vaqti kelgan postlar kanalga o'zi chiqadi. `draft` joylanmaydi.
- `.github/workflows/telegram.yml` : har 15 daqiqada navbatni tekshiradi.
- Sirlar (Settings > Secrets > Actions): `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.
