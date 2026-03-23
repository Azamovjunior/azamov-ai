# ============================================================
# handlers/admin.py — Full admin panel
# Manages users, content, categories, broadcasts via FSM
# ============================================================

import logging
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, BufferedInputFile
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from handlers.states import AdminStates
from keyboards.inline import (
    admin_main_keyboard,
    admin_categories_keyboard,
    admin_content_list_keyboard,
    confirm_keyboard,
)
from keyboards.reply import main_menu_keyboard, remove_keyboard
from database.queries import (
    is_admin, get_all_users, count_users,
    get_categories, get_content_by_category,
    add_category, delete_category,
    add_content, delete_content,
    get_channels,
)
from utils.export import export_users_csv

logger = logging.getLogger(__name__)
router = Router()


# ── Admin guard decorator helper ─────────────────────────────

async def _admin_check(user_id: int, event) -> bool:
    """Return True if user is admin; reply with error otherwise."""
    if await is_admin(user_id):
        return True
    if isinstance(event, Message):
        await event.answer("⛔ Sizda admin huquqlari yo'q.")
    elif isinstance(event, CallbackQuery):
        await event.answer("⛔ Admin huquqi talab etiladi.", show_alert=True)
    return False


# ══════════════════════════════════════════════════════════════
#  /admin — Open admin panel
# ══════════════════════════════════════════════════════════════

@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext):
    if not await _admin_check(message.from_user.id, message):
        return
    await state.clear()
    await message.answer(
        "👑 <b>Admin Panel</b>\n\nKerakli amalni tanlang:",
        parse_mode="HTML",
        reply_markup=admin_main_keyboard(),
    )


# ── Back to admin panel ───────────────────────────────────────

@router.callback_query(F.data == "admin:back")
async def admin_back(callback: CallbackQuery, state: FSMContext):
    if not await _admin_check(callback.from_user.id, callback):
        return
    await state.clear()
    await callback.answer()
    await callback.message.edit_text(
        "👑 <b>Admin Panel</b>\n\nKerakli amalni tanlang:",
        parse_mode="HTML",
        reply_markup=admin_main_keyboard(),
    )


# ══════════════════════════════════════════════════════════════
#  USERS — View & Export
# ══════════════════════════════════════════════════════════════

@router.callback_query(F.data == "admin:stats")
async def admin_stats(callback: CallbackQuery):
    if not await _admin_check(callback.from_user.id, callback):
        return
    await callback.answer()
    total = await count_users()
    await callback.message.answer(
        f"📊 <b>Statistika</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{total}</b>",
        parse_mode="HTML",
    )


@router.callback_query(F.data == "admin:users")
async def admin_users(callback: CallbackQuery):
    if not await _admin_check(callback.from_user.id, callback):
        return
    await callback.answer()
    users = await get_all_users()

    if not users:
        await callback.message.answer("👥 Hali foydalanuvchilar yo'q.")
        return

    # Show last 20 users to avoid message length limits
    lines = []
    for u in users[:20]:
        username = f"@{u['username']}" if u.get("username") else u.get("full_name", "—")
        phone = u.get("phone") or "—"
        lines.append(f"• {username} | 📱 {phone} | 🆔 {u['user_id']}")

    text = (
        f"👥 <b>So'nggi 20 foydalanuvchi</b> (jami: {len(users)}):\n\n"
        + "\n".join(lines)
    )
    await callback.message.answer(text, parse_mode="HTML")


@router.callback_query(F.data == "admin:csv")
async def admin_export_csv(callback: CallbackQuery, bot: Bot):
    if not await _admin_check(callback.from_user.id, callback):
        return
    await callback.answer("📥 CSV tayyorlanmoqda...")
    csv_buffer = await export_users_csv()
    await bot.send_document(
        chat_id=callback.from_user.id,
        document=BufferedInputFile(csv_buffer.read(), filename="users.csv"),
        caption="📥 Foydalanuvchilar ro'yxati",
    )


# ══════════════════════════════════════════════════════════════
#  CATEGORY — Add & Delete
# ══════════════════════════════════════════════════════════════

