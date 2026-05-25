from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton

from keyboards.kb import seller_menu_kb, seller_orders_kb, seller_order_detail_kb, seller_products_kb, withdraw_kb
from data.mock_data import MOCK_ORDERS, MOCK_PRODUCTS, MOCK_USERS, format_price, get_seller_orders, get_seller_products
from handlers.start import get_session

router = Router()

class AddProductState(StatesGroup):
    name        = State()
    price       = State()
    description = State()
    category    = State()

# ─── Buyurtmalar ─────────────────────────────────────────────────────────────
@router.message(F.text == "📦 Buyurtmalar")
async def seller_orders(message: Message):
    s = get_session(message.from_user.id)
    if not s or s.get("role") != "seller":
        return
    orders = get_seller_orders(s.get("id", 3))
    if not orders:
        await message.answer("📦 Hali buyurtma yo'q.", reply_markup=seller_menu_kb())
        return
    text = f"📦 <b>Buyurtmalar ({len(orders)} ta):</b>\n\n"
    for o in orders:
        text += f"• {o['order_number']} — {o['status_uz']} — {format_price(o['total'])}\n"
    await message.answer(text, parse_mode="HTML", reply_markup=seller_orders_kb(orders))

@router.callback_query(F.data.startswith("sorder_") & ~F.data.startswith("sorder_confirm_"))
async def seller_order_detail(callback: CallbackQuery):
    oid   = int(callback.data.split("_")[1])
    order = MOCK_ORDERS.get(oid)
    if not order:
        await callback.answer("Topilmadi", show_alert=True)
        return
    items = "\n".join(f"  • {i['name']} ×{i['qty']} — {format_price(i['price']*i['qty'])}" for i in order["items"])
    text  = (
        f"📦 <b>{order['order_number']}</b>\n━━━━━━━━━━━━━━\n"
        f"📊 {order['status_uz']}\n📅 {order['created_at']}\n"
        f"📍 {order['address']}\n\n"
        f"🛍 <b>Mahsulotlar:</b>\n{items}\n━━━━━━━━━━━━━━\n"
        f"💰 <b>Jami: {format_price(order['total'])}</b>\n"
        f"💵 Sizga (10% chegirilib): <b>{format_price(int(order['total']*0.9))}</b>"
    )
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=seller_order_detail_kb(order))
    await callback.answer()

@router.callback_query(F.data.startswith("sorder_confirm_"))
async def seller_confirm_order(callback: CallbackQuery):
    oid = int(callback.data.split("_")[2])
    MOCK_ORDERS[oid]["status"]    = "confirmed"
    MOCK_ORDERS[oid]["status_uz"] = "✅ Tasdiqlandi"
    await callback.message.edit_text("✅ <b>Buyurtma tasdiqlandi!</b>\n\nMahsulotni omborga yetkazing.", parse_mode="HTML")
    await callback.answer("Tasdiqlandi!")

@router.callback_query(F.data == "seller_orders")
async def back_seller_orders(callback: CallbackQuery):
    s      = get_session(callback.from_user.id)
    orders = get_seller_orders(s.get("id", 3) if s else 3)
    text   = f"📦 <b>Buyurtmalar ({len(orders)} ta)</b>\n\n" + "".join(f"• {o['order_number']} — {o['status_uz']}\n" for o in orders)
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=seller_orders_kb(orders))
    await callback.answer()

# ─── Mahsulotlar ─────────────────────────────────────────────────────────────
@router.message(F.text == "🛍 Mahsulotlarim")
async def seller_products(message: Message):
    s        = get_session(message.from_user.id)
    if not s or s.get("role") != "seller":
        return
    products = get_seller_products(s.get("id", 3))
    if not products:
        await message.answer("🛍 Hali mahsulot yo'q. Qo'shing!", reply_markup=seller_menu_kb())
        return
    text = f"🛍 <b>Mahsulotlarim ({len(products)} ta):</b>\n\n"
    for p in products:
        status = "✅ Tasdiqlangan" if p["approved"] else "⏳ Kutmoqda"
        text  += f"• {p['name']} — {format_price(p['price'])} | {status}\n"
    await message.answer(text, parse_mode="HTML", reply_markup=seller_products_kb(products))

@router.callback_query(F.data.startswith("sprod_"))
async def seller_product_detail(callback: CallbackQuery):
    pid = int(callback.data.split("_")[1])
    p   = next((p for p in MOCK_PRODUCTS if p["id"] == pid), None)
    if not p:
        await callback.answer("Topilmadi", show_alert=True)
        return
    status = "✅ Tasdiqlangan" if p["approved"] else "⏳ Admin tekshirmoqda"
    text   = (
        f"📦 <b>{p['name']}</b>\n━━━━━━━━━━━━━━\n"
        f"💰 {format_price(p['price'])}\n"
        f"⭐ {p['rating']}/5 ({p['reviews']} izoh)\n"
        f"📊 {status}\n"
        f"📝 {p['description']}"
    )
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(text="🗑 O'chirish", callback_data=f"del_prod_{pid}"))
    b.row(InlineKeyboardButton(text="◀️ Orqaga", callback_data="back_seller_prods"))
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=b.as_markup())
    await callback.answer()

