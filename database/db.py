# ============================================================
# database/db.py — Async SQLite connection & schema setup
# Uses aiosqlite for non-blocking database operations
# ============================================================

import aiosqlite
import logging
from config import settings

logger = logging.getLogger(__name__)

# Global connection pool (single connection reused across the app)
_db: aiosqlite.Connection | None = None


async def get_db() -> aiosqlite.Connection:
    """Return the active database connection (opens if needed)."""
    global _db
    if _db is None:
        _db = await aiosqlite.connect(settings.DATABASE_PATH)
        _db.row_factory = aiosqlite.Row  # Return rows as dict-like objects
        await _db.execute("PRAGMA journal_mode=WAL")  # Better concurrency
        await _db.execute("PRAGMA foreign_keys=ON")
    return _db


async def close_db():
    """Close the database connection on shutdown."""
    global _db
    if _db:
        await _db.close()
        _db = None
        logger.info("Database connection closed.")


async def init_db():
    """
    Create all tables if they don't exist.
    Called once at bot startup.
    """
    db = await get_db()

    # ── users ─────────────────────────────────────────────────
    await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id     INTEGER PRIMARY KEY,
            username    TEXT,
            full_name   TEXT,
            phone       TEXT,
            join_date   TEXT DEFAULT (datetime('now')),
            is_blocked  INTEGER DEFAULT 0
        )
    """)

    # ── channels (force-subscribe list) ──────────────────────
    await db.execute("""
        CREATE TABLE IF NOT EXISTS channels (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            channel_id  TEXT UNIQUE NOT NULL,
            title       TEXT,
            invite_link TEXT
        )
    """)

    # ── categories (main menu buttons) ───────────────────────
    await db.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            emoji       TEXT DEFAULT '📁',
            is_active   INTEGER DEFAULT 1,
            sort_order  INTEGER DEFAULT 0
        )
    """)

    # ── content (files / videos per category) ────────────────
    await db.execute("""
        CREATE TABLE IF NOT EXISTS content (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id  INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
            title        TEXT,
            file_id      TEXT,          -- Telegram file_id
            file_type    TEXT,          -- 'video' | 'document' | 'photo' | 'text'
            caption      TEXT,
            created_at   TEXT DEFAULT (datetime('now'))
        )
    """)

    # ── admins ────────────────────────────────────────────────
    await db.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            user_id     INTEGER PRIMARY KEY,
            added_at    TEXT DEFAULT (datetime('now'))
        )
    """)

    # ── ai_conversations (Groq chat history per user) ────────
    await db.execute("""
        CREATE TABLE IF NOT EXISTS ai_conversations (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            role        TEXT NOT NULL,   -- 'user' | 'assistant'
            message     TEXT NOT NULL,
            created_at  TEXT DEFAULT (datetime('now'))
        )
    """)

    await db.commit()

    # Seed default channels from .env
    await _seed_channels(db)
    # Seed default categories
    await _seed_categories(db)

    logger.info("✅ Database initialized successfully.")


async def _seed_channels(db: aiosqlite.Connection):
    """Insert required channels from config if not already present."""
    for ch in settings.required_channels:
        await db.execute(
            "INSERT OR IGNORE INTO channels (channel_id, title, invite_link) VALUES (?, ?, ?)",
            (ch, ch, f"https://t.me/{ch.lstrip('@')}")
        )
    await db.commit()


async def _seed_categories(db: aiosqlite.Connection):
    """Insert default categories if the table is empty."""
    cursor = await db.execute("SELECT COUNT(*) FROM categories")
    count = (await cursor.fetchone())[0]
    if count == 0:
        default_categories = [
            ("Free Fire", "🎮", 1),
            ("AZAMOV ACADEMY", "📚", 2),
            ("PUBG MOBILE", "🎯", 3),
        ]
        await db.executemany(
            "INSERT INTO categories (name, emoji, sort_order) VALUES (?, ?, ?)",
            default_categories
        )
        await db.commit()
        logger.info("Seeded default categories.")
