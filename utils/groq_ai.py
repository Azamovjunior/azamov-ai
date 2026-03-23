# ============================================================
# utils/groq_ai.py — Groq AI API integration
# Sends conversation history to Groq and returns AI response
# ============================================================

import logging
import aiohttp
from config import settings

logger = logging.getLogger(__name__)

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

# System prompt for the AI assistant
SYSTEM_PROMPT = """Siz Azamov AI yordamchisisiz. Siz o'zbek va rus tillarini bilasiz.
Foydalanuvchilarga do'stona, aniq va foydali javoblar bering.
Agar savol o'zbek tilida bo'lsa, o'zbek tilida javob bering.
Agar savol rus tilida bo'lsa, rus tilida javob bering.
Qisqa va tushunarli javoblar bering."""


async def ask_groq(messages: list[dict], user_message: str) -> str:
    """
    Send a conversation to Groq API and return the AI reply.

    Args:
        messages: Previous conversation history [{role, content}, ...]
        user_message: The latest user message

    Returns:
        AI response as a string, or an error message.
    """
    if not settings.GROQ_API_KEY:
        return "❌ Groq API kaliti sozlanmagan. Admin bilan bog'laning."

    # Build full message list with system prompt
    full_messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *messages,
        {"role": "user", "content": user_message},
    ]

    headers = {
        "Authorization": f"Bearer {settings.GROQ_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": full_messages,
        "max_tokens": 1024,
        "temperature": 0.7,
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                GROQ_API_URL,
                json=payload,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=30),
            ) as resp:
                if resp.status != 200:
                    error_body = await resp.text()
                    logger.error(f"Groq API error {resp.status}: {error_body}")
                    return f"❌ AI xatosi: {resp.status}. Keyinroq urinib ko'ring."

                data = await resp.json()
                return data["choices"][0]["message"]["content"].strip()

    except aiohttp.ClientTimeout:
        logger.error("Groq API timeout")
        return "⏳ AI vaqt tugadi. Iltimos, qayta urinib ko'ring."

    except Exception as e:
        logger.exception(f"Groq API unexpected error: {e}")
        return "❌ Kutilmagan xatolik yuz berdi. Keyinroq urinib ko'ring."
