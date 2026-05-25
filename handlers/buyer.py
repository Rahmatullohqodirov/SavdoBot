from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from keyboards.kb import *
from data.mock_data import *
from handlers.start import get_session

router = Router()

class SearchState(StatesGroup):
    waiting_query = State()

class ReviewState(StatesGroup):
    waiting_text = State()

# ─── Mahsulotlar ─────────────────────────────────────────────────────────────
@router.message(F.text == "🛍 Mahsulotlar")
async def show_categories(message: Message):
    await message.answer("🛍 <b>Kategoriyani tanlang:</b>", parse_mode="HTML", reply_markup=categories_kb())

@router.callback_query(F.data.startswith("cat_"))
async def show_category_products(callback: CallbackQuery):
    cat_id   = int(callback.data.split("_")[1])
    cat      = next((c for c in CATEGORIES if c["id"] == cat_id), None)
    products = [p for p in MOCK_PRODUCTS if p["category_id"] == cat_id and p["approved"]]

    if not products:
        await callback.answer("Bu kategoriyada hozircha mahsulot yo'q", show_alert=True)
        return

    text = f"<b>{cat['name']}</b> — {len(products)} ta mahsulot\n\n"
    for i, p in enumerate(products, 1):
        stock = "✅" if p["in_stock"] else "❌"
        price = format_price(p["price"])
        if p.get("old_price"):
            price = f"<s>{format_price(p['old_price'])}</s> → {format_price(p['price'])}"
        text += f"{i}. <b>{p['name']}</b>\n   💰 {price} | {stock} | ⭐{p['rating']}\n\n"

    b = InlineKeyboardBuilder()
    for p in products:
        b.row(InlineKeyboardButton(text=f"👁 {p['name'][:40]}", callback_data=f"prod_{p['id']}"))
    b.row(InlineKeyboardButton(text="◀️ Kategoriyalar", callback_data="back_to_cats"))

    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=b.as_markup())
    await callback.answer()

@router.callback_query(F.data.startswith("prod_"))
async def show_product(callback: CallbackQuery):
    pid     = int(callback.data.split("_")[1])
    product = next((p for p in MOCK_PRODUCTS if p["id"] == pid), None)
    if not product:
        await callback.answer("Mahsulot topilmadi", show_alert=True)
        return

    stock  = "✅ Stokda" if product["in_stock"] else "❌ Stokda yo'q"
    price  = format_price(product["price"])
    disc   = ""
    if product.get("old_price"):
        pct  = int((1 - product["price"] / product["old_price"]) * 100)
        disc = f"\n🏷 Chegirma: <b>{pct}%</b> (avval {format_price(product['old_price'])})"

    text = (
        f"📦 <b>{product['name']}</b>\n\n"
        f"💰 {price}{disc}\n"
        f"⭐ {product['rating']}/5 ({product['reviews']} izoh)\n"
        f"🏪 {product['seller']}\n"
        f"📊 {stock}\n\n"
        f"📝 {product['description']}"
    )
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=product_kb(pid))
    await callback.answer()

@router.callback_query(F.data.startswith("add_cart_"))
async def add_to_cart(callback: CallbackQuery):
    pid = int(callback.data.split("_")[2])
    p   = next((p for p in MOCK_PRODUCTS if p["id"] == pid), None)
    if not p["in_stock"]:
        await callback.answer("❌ Stokda yo'q!", show_alert=True)
        return
    await callback.answer(f"✅ {p['name'][:30]} savatga qo'shildi!", show_alert=True)

@router.callback_query(F.data.startswith("wish_"))
async def wishlist(callback: CallbackQuery):
    await callback.answer("❤️ Saqlanganlar ro'yxatiga qo'shildi!", show_alert=True)

@router.callback_query(F.data == "back_to_cats")
async def back_cats(callback: CallbackQuery):
    await callback.message.edit_text("🛍 <b>Kategoriyani tanlang:</b>", parse_mode="HTML", reply_markup=categories_kb())
    await callback.answer()