@router.callback_query(F.data == "back_seller_prods")
async def back_seller_prods(callback: CallbackQuery):
    s        = get_session(callback.from_user.id)
    products = get_seller_products(s.get("id", 3) if s else 3)
    await callback.message.edit_text("🛍 <b>Mahsulotlarim:</b>", parse_mode="HTML", reply_markup=seller_products_kb(products))
    await callback.answer()

# ─── Mahsulot qo'shish ───────────────────────────────────────────────────────
@router.message(F.text == "➕ Mahsulot qo'shish")
@router.callback_query(F.data == "add_product")
async def add_product_start(event, state: FSMContext):
    msg = event if isinstance(event, Message) else event.message
    await msg.answer("📦 <b>Yangi mahsulot qo'shish</b>\n\nMahsulot nomini yozing:", parse_mode="HTML")
    await state.set_state(AddProductState.name)
    if isinstance(event, CallbackQuery):
        await event.answer()

@router.message(AddProductState.name)
async def add_product_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("💰 Narxini yozing (so'mda, faqat raqam):\nMasalan: 150000")
    await state.set_state(AddProductState.price)

@router.message(AddProductState.price)
async def add_product_price(message: Message, state: FSMContext):
    try:
        price = int(message.text.replace(" ", "").replace(",", ""))
    except ValueError:
        await message.answer("❌ Faqat raqam kiriting! Masalan: 150000")
        return
    await state.update_data(price=price)
    await message.answer("📝 Tavsif yozing (qisqacha):")
    await state.set_state(AddProductState.description)

@router.message(AddProductState.description)
async def add_product_desc(message: Message, state: FSMContext):
    data = await state.get_data()
    await state.clear()

    s = get_session(message.from_user.id)
    new_product = {
        "id":          len(MOCK_PRODUCTS) + 1,
        "name":        data["name"],
        "category_id": 1,
        "price":       data["price"],
        "old_price":   None,
        "rating":      0.0,
        "reviews":     0,
        "in_stock":    False,
        "description": message.text,
        "seller_id":   s.get("id", 3) if s else 3,
        "seller":      s.get("shop_name", "Do'kon") if s else "Do'kon",
        "approved":    False,
    }
    MOCK_PRODUCTS.append(new_product)

    await message.answer(
        f"✅ <b>Mahsulot yuborildi!</b>\n\n"
        f"📦 {data['name']}\n"
        f"💰 {format_price(data['price'])}\n\n"
        f"⏳ Admin tekshirib, tez orada tasdiqlaydi.",
        parse_mode="HTML", reply_markup=seller_menu_kb()
    )

# ─── Balans ──────────────────────────────────────────────────────────────────
@router.message(F.text == "💰 Balansim")
async def seller_balance(message: Message):
    s = get_session(message.from_user.id)
    if not s or s.get("role") != "seller":
        return

    phone   = s.get("phone", "")
    user    = MOCK_USERS.get(phone, {})
    balance = user.get("balance", 0)
    orders  = get_seller_orders(s.get("id", 3))
    total   = sum(int(o["total"] * 0.9) for o in orders if o["status"] == "delivered")

    text = (
        f"💰 <b>Balansim</b>\n━━━━━━━━━━━━━━\n"
        f"💵 Joriy balans: <b>{format_price(balance)}</b>\n"
        f"📊 Jami daromad: <b>{format_price(total)}</b>\n"
        f"🏦 Platforma foizi: 10%\n\n"
        f"Yechib olish uchun tugmani bosing:"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=withdraw_kb())

@router.callback_query(F.data == "withdraw_request")
async def withdraw_request(callback: CallbackQuery):
    await callback.answer(
        "💳 Pul yechib olish so'rovi yuborildi!\nAdmin 1-2 ish kuni ichida ko'rib chiqadi.",
        show_alert=True
    )

# ─── Statistika ──────────────────────────────────────────────────────────────
@router.message(F.text == "📊 Statistika")
async def seller_stats(message: Message):
    s = get_session(message.from_user.id)
    if not s or s.get("role") != "seller":
        return
    orders    = get_seller_orders(s.get("id", 3))
    delivered = [o for o in orders if o["status"] == "delivered"]
    revenue   = sum(int(o["total"] * 0.9) for o in delivered)
    products  = get_seller_products(s.get("id", 3))
    approved  = [p for p in products if p["approved"]]

    text = (
        f"📊 <b>Statistika</b>\n━━━━━━━━━━━━━━\n"
        f"📦 Jami buyurtmalar: {len(orders)} ta\n"
        f"✅ Yakunlangan: {len(delivered)} ta\n"
        f"💰 Jami daromad: {format_price(revenue)}\n"
        f"🛍 Mahsulotlar: {len(products)} ta ({len(approved)} tasdiqlangan)\n"
        f"⭐ O'rtacha reyting: 4.6"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=seller_menu_kb())

# ─── Profil ──────────────────────────────────────────────────────────────────
@router.message(F.text == "👤 Profil")
async def seller_profile(message: Message):
    s = get_session(message.from_user.id)
    if not s or s.get("role") != "seller":
        return
    text = (
        f"👤 <b>Sotuvchi profili</b>\n━━━━━━━━━━━━━━\n"
        f"📛 {s.get('name')}\n"
        f"🏪 Do'kon: {s.get('shop_name', '—')}\n"
        f"📱 +{s.get('phone', '—')}\n"
        f"✅ Holat: Tasdiqlangan"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=seller_menu_kb())