@router.callback_query(F.data == "admin:add_category")
async def admin_add_category_start(callback: CallbackQuery, state: FSMContext):
    if not await _admin_check(callback.from_user.id, callback):
        return
    await callback.answer()
    await state.set_state(AdminStates.waiting_category_name)
    await callback.message.answer(
        "➕ Yangi kategoriya nomini kiriting:\n"
        "(Masalan: <code>VALORANT</code>)",
        parse_mode="HTML",
        reply_markup=remove_keyboard(),
    )


@router.message(AdminStates.waiting_category_name, F.text)
async def admin_category_name(message: Message, state: FSMContext):
    if not await _admin_check(message.from_user.id, message):
        return
    await state.update_data(cat_name=message.text.strip())
    await state.set_state(AdminStates.waiting_category_emoji)
    await message.answer(
        "🎨 Kategoriya uchun emoji kiriting:\n"
        "(Masalan: <code>🎮</code>)",
        parse_mode="HTML",
    )


@router.message(AdminStates.waiting_category_emoji, F.text)
async def admin_category_emoji(message: Message, state: FSMContext):
    if not await _admin_check(message.from_user.id, message):
        return
    data = await state.get_data()
    cat_name = data.get("cat_name", "Yangi")
    emoji = message.text.strip()

    cat_id = await add_category(cat_name, emoji)
    await state.clear()

    await message.answer(
        f"✅ Kategoriya qo'shildi!\n\n"
        f"{emoji} <b>{cat_name}</b> (ID: {cat_id})",
        parse_mode="HTML",
        reply_markup=admin_main_keyboard(),
    )


# ══════════════════════════════════════════════════════════════
#  CONTENT — Upload
# ══════════════════════════════════════════════════════════════

@router.callback_query(F.data == "admin:upload_content")
async def admin_upload_start(callback: CallbackQuery, state: FSMContext):
    if not await _admin_check(callback.from_user.id, callback):
        return
    await callback.answer()
    categories = await get_categories()
    if not categories:
        await callback.message.answer("❌ Avval kategoriya qo'shing.")
        return
    await callback.message.answer(
        "📁 Qaysi kategoriyaga kontent yuklaysiz?",
        reply_markup=admin_categories_keyboard(categories, "upload"),
    )


@router.callback_query(F.data.startswith("admin_cat:upload:"))
async def admin_upload_category_selected(callback: CallbackQuery, state: FSMContext):
    if not await _admin_check(callback.from_user.id, callback):
        return
    await callback.answer()
    cat_id = int(callback.data.split(":")[2])
    await state.update_data(upload_cat_id=cat_id)
    await state.set_state(AdminStates.waiting_content_file)
    await callback.message.answer(
        "📤 Fayl, video yoki rasm yuboring:\n"
        "(Sarlavha keyingi bosqichda so'raladi)",
        reply_markup=remove_keyboard(),
    )


@router.message(
    AdminStates.waiting_content_file,
    F.video | F.document | F.photo | F.audio
)
async def admin_upload_file(message: Message, state: FSMContext):
    if not await _admin_check(message.from_user.id, message):
        return

    # Extract file_id and type
    if message.video:
        file_id = message.video.file_id
        file_type = "video"
    elif message.document:
        file_id = message.document.file_id
        file_type = "document"
    elif message.photo:
        file_id = message.photo[-1].file_id  # Highest resolution
        file_type = "photo"
    elif message.audio:
        file_id = message.audio.file_id
        file_type = "audio"
    else:
        await message.answer("❌ Noto'g'ri fayl turi.")
        return

    await state.update_data(file_id=file_id, file_type=file_type)
    await state.set_state(AdminStates.waiting_content_title)
    await message.answer("✏️ Kontent uchun sarlavha kiriting:")


@router.message(AdminStates.waiting_content_title, F.text)
async def admin_upload_title(message: Message, state: FSMContext):
    if not await _admin_check(message.from_user.id, message):
        return
    data = await state.get_data()
    title = message.text.strip()

    content_id = await add_content(
        category_id=data["upload_cat_id"],
        title=title,
        file_id=data["file_id"],
        file_type=data["file_type"],
        caption=title,
    )
    await state.clear()
    await message.answer(
        f"✅ Kontent saqlandi! (ID: {content_id})\n"
        f"📄 Sarlavha: <b>{title}</b>",
        parse_mode="HTML",
        reply_markup=admin_main_keyboard(),
    )


