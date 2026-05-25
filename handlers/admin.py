from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton

from keyboards.kb import admin_menu_kb, admin_seller_requests_kb, admin_seller_action_kb, admin_orders_kb, admin_order_action_kb
from data.mock_data import MOCK_ORDERS, MOCK_PRODUCTS, MOCK_USERS, SELLER_REQUESTS, STATS, format_price
from handlers.start import get_session

router = Router()

class BroadcastState(StatesGroup):
    waiting_text = State()

# ─── Statistika ──────────────────────────────────────────────────────────────
@router.message(F.text == "📊 Statistika")
async def admin_stats(message: Message):
    s = get_session(message.from_user.id)
    if not s or s.get("role") != "admin":
        return
    text = (
        f"📊 <b>Platforma statistikasi</b>\n━━━━━━━━━━━━━━\n\n"
        f"📅 <b>Bugun:</b>\n"
        f"   📦 Buyurtmalar: {STATS['today_orders']} ta\n"
        f"   💰 Daromad: {format_price(STATS['today_revenue'])}\n\n"
        f"📈 <b>Jami:</b>\n"
        f"   📦 Buyurtmalar: {STATS['total_orders']} ta\n"
        f"   💰 Daromad: {format_price(STATS['total_revenue'])}\n"
        f"   👥 Foydalanuvchilar: {STATS['total_users']} ta\n"
        f"   🏪 Sotuvchilar: {STATS['total_sellers']} ta\n"
        f"   ⏳ Kutayotgan: {STATS['pending_sellers']} ta\n\n"
        f"💵 Platforma foizi: {STATS['platform_fee']}%"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=admin_menu_kb())

# ─── Buyurtmalar ─────────────────────────────────────────────────────────────
@router.message(F.text == "📦 Buyurtmalar")
async def admin_orders(message: Message):
    s = get_session(message.from_user.id)
    if not s or s.get("role") != "admin":
        return
    orders = list(MOCK_ORDERS.values())
    text   = f"📦 <b>Barcha buyurtmalar ({len(orders)} ta):</b>\n\n"
    for o in orders:
        text += f"• {o['order_number']} — {o['status_uz']} — {format_price(o['total'])}\n"
    await message.answer(text, parse_mode="HTML", reply_markup=admin_orders_kb(orders))

@router.callback_query(F.data.startswith("aorder_") & ~F.data.startswith("aorder_confirm_") & ~F.data.startswith("aorder_warehouse_") & ~F.data.startswith("aorder_ship_") & ~F.data.startswith("aorder_deliver_"))
async def admin_order_detail(callback: CallbackQuery):
    try:
        oid = int(callback.data.split("_")[1])
    except (ValueError, IndexError):
        await callback.answer("Xato", show_alert=True)
        return
    order = MOCK_ORDERS.get(oid)
    if not order:
        await callback.answer("Topilmadi", show_alert=True)
        return
    items  = "\n".join(f"  • {i['name']} ×{i['qty']} — {format_price(i['price']*i['qty'])}" for i in order["items"])
    fee    = int(order["total"] * 0.1)
    seller = int(order["total"] * 0.9)
    text   = (
        f"📦 <b>{order['order_number']}</b>\n━━━━━━━━━━━━━━\n"
        f"📊 {order['status_uz']}\n📅 {order['created_at']}\n"
        f"📍 {order['address']}\n\n"
        f"🛍 <b>Mahsulotlar:</b>\n{items}\n━━━━━━━━━━━━━━\n"
        f"💰 Jami: {format_price(order['total'])}\n"
        f"💵 Platforma (10%): {format_price(fee)}\n"
        f"🏪 Sotuvchiga: {format_price(seller)}"
    )
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=admin_order_action_kb(order))
    await callback.answer()

@router.callback_query(F.data == "admin_orders")
async def back_admin_orders(callback: CallbackQuery):
    orders = list(MOCK_ORDERS.values())
    text   = f"📦 <b>Barcha buyurtmalar ({len(orders)} ta)</b>\n\n" + "".join(f"• {o['order_number']} — {o['status_uz']}\n" for o in orders)
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=admin_orders_kb(orders))
    await callback.answer()

# Buyurtma holatini o'zgartirish
STATUS_TRANSITIONS = {
    "aorder_confirm_":   ("confirmed", "✅ Tasdiqlandi",    "✅ Tasdiqlandi!"),
    "aorder_warehouse_": ("warehouse", "📦 Omborga keldi",  "📦 Omborga olindi!"),
    "aorder_ship_":      ("shipped",   "🚚 Yo'lda",         "🚚 Yo'lga chiqdi!"),
    "aorder_deliver_":   ("delivered", "🎉 Yetkazildi",     "🎉 Yetkazildi!"),
}