@router.callback_query(F.data == "search")
async def start_search(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("🔍 Mahsulot nomini yozing:")
    await state.set_state(SearchState.waiting_query)
    await callback.answer()

@router.message(SearchState.waiting_query)
async def handle_search(message: Message, state: FSMContext):
    q       = message.text.lower()
    results = [p for p in MOCK_PRODUCTS if q in p["name"].lower() and p["approved"]]
    await state.clear()

    if not results:
        await message.answer(f"😕 '{message.text}' bo'yicha hech narsa topilmadi.", reply_markup=buyer_menu_kb())
        return

    b = InlineKeyboardBuilder()
    for p in results:
        b.row(InlineKeyboardButton(text=f"👁 {p['name']}", callback_data=f"prod_{p['id']}"))

    await message.answer(f"🔍 <b>{len(results)} ta natija:</b>", parse_mode="HTML", reply_markup=b.as_markup())

# ─── Buyurtmalar ─────────────────────────────────────────────────────────────
@router.message(F.text == "📦 Buyurtmalarim")
async def show_orders(message: Message):
    s = get_session(message.from_user.id)
    if not s:
        await message.answer("⚠️ /start orqali kiring.")
        return
    orders = get_user_orders(s.get("id", 1))
    if not orders:
        await message.answer("📦 Hali buyurtma yo'q.", reply_markup=buyer_menu_kb())
        return
    text = f"📦 <b>Buyurtmalaringiz ({len(orders)} ta):</b>\n\n"
    for o in orders:
        text += f"• {o['order_number']} — {o['status_uz']} — {format_price(o['total'])}\n"
    await message.answer(text, parse_mode="HTML", reply_markup=orders_kb(orders))

@router.callback_query(F.data.startswith("order_"))
async def order_detail(callback: CallbackQuery):
    oid   = int(callback.data.split("_")[1])
    order = MOCK_ORDERS.get(oid)
    if not order:
        await callback.answer("Topilmadi", show_alert=True)
        return

    items = "\n".join(f"  • {i['name']} ×{i['qty']} — {format_price(i['price']*i['qty'])}" for i in order["items"])
    courier = f"\n🚴 {order['courier']} ({order['courier_phone']})" if order["courier"] else ""
    text = (
        f"📦 <b>{order['order_number']}</b>\n━━━━━━━━━━━━━━\n"
        f"📊 {order['status_uz']}\n📅 {order['created_at']}\n"
        f"🗓 Yetkazish: {order['estimated_delivery']}{courier}\n\n"
        f"🛍 <b>Mahsulotlar:</b>\n{items}\n\n"
        f"📍 {order['address']}\n━━━━━━━━━━━━━━\n"
        f"💰 <b>Jami: {format_price(order['total'])}</b>"
    )
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=order_detail_kb(order))
    await callback.answer()

@router.callback_query(F.data.startswith("track_"))
async def track_order(callback: CallbackQuery):
    oid   = int(callback.data.split("_")[1])
    order = MOCK_ORDERS.get(oid)
    all_steps = ["⏳ Tasdiqlanmoqda", "✅ Tasdiqlandi", "📦 Omborga keldi", "🚚 Yo'lda", "🎉 Yetkazildi"]
    steps     = STATUS_STEPS.get(order["status"], [])
    display   = []
    reached   = False
    for step in all_steps:
        if order["status"] == "delivered":
            display.append(f"✅ {step}")
        elif step == (steps[0] if steps else ""):
            display.append(f"🔵 {step}  ← Hozir")
            reached = True
        elif not reached:
            display.append(f"✅ {step}")
        else:
            display.append(f"⚪️ {step}")

    text = f"📍 <b>{order['order_number']}</b>\n━━━━━━━━━━━━━━\n\n" + "\n".join(display) + f"\n\n━━━━━━━━━━━━━━\n🗓 Yetkazish: <b>{order['estimated_delivery']}</b>"
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=tracking_kb(oid))
    await callback.answer("🔄 Yangilandi!")

