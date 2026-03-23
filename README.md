# 🤖 Azamov AI Telegram Bot

Production-ready Telegram bot built with **aiogram 3**, **SQLite**, **FSM**, and **Groq AI**.

---

## 📁 Project Structure

```
azamov_ai_bot/
│
├── bot.py                  # Main entry point — starts polling
├── config.py               # Settings loader from .env
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
│
├── database/
│   ├── __init__.py
│   ├── db.py               # Async SQLite connection & schema init
│   └── queries.py          # All SQL query helper functions
│
├── handlers/
│   ├── __init__.py
│   ├── states.py           # FSM state groups
│   ├── start.py            # /start, phone auth, subscription check
│   ├── menu.py             # Main menu & content delivery
│   ├── ai_chat.py          # /ai — Groq AI chat
│   ├── admin.py            # /admin — full admin panel
│   └── errors.py           # Global error handler
│
├── keyboards/
│   ├── __init__.py
│   ├── reply.py            # Reply (bottom) keyboards
│   └── inline.py           # Inline keyboards
│
├── middlewares/
│   ├── __init__.py
│   ├── auth.py             # Registration check middleware
│   └── logging_mw.py       # Request logging middleware
│
├── utils/
│   ├── __init__.py
│   ├── subscription.py     # Channel subscription checker
│   ├── groq_ai.py          # Groq API integration
│   ├── export.py           # CSV export for admin
│   └── logger.py           # Logging configuration
│
└── logs/                   # Auto-created log files
```

---

## ⚡ Features

| Feature | Description |
|---|---|
| 🔐 Registration | Phone number auth via contact share |
| 📢 Force Subscribe | Users must join channels before access |
| 🎮 Dynamic Menu | Categories & content managed from admin panel |
| 👑 Admin Panel | Users, stats, CSV export, broadcast, content CRUD |
| 🤖 Groq AI Chat | /ai command with conversation history |
| 📊 Logging | Console + rotating file logs |
| 🔒 Middleware | Auth guard + request logging on every update |
| 🗃 SQLite | Async aiosqlite, WAL mode for concurrency |

---

## 🚀 Setup & Run

### 1. Clone & enter directory
```bash
git clone <your-repo>
cd azamov_ai_bot
```

### 2. Create virtual environment
```bash
python3 -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment
```bash
cp .env.example .env
nano .env   # Fill in your values
```

**Required `.env` values:**

| Key | Description |
|---|---|
| `BOT_TOKEN` | From [@BotFather](https://t.me/BotFather) |
| `ADMIN_IDS` | Your Telegram user ID (get from [@userinfobot](https://t.me/userinfobot)) |
| `REQUIRED_CHANNELS` | Channels for force-subscribe (e.g. `@mychannel`) |
| `GROQ_API_KEY` | From [console.groq.com](https://console.groq.com) (free) |

### 5. Run the bot
```bash
python bot.py
```

---

## 👑 Admin Commands

| Command/Button | Action |
|---|---|
| `/admin` | Open admin panel |
| 👥 Foydalanuvchilar | View last 20 users |
| 📊 Statistika | Total user count |
| 📥 CSV yuklab olish | Download all users as CSV |
| ➕ Kategoriya qo'shish | Add new menu category |
| 📤 Kontent yuklash | Upload video/file to a category |
| ❌ Kontent o'chirish | Delete content from a category |
| 📢 Broadcast | Send message to all users |

---

## 🤖 AI Commands (for users)

| Command | Action |
|---|---|
| `/ai` | Start AI chat with Groq |
| `/ai_clear` | Clear conversation history |
| `/menu` | Return to main menu |

---

## 🗃 Database Schema

```sql
users           -- Registered users with phone numbers
channels        -- Force-subscribe channel list
categories      -- Dynamic menu categories
content         -- Files/videos per category
admins          -- Admin user IDs
ai_conversations -- Groq chat history per user
```

---

## 🔧 Production Tips

1. **Use RedisStorage** instead of MemoryStorage for FSM if running multiple workers
2. **Use PostgreSQL** instead of SQLite for high traffic (replace aiosqlite with asyncpg)
3. **Use webhooks** instead of polling for production (`aiogram` supports both)
4. **Run with systemd or Docker** for auto-restart on failure
5. **Set LOG_LEVEL=WARNING** in production to reduce log volume

### Systemd service example
```ini
[Unit]
Description=Azamov AI Telegram Bot
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/azamov_ai_bot
ExecStart=/home/ubuntu/azamov_ai_bot/venv/bin/python bot.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

---

## 📝 License
MIT — Free to use and modify.