@router.callback_query(F.data.startswith(tuple(STATUS_TRANSITIONS.keys())))
async def admin_change_status(callback: CallbackQuery):
    for prefix, (status, status_uz, answer_text) in STATUS_TRANSITIONS.items():
        if callback.data.startswith(prefix):
            oid = int(callback.data[len(prefix):])
            MOCK_ORDERS[oid]["status"]    = status
            MOCK_ORDERS[oid]["status_uz"] = status_uz
            await callback.message.edit_text(
                f"{answer_text}\n\n📦 {MOCK_ORDERS[oid]['order_number']}",
                reply_markup=admin_order_action_kb(MOCK_ORDERS[oid])
            )
            await callback.answer(answer_text)
            return

# ─── Sotuvchilar ─────────────────────────────────────────────────────────────
@router.message(F.text == "👥 Sotuvchilar")
async def admin_sellers(message: Message):
    s = get_session(message.from_user.id)
    if not s or s.get("role") != "admin":
        return
    sellers = [u for u in MOCK_USERS.values() if u.get("role") == "seller"]
    text    = f"👥 <b>Sotuvchilar ({len(sellers)} ta):</b>\n\n"
    for sel in sellers:
        status = "✅" if sel.get("approved") else "⏳"
        text  += f"{status} {sel['name']} — {sel.get('shop_name','—')} | Balans: {format_price(sel.get('balance',0))}\n"
    await message.answer(text, parse_mode="HTML", reply_markup=admin_menu_kb())

# ─── Kutayotgan so'rovlar ─────────────────────────────────────────────────────
@router.message(F.text == "⏳ Kutayotgan so'rovlar")
async def admin_requests(message: Message):
    s = get_session(message.from_user.id)
    if not s or s.get("role") != "admin":
        return
    pending = [u for u in MOCK_USERS.values() if u.get("role") == "seller" and not u.get("approved")]
    if not pending:
        await message.answer("✅ Barcha so'rovlar ko'rib chiqilgan!", reply_markup=admin_menu_kb())
        return
    text = f"⏳ <b>Kutayotgan sotuvchi so'rovlari ({len(pending)} ta):</b>\n\n"
    for u in pending:
        text += f"• {u['name']} — {u.get('shop_name','—')} — +{u['phone']}\n"
    reqs = [{"id": list(MOCK_USERS.keys()).index(u["phone"]), "name": u["name"], "phone": u["phone"], "shop_name": u.get("shop_name","—")} for u in pending]
    await message.answer(text, parse_mode="HTML", reply_markup=admin_seller_requests_kb(reqs))

@router.callback_query(F.data == "admin_requests")
async def back_admin_requests(callback: CallbackQuery):
    pending = [u for u in MOCK_USERS.values() if u.get("role") == "seller" and not u.get("approved")]
    reqs    = [{"id": i, "name": u["name"], "phone": u["phone"], "shop_name": u.get("shop_name","—")} for i, u in enumerate(pending)]
    text    = f"⏳ <b>Kutayotgan so'rovlar ({len(reqs)} ta)</b>"
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=admin_seller_requests_kb(reqs))
    await callback.answer()

@router.callback_query(F.data.startswith("areq_"))
async def seller_request_detail(callback: CallbackQuery):
    idx     = int(callback.data.split("_")[1])
    pending = [u for u in MOCK_USERS.values() if u.get("role") == "seller" and not u.get("approved")]
    if idx >= len(pending):
        await callback.answer("Topilmadi", show_alert=True)
        return
    u    = pending[idx]
    text = (
        f"👤 <b>Sotuvchi so'rovi</b>\n━━━━━━━━━━━━━━\n"
        f"📛 {u['name']}\n"
        f"🏪 Do'kon: {u.get('shop_name','—')}\n"
        f"📱 +{u['phone']}\n"
        f"📅 {u.get('registered_at','—')}"
    )
    phone_key = u["phone"]
    seller_id = list(MOCK_USERS.keys()).index(phone_key)
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=admin_seller_action_kb(seller_id))
    await callback.answer()

@router.callback_query(F.data.startswith("approve_seller_"))
async def approve_seller(callback: CallbackQuery):
    idx     = int(callback.data.split("_")[2])
    pending = [u for u in MOCK_USERS.values() if u.get("role") == "seller" and not u.get("approved")]
    if idx < len(pending):
        u        = pending[idx]
        phone    = u["phone"]
        MOCK_USERS[phone]["approved"] = True
        await callback.message.edit_text(
            f"✅ <b>{u['name']}</b> ({u.get('shop_name','—')}) tasdiqlandi!\n\nSotuvchi endi mahsulot qo'sha oladi.",
            parse_mode="HTML"
        )
        await callback.answer("✅ Tasdiqlandi!")
    else:
        await callback.answer("Topilmadi", show_alert=True)

@router.callback_query(F.data.startswith("reject_seller_"))
async def reject_seller(callback: CallbackQuery):
    idx     = int(callback.data.split("_")[2])
    pending = [u for u in MOCK_USERS.values() if u.get("role") == "seller" and not u.get("approved")]
    if idx < len(pending):
        u = pending[idx]
        await callback.message.edit_text(f"❌ <b>{u['name']}</b> rad etildi.", parse_mode="HTML")
        await callback.answer("❌ Rad etildi!")

