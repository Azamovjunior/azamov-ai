# ============================================================
# handlers/states.py — FSM State Groups
# All Finite State Machine states used across handlers
# ============================================================

from aiogram.fsm.state import State, StatesGroup


class RegistrationStates(StatesGroup):
    """States for the user onboarding flow."""
    waiting_phone = State()          # Waiting for contact share


class AdminStates(StatesGroup):
    """States for admin panel operations."""
    waiting_category_name  = State()   # Admin types new category name
    waiting_category_emoji = State()   # Admin types emoji for category
    waiting_content_cat    = State()   # Admin picks category for upload
    waiting_content_file   = State()   # Admin uploads file/video
    waiting_content_title  = State()   # Admin types content title
    waiting_broadcast_msg  = State()   # Admin types broadcast message


class AIStates(StatesGroup):
    """States for the Groq AI chat flow."""
    chatting = State()                 # User is in AI chat mode
