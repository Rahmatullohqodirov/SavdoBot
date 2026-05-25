from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder


# ══════════════════════════════════════════════════════
#  UMUMIY
# ══════════════════════════════════════════════════════

def phone_kb() -> ReplyKeyboardMarkup:
    b = ReplyKeyboardBuilder()
    b.row(KeyboardButton(text="📱 Raqamni yuborish", request_contact=True))
    return b.as_markup(resize_keyboard=True)


def role_kb() -> ReplyKeyboardMarkup:
    b = ReplyKeyboardBuilder()
    b.row(KeyboardButton(text="🛍 Xaridor sifatida kirish"))
    b.row(KeyboardButton(text="🏪 Sotuvchi sifatida kirish"))
    return b.as_markup(resize_keyboard=True)


# ══════════════════════════════════════════════════════
#  XARIDOR
# ══════════════════════════════════════════════════════

def buyer_menu_kb() -> ReplyKeyboardMarkup:
    b = ReplyKeyboardBuilder()
    b.row(KeyboardButton(text="🛍 Mahsulotlar"), KeyboardButton(text="📦 Buyurtmalarim"))
    b.row(KeyboardButton(text="🔔 Bildirishnomalar"), KeyboardButton(text="👤 Profilim"))
    b.row(KeyboardButton(text="📞 Aloqa"), KeyboardButton(text="❓ Yordam"))
    return b.as_markup(resize_keyboard=True)


def categories_kb() -> InlineKeyboardMarkup:
    from data.mock_data import CATEGORIES
    b = InlineKeyboardBuilder()
    for cat in CATEGORIES:
        b.button(text=cat["name"], callback_data=f"cat_{cat['id']}")
    b.adjust(2)
    b.row(InlineKeyboardButton(text="🔍 Qidiruv", callback_data="search"))
    return b.as_markup()


def product_kb(product_id: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="🛒 Savatga qo'shish", callback_data=f"add_cart_{product_id}"))
    b.row(
        InlineKeyboardButton(text="❤️ Saqlash",   callback_data=f"wish_{product_id}"),
        InlineKeyboardButton(text="🔗 Ulashish",  callback_data=f"share_{product_id}"),
    )
    b.row(InlineKeyboardButton(text="◀️ Orqaga", callback_data="back_to_cats"))
    return b.as_markup()


def orders_kb(orders: list) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for o in orders:
        b.row(InlineKeyboardButton(text=f"{o['order_number']} — {o['status_uz']}", callback_data=f"order_{o['id']}"))
    return b.as_markup()


def order_detail_kb(order: dict) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="📍 Kuzatish", callback_data=f"track_{order['id']}"))
    if order["status"] == "delivered":
        b.row(
            InlineKeyboardButton(text="⭐ Izoh",      callback_data=f"review_{order['id']}"),
            InlineKeyboardButton(text="↩️ Qaytarish", callback_data=f"return_{order['id']}"),
        )
    if order["status"] == "pending":
        b.row(InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"cancel_{order['id']}"))
    b.row(InlineKeyboardButton(text="◀️ Orqaga", callback_data="back_to_orders"))
    return b.as_markup()