# ─── Mahsulot moderatsiya ─────────────────────────────────────────────────────
@router.message(F.text == "🛍 Mahsulotlar")
async def admin_products(message: Message):
    s = get_session(message.from_user.id)
    if not s or s.get("role") != "admin":
        return
    pending = [p for p in MOCK_PRODUCTS if not p["approved"]]
    all_p   = MOCK_PRODUCTS
    text    = (
        f"🛍 <b>Mahsulotlar</b>\n━━━━━━━━━━━━━━\n"
        f"Jami: {len(all_p)} ta\n"
        f"✅ Tasdiqlangan: {len([p for p in all_p if p['approved']])} ta\n"
        f"⏳ Kutmoqda: {len(pending)} ta\n\n"
    )
    if pending:
        text += "<b>Kutayotganlar:</b>\n"
        b = InlineKeyboardBuilder()
        for p in pending:
            text += f"• {p['name']} — {format_price(p['price'])}\n"
            b.row(InlineKeyboardButton(text=f"👁 {p['name'][:35]}", callback_data=f"aprod_{p['id']}"))
        await message.answer(text, parse_mode="HTML", reply_markup=b.as_markup())
    else:
        await message.answer(text + "✅ Kutayotgan mahsulot yo'q!", parse_mode="HTML", reply_markup=admin_menu_kb())

@router.callback_query(F.data.startswith("aprod_"))
async def admin_product_detail(callback: CallbackQuery):
    pid = int(callback.data.split("_")[1])
    p   = next((p for p in MOCK_PRODUCTS if p["id"] == pid), None)
    if not p:
        await callback.answer("Topilmadi", show_alert=True)
        return
    text = (
        f"📦 <b>{p['name']}</b>\n━━━━━━━━━━━━━━\n"
        f"💰 {format_price(p['price'])}\n"
        f"🏪 Sotuvchi: {p['seller']}\n"
        f"📝 {p['description']}"
    )
    b = InlineKeyboardBuilder()
    b.row(
        InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"aprod_approve_{pid}"),
        InlineKeyboardButton(text="❌ Rad etish",  callback_data=f"aprod_reject_{pid}"),
    )
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=b.as_markup())
    await callback.answer()

@router.callback_query(F.data.startswith("aprod_approve_"))
async def approve_product(callback: CallbackQuery):
    pid = int(callback.data.split("_")[2])
    for p in MOCK_PRODUCTS:
        if p["id"] == pid:
            p["approved"]  = True
            p["in_stock"]  = True
            await callback.message.edit_text(f"✅ <b>{p['name']}</b> tasdiqlandi!", parse_mode="HTML")
            await callback.answer("✅ Tasdiqlandi!")
            return

@router.callback_query(F.data.startswith("aprod_reject_"))
async def reject_product(callback: CallbackQuery):
    pid = int(callback.data.split("_")[2])
    p   = next((p for p in MOCK_PRODUCTS if p["id"] == pid), None)
    if p:
        await callback.message.edit_text(f"❌ <b>{p['name']}</b> rad etildi.", parse_mode="HTML")
        await callback.answer("❌ Rad etildi!")

# ─── Xabar yuborish (broadcast) ──────────────────────────────────────────────
@router.message(F.text == "📢 Xabar yuborish")
async def broadcast_start(message: Message, state: FSMContext):
    s = get_session(message.from_user.id)
    if not s or s.get("role") != "admin":
        return
    await message.answer("📢 Barcha foydalanuvchilarga yuboriladigan xabarni yozing:")
    await state.set_state(BroadcastState.waiting_text)

@router.message(BroadcastState.waiting_text)
async def broadcast_send(message: Message, state: FSMContext):
    await state.clear()
    count = len(MOCK_USERS)
    await message.answer(
        f"✅ <b>Xabar {count} ta foydalanuvchiga yuborildi!</b>\n\n"
        f"📝 Xabar: {message.text[:100]}...\n\n"
        f"(Real loyihada Celery orqali asinxron yuboriladi)",
        parse_mode="HTML", reply_markup=admin_menu_kb()
    )

# ─── To'lovlar ───────────────────────────────────────────────────────────────
@router.message(F.text == "💰 To'lovlar")
async def admin_payments(message: Message):
    s = get_session(message.from_user.id)
    if not s or s.get("role") != "admin":
        return
    sellers = [u for u in MOCK_USERS.values() if u.get("role") == "seller" and u.get("balance", 0) > 0]
    text    = f"💰 <b>To'lov so'rovlari</b>\n━━━━━━━━━━━━━━\n\n"
    if sellers:
        for sel in sellers:
            text += f"• {sel['name']} — {format_price(sel.get('balance',0))}\n"
    else:
        text += "Hozircha to'lov so'rovi yo'q."
    await message.answer(text, parse_mode="HTML", reply_markup=admin_menu_kb())
