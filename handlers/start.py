from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from keyboards.kb import phone_kb, role_kb, buyer_menu_kb, seller_menu_kb, admin_menu_kb
from data.mock_data import MOCK_USERS, ADMINS

router = Router()

# ─── Session ─────────────────────────────────────────────────────────────────
user_sessions = {}

def get_session(telegram_id: int):
    return user_sessions.get(telegram_id)

def set_session(telegram_id: int, data: dict):
    user_sessions[telegram_id] = data

def get_menu(role: str):
    if role == "admin":  return admin_menu_kb()
    if role == "seller": return seller_menu_kb()
    return buyer_menu_kb()

# ─── States ───────────────────────────────────────────────────────────────────
class AuthState(StatesGroup):
    waiting_phone = State()
    waiting_role  = State()

# ─── /start ───────────────────────────────────────────────────────────────────
@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()

    # Admin tekshiruvi
    if message.from_user.id in ADMINS:
        set_session(message.from_user.id, {"id": message.from_user.id, "name": "Admin", "role": "admin"})
        await message.answer(
            "👨‍💼 <b>Admin paneliga xush kelibsiz!</b>\n\nBarchasini boshqaring:",
            parse_mode="HTML", reply_markup=admin_menu_kb()
        )
        return

    session = get_session(message.from_user.id)
    if session:
        role_name = {"buyer": "Xaridor", "seller": "Sotuvchi"}.get(session["role"], "")
        await message.answer(
            f"👋 Qaytib keldingiz, <b>{session['name']}</b>! ({role_name})",
            parse_mode="HTML", reply_markup=get_menu(session["role"])
        )
        return

    await message.answer(
        "👋 <b>Bozor.uz</b> botiga xush kelibsiz!\n\n"
        "Davom etish uchun telefon raqamingizni yuboring:",
        parse_mode="HTML", reply_markup=phone_kb()
    )
    await state.set_state(AuthState.waiting_phone)

# ─── Telefon ─────────────────────────────────────────────────────────────────
@router.message(AuthState.waiting_phone, F.contact)
async def handle_contact(message: Message, state: FSMContext):
    phone = message.contact.phone_number.replace("+", "")
    user  = MOCK_USERS.get(phone)

    if user:
        set_session(message.from_user.id, {**user, "telegram_id": message.from_user.id})
        role_name = {"buyer": "Xaridor 🛍", "seller": "Sotuvchi 🏪"}.get(user["role"], "")
        await state.clear()

        if user["role"] == "seller" and not user.get("approved"):
            await message.answer(
                "⏳ <b>Hisobingiz hali tasdiqlanmagan.</b>\n\n"
                "Admin tez orada ko'rib chiqadi. Kuting!",
                parse_mode="HTML", reply_markup=buyer_menu_kb()
            )
            return

        await message.answer(
            f"✅ <b>Xush kelibsiz, {user['name']}!</b>\n({role_name})",
            parse_mode="HTML", reply_markup=get_menu(user["role"])
        )
    else:
        # Yangi foydalanuvchi — rol tanlash
        await state.update_data(phone=phone, name=message.from_user.full_name)
        await state.set_state(AuthState.waiting_role)
        await message.answer(
            "✅ Telefon qabul qilindi!\n\nSiz kimsan?",
            reply_markup=role_kb()
        )

# ─── Rol tanlash ─────────────────────────────────────────────────────────────
@router.message(AuthState.waiting_role, F.text.in_(["🛍 Xaridor sifatida kirish", "🏪 Sotuvchi sifatida kirish"]))
async def handle_role(message: Message, state: FSMContext):
    data  = await state.get_data()
    role  = "buyer" if "Xaridor" in message.text else "seller"
    phone = data.get("phone", "")
    name  = data.get("name", message.from_user.full_name)

    new_user = {"id": message.from_user.id, "name": name, "phone": phone, "role": role, "telegram_id": message.from_user.id}

    if role == "seller":
        new_user.update({"shop_name": f"{name} Shop", "balance": 0, "approved": False})
        MOCK_USERS[phone] = new_user
        set_session(message.from_user.id, new_user)
        await state.clear()
        await message.answer(
            "🎉 <b>Sotuvchi sifatida ro'yxatdan o'tdingiz!</b>\n\n"
            "⏳ Adminlar hisobingizni tekshirib, tez orada tasdiqlaydi.\n"
            "Tasdiqlangach, barcha funksiyalar ochiladi.",
            parse_mode="HTML", reply_markup=buyer_menu_kb()
        )
    else:
        MOCK_USERS[phone] = new_user
        set_session(message.from_user.id, new_user)
        await state.clear()
        await message.answer(
            f"🎉 <b>Xush kelibsiz, {name}!</b>\n\nXarid qilishni boshlang:",
            parse_mode="HTML", reply_markup=buyer_menu_kb()
        )