def tracking_kb(order_id: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(
        InlineKeyboardButton(text="🔄 Yangilash", callback_data=f"track_{order_id}"),
        InlineKeyboardButton(text="◀️ Orqaga",    callback_data=f"order_{order_id}"),
    )
    return b.as_markup()


def rating_kb(order_id: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for i in range(1, 6):
        b.button(text="⭐" * i, callback_data=f"rate_{order_id}_{i}")
    b.adjust(5)
    b.row(InlineKeyboardButton(text="◀️ Bekor", callback_data=f"order_{order_id}"))
    return b.as_markup()


def return_reason_kb(order_id: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    reasons = [("Rasm bilan mos emas", "wrong_photo"), ("Nuqsonli mahsulot", "defective"), ("Noto'g'ri o'lcham", "wrong_size"), ("Boshqa sabab", "other")]
    for text, reason in reasons:
        b.row(InlineKeyboardButton(text=text, callback_data=f"return_reason_{order_id}_{reason}"))
    b.row(InlineKeyboardButton(text="◀️ Bekor", callback_data=f"order_{order_id}"))
    return b.as_markup()


def profile_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(
        InlineKeyboardButton(text="📦 Buyurtmalar", callback_data="my_orders"),
        InlineKeyboardButton(text="❤️ Saqlanganlar", callback_data="wishlist"),
    )
    b.row(InlineKeyboardButton(text="⚙️ Sozlamalar", callback_data="settings"))
    return b.as_markup()


def help_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="💬 Operator", callback_data="contact_operator"))
    b.row(
        InlineKeyboardButton(text="❓ FAQ",                 callback_data="faq"),
        InlineKeyboardButton(text="📋 Qaytarish qoidalari", callback_data="return_policy"),
    )
    return b.as_markup()


# ══════════════════════════════════════════════════════
#  SOTUVCHI
# ══════════════════════════════════════════════════════

def seller_menu_kb() -> ReplyKeyboardMarkup:
    b = ReplyKeyboardBuilder()
    b.row(KeyboardButton(text="📦 Buyurtmalar"),    KeyboardButton(text="🛍 Mahsulotlarim"))
    b.row(KeyboardButton(text="💰 Balansim"),       KeyboardButton(text="📊 Statistika"))
    b.row(KeyboardButton(text="➕ Mahsulot qo'shish"), KeyboardButton(text="👤 Profil"))
    return b.as_markup(resize_keyboard=True)


def seller_orders_kb(orders: list) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for o in orders:
        b.row(InlineKeyboardButton(text=f"{o['order_number']} — {o['status_uz']}", callback_data=f"sorder_{o['id']}"))
    return b.as_markup()


def seller_order_detail_kb(order: dict) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    if order["status"] == "pending":
        b.row(InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"sorder_confirm_{order['id']}"))
    b.row(InlineKeyboardButton(text="◀️ Orqaga", callback_data="seller_orders"))
    return b.as_markup()


def seller_products_kb(products: list) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for p in products:
        status = "✅" if p["approved"] else "⏳"
        b.row(InlineKeyboardButton(text=f"{status} {p['name'][:35]}", callback_data=f"sprod_{p['id']}"))
    b.row(InlineKeyboardButton(text="➕ Yangi mahsulot", callback_data="add_product"))
    return b.as_markup()


def withdraw_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="💳 Pul yechib olish", callback_data="withdraw_request"))
    return b.as_markup()


# ══════════════════════════════════════════════════════
#  ADMIN
# ══════════════════════════════════════════════════════

def admin_menu_kb() -> ReplyKeyboardMarkup:
    b = ReplyKeyboardBuilder()
    b.row(KeyboardButton(text="📊 Statistika"),       KeyboardButton(text="📦 Buyurtmalar"))
    b.row(KeyboardButton(text="👥 Sotuvchilar"),      KeyboardButton(text="🛍 Mahsulotlar"))
    b.row(KeyboardButton(text="⏳ Kutayotgan so'rovlar"), KeyboardButton(text="💰 To'lovlar"))
    b.row(KeyboardButton(text="📢 Xabar yuborish"))
    return b.as_markup(resize_keyboard=True)


def admin_seller_requests_kb(requests: list) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for r in requests:
        b.row(InlineKeyboardButton(text=f"👤 {r['name']} — {r['shop_name']}", callback_data=f"areq_{r['id']}"))
    return b.as_markup()


def admin_seller_action_kb(seller_id: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(
        InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"approve_seller_{seller_id}"),
        InlineKeyboardButton(text="❌ Rad etish",  callback_data=f"reject_seller_{seller_id}"),
    )
    b.row(InlineKeyboardButton(text="◀️ Orqaga", callback_data="admin_requests"))
    return b.as_markup()


def admin_orders_kb(orders: list) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for o in orders:
        b.row(InlineKeyboardButton(text=f"{o['order_number']} — {o['status_uz']}", callback_data=f"aorder_{o['id']}"))
    return b.as_markup()


def admin_order_action_kb(order: dict) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    status_flow = {
        "pending":   ("✅ Tasdiqlash",    f"aorder_confirm_{order['id']}"),
        "confirmed": ("📦 Omborga olish", f"aorder_warehouse_{order['id']}"),
        "warehouse": ("🚚 Yo'lga chiqar", f"aorder_ship_{order['id']}"),
        "shipped":   ("🎉 Yetkazildi",    f"aorder_deliver_{order['id']}"),
    }
    if order["status"] in status_flow:
        label, cb = status_flow[order["status"]]
        b.row(InlineKeyboardButton(text=label, callback_data=cb))
    b.row(InlineKeyboardButton(text="◀️ Orqaga", callback_data="admin_orders"))
    return b.as_markup()