@router.callback_query(F.data.startswith("cancel_"))
async def cancel_order(callback: CallbackQuery):
    oid   = int(callback.data.split("_")[1])
    order = MOCK_ORDERS.get(oid)
    if order["status"] != "pending":
        await callback.answer("❌ Bekor qilib bo'lmaydi!", show_alert=True)
        return
    MOCK_ORDERS[oid]["status"]    = "cancelled"
    MOCK_ORDERS[oid]["status_uz"] = "❌ Bekor qilindi"
    await callback.message.edit_text(f"❌ <b>{order['order_number']}</b> bekor qilindi.\n💳 Pul 3-5 kunda qaytadi.", parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "back_to_orders")
async def back_orders(callback: CallbackQuery):
    s      = get_session(callback.from_user.id)
    uid    = s.get("id", 1) if s else 1
    orders = get_user_orders(uid)
    text   = f"📦 <b>Buyurtmalaringiz ({len(orders)} ta):</b>\n\n" + "".join(f"• {o['order_number']} — {o['status_uz']}\n" for o in orders)
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=orders_kb(orders))
    await callback.answer()

@router.callback_query(F.data.startswith("review_"))
async def start_review(callback: CallbackQuery):
    oid = int(callback.data.split("_")[1])
    await callback.message.edit_text("⭐ <b>Nechta yulduz?</b>", parse_mode="HTML", reply_markup=rating_kb(oid))
    await callback.answer()

@router.callback_query(F.data.startswith("rate_"))
async def handle_rating(callback: CallbackQuery, state: FSMContext):
    parts  = callback.data.split("_")
    oid    = int(parts[1])
    rating = int(parts[2])
    await state.update_data(order_id=oid, rating=rating)
    await state.set_state(ReviewState.waiting_text)
    await callback.message.edit_text(f"Baho: {'⭐'*rating}\n\n✍️ Izoh yozing ('skip' — o'tkazib yuborish):")
    await callback.answer()

@router.message(ReviewState.waiting_text)
async def review_text(message: Message, state: FSMContext):
    data   = await state.get_data()
    rating = data.get("rating", 5)
    text   = message.text if message.text.lower() != "skip" else "Izohsiz"
    await state.clear()
    await message.answer(f"✅ <b>Rahmat!</b>\nBaho: {'⭐'*rating}\nIzoh: {text}", parse_mode="HTML", reply_markup=buyer_menu_kb())

@router.callback_query(F.data.startswith("return_") & ~F.data.startswith("return_reason_") & ~F.data.startswith("return_policy"))
async def start_return(callback: CallbackQuery):
    try:
        oid = int(callback.data.split("_")[1])
    except (ValueError, IndexError):
        await callback.answer("Xato", show_alert=True)
        return
    await callback.message.edit_text("↩️ <b>Qaytarish sababini tanlang:</b>", parse_mode="HTML", reply_markup=return_reason_kb(oid))
    await callback.answer()

@router.callback_query(F.data.startswith("return_reason_"))
async def return_reason(callback: CallbackQuery):
    parts   = callback.data.split("_")
    oid     = int(parts[2])
    reason  = parts[3]
    reasons = {"wrong_photo": "Rasm bilan mos emas", "defective": "Nuqsonli mahsulot", "wrong_size": "Noto'g'ri o'lcham", "other": "Boshqa sabab"}
    await callback.message.edit_text(
        f"✅ <b>Qaytarish so'rovi yuborildi!</b>\nSabab: {reasons.get(reason)}\n\n📞 Operator 24 soat ichida bog'lanadi.",
        parse_mode="HTML"
    )
    await callback.answer("So'rov yuborildi!")