# ══════════════════════════════════════════════════════════════
#  CONTENT — Delete
# ══════════════════════════════════════════════════════════════

@router.callback_query(F.data == "admin:delete_content")
async def admin_delete_content_start(callback: CallbackQuery):
    if not await _admin_check(callback.from_user.id, callback):
        return
    await callback.answer()
    categories = await get_categories()
    if not categories:
        await callback.message.answer("❌ Kategoriyalar mavjud emas.")
        return
    await callback.message.answer(
        "🗑 Qaysi kategoriya kontentini o'chirmoqchisiz?",
        reply_markup=admin_categories_keyboard(categories, "delete"),
    )


@router.callback_query(F.data.startswith("admin_cat:delete:"))
async def admin_delete_category_selected(callback: CallbackQuery):
    if not await _admin_check(callback.from_user.id, callback):
        return
    await callback.answer()
    cat_id = int(callback.data.split(":")[2])
    content_list = await get_content_by_category(cat_id)

    if not content_list:
        await callback.message.answer("😔 Bu kategoriyada kontent yo'q.")
        return

    await callback.message.answer(
        "❌ O'chirmoqchi bo'lgan kontentni tanlang:",
        reply_markup=admin_content_list_keyboard(content_list),
    )


@router.callback_query(F.data.startswith("admin_del_content:"))
async def admin_confirm_delete(callback: CallbackQuery):
    if not await _admin_check(callback.from_user.id, callback):
        return
    await callback.answer()
    content_id = int(callback.data.split(":")[1])
    await callback.message.answer(
        f"⚠️ ID={content_id} kontentni o'chirishni tasdiqlaysizmi?",
        reply_markup=confirm_keyboard(
            yes_data=f"admin_del_confirm:{content_id}",
            no_data="admin:back",
        ),
    )


@router.callback_query(F.data.startswith("admin_del_confirm:"))
async def admin_do_delete(callback: CallbackQuery):
    if not await _admin_check(callback.from_user.id, callback):
        return
    await callback.answer()
    content_id = int(callback.data.split(":")[1])
    await delete_content(content_id)
    await callback.message.edit_text(
        f"✅ Kontent (ID: {content_id}) o'chirildi.",
        reply_markup=admin_main_keyboard(),
    )


# ══════════════════════════════════════════════════════════════
#  BROADCAST — Send message to all users
# ══════════════════════════════════════════════════════════════

@router.callback_query(F.data == "admin:broadcast")
async def admin_broadcast_start(callback: CallbackQuery, state: FSMContext):
    if not await _admin_check(callback.from_user.id, callback):
        return
    await callback.answer()
    await state.set_state(AdminStates.waiting_broadcast_msg)
    await callback.message.answer(
        "📢 Barcha foydalanuvchilarga yuboriladigan xabarni yozing:\n"
        "(HTML formatlash qo'llab-quvvatlanadi)",
        reply_markup=remove_keyboard(),
    )


@router.message(AdminStates.waiting_broadcast_msg, F.text)
async def admin_broadcast_send(message: Message, state: FSMContext, bot: Bot):
    if not await _admin_check(message.from_user.id, message):
        return
    await state.clear()

    broadcast_text = message.text.strip()
    users = await get_all_users()

    sent = 0
    failed = 0

    status_msg = await message.answer(
        f"📢 Xabar yuborilmoqda... (0/{len(users)})"
    )

    for i, user in enumerate(users, 1):
        try:
            await bot.send_message(
                chat_id=user["user_id"],
                text=f"📢 <b>Azamov AI xabari:</b>\n\n{broadcast_text}",
                parse_mode="HTML",
            )
            sent += 1
        except Exception as e:
            logger.warning(f"Broadcast failed for {user['user_id']}: {e}")
            failed += 1

        # Update status every 20 users
        if i % 20 == 0:
            try:
                await status_msg.edit_text(
                    f"📢 Xabar yuborilmoqda... ({i}/{len(users)})"
                )
            except Exception:
                pass

    await status_msg.edit_text(
        f"✅ Broadcast yakunlandi!\n\n"
        f"✔️ Yuborildi: {sent}\n"
        f"❌ Xatolik: {failed}\n"
        f"👥 Jami: {len(users)}",
    )