# ─── Profil ──────────────────────────────────────────────────────────────────
@router.message(F.text == "👤 Profilim")
async def show_profile(message: Message):
    s = get_session(message.from_user.id)
    if not s:
        await message.answer("⚠️ /start orqali kiring.")
        return
    orders    = get_user_orders(s.get("id", 1))
    completed = [o for o in orders if o["status"] == "delivered"]
    text = (
        f"👤 <b>Profilim</b>\n━━━━━━━━━━━━━━\n"
        f"📛 {s.get('name')}\n📱 +{s.get('phone','—')}\n\n"
        f"📦 Buyurtmalar: {len(orders)} ta\n✅ Yakunlangan: {len(completed)} ta"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=profile_kb())

# ─── Bildirishnomalar ─────────────────────────────────────────────────────────
@router.message(F.text == "🔔 Bildirishnomalar")
async def show_notifs(message: Message):
    unread = [n for n in MOCK_NOTIFICATIONS if not n["read"]]
    text   = f"🔔 <b>Bildirishnomalar</b> ({len(unread)} o'qilmagan)\n\n"
    for n in MOCK_NOTIFICATIONS:
        dot   = "🔵" if not n["read"] else "⚪️"
        text += f"{dot} {n['text']}\n<i>🕐 {n['time']}</i>\n\n"
    await message.answer(text, parse_mode="HTML", reply_markup=buyer_menu_kb())

# ─── Aloqa va yordam ─────────────────────────────────────────────────────────
@router.message(F.text == "📞 Aloqa")
async def contact(message: Message):
    await message.answer(
        "📞 <b>Aloqa:</b>\n\nTelegram: @RahmatilloQodirov\nTelefon: +998 93 064 62 64\nEmail: qodirovcodes@gmail.com\n🕐 09:00–22:00",
        parse_mode="HTML", reply_markup=help_kb()
    )

@router.message(F.text == "❓ Yordam")
async def help_msg(message: Message):
    await message.answer(
        "❓ <b>Yordam</b>\n\n"
        "🛍 Xarid: Mahsulotlar → Kategoriya → Savatga\n"
        "📦 Kuzatish: Buyurtmalarim → Kuzatish\n"
        "↩️ Qaytarish: Buyurtma → Qaytarish (7 kun)\n"
        "💳 To'lov: Payme, Click, Naqd",
        parse_mode="HTML", reply_markup=help_kb()
    )

@router.callback_query(F.data == "contact_operator")
async def operator(callback: CallbackQuery):
    await callback.message.answer("👨‍💼 @RahmatilloQodirov | +998 93 064 62 64")
    await callback.answer()

@router.callback_query(F.data == "faq")
async def faq(callback: CallbackQuery):
    await callback.message.edit_text(
        "❓ <b>FAQ</b>\n\n"
        "▪️ Yetkazib berish: Toshkent 15,000 | Viloyat 25,000 so'm\n"
        "▪️ Muddat: Toshkent 1-2 kun | Viloyat 2-4 kun\n"
        "▪️ Qaytarish: 7 kun ichida\n"
        "▪️ To'lov: Payme, Click, Naqd",
        parse_mode="HTML", reply_markup=help_kb()
    )
    await callback.answer()

@router.callback_query(F.data == "return_policy")
async def ret_policy(callback: CallbackQuery):
    await callback.message.edit_text(
        "📋 <b>Qaytarish qoidalari</b>\n\n"
        "✅ 7 kun ichida qaytarish mumkin\n"
        "✅ Original qadoqda bo'lishi kerak\n"
        "❌ Oziq-ovqat qaytarilmaydi\n"
        "💳 Pul 3-5 ish kunida qaytadi",
        parse_mode="HTML", reply_markup=help_kb()
    )
    await callback.answer()

@router.callback_query(F.data.in_(["my_orders", "wishlist", "settings", "addresses"]))
async def profile_actions(callback: CallbackQuery):
    msgs = {
        "my_orders": "📦 Buyurtmalar tarixi — hozircha mavjud",
        "wishlist":  "❤️ Saqlanganlar — hozircha bo'sh",
        "settings":  "⚙️ Sozlamalar — tez kunda qo'shiladi",
        "addresses": "📍 Manzillar — hozircha mavjud emas",
    }
    await callback.answer(msgs.get(callback.data, ""), show_alert=True)
