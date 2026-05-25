from datetime import datetime, timedelta

# ─── ADMINLAR ────────────────────────────────────────────────────────────────
ADMINS = [7683197299]  # Bu yerga o'z Telegram ID ingizni qo'ying

# ─── FOYDALANUVCHILAR ─────────────────────────────────────────────────────────
MOCK_USERS = {
    "998901234567": {"id": 1, "name": "Jasur Toshmatov", "phone": "998901234567", "role": "buyer", "registered_at": "2024-01-15"},
    "998991234567": {"id": 2, "name": "Malika Yusupova", "phone": "998991234567", "role": "buyer", "registered_at": "2024-02-20"},
    "998901111111": {"id": 3, "name": "Sardor Rahimov",  "phone": "998901111111", "role": "seller", "registered_at": "2024-01-10", "shop_name": "TechShop UZ", "balance": 1_250_000, "approved": True},
    "998902222222": {"id": 4, "name": "Nodira Karimova", "phone": "998902222222", "role": "seller", "registered_at": "2024-03-05", "shop_name": "Fashion UZ",  "balance": 890_000,   "approved": True},
    "998903333333": {"id": 5, "name": "Bekzod Umarov",   "phone": "998903333333", "role": "seller", "registered_at": "2024-05-20", "shop_name": "SportMax",     "balance": 0,          "approved": False},
}

# ─── KATEGORIYALAR ────────────────────────────────────────────────────────────
CATEGORIES = [
    {"id": 1, "name": "📱 Elektronika"},
    {"id": 2, "name": "👕 Kiyim-kechak"},
    {"id": 3, "name": "🏠 Uy jihozlari"},
    {"id": 4, "name": "💄 Kosmetika"},
    {"id": 5, "name": "⚽ Sport"},
    {"id": 6, "name": "📚 Kitoblar"},
    {"id": 7, "name": "🍎 Oziq-ovqat"},
    {"id": 8, "name": "🧸 Bolalar"},
]

# ─── MAHSULOTLAR ──────────────────────────────────────────────────────────────
MOCK_PRODUCTS = [
    {"id": 1, "name": "Samsung Galaxy A35",         "category_id": 1, "price": 2_890_000, "old_price": 3_200_000, "rating": 4.8, "reviews": 128, "in_stock": True,  "description": "6.6 dyuym, 128GB, 50MP kamera", "seller_id": 3, "seller": "TechShop UZ", "approved": True},
    {"id": 2, "name": "Simsiz quloqchin JBL",       "category_id": 1, "price": 320_000,   "old_price": 450_000,   "rating": 4.6, "reviews": 89,  "in_stock": True,  "description": "Bluetooth 5.3, 57 soat ishlash", "seller_id": 3, "seller": "TechShop UZ", "approved": True},
    {"id": 3, "name": "Erkaklar ko'ylagi (Premium)", "category_id": 2, "price": 189_000,   "old_price": None,      "rating": 4.4, "reviews": 64,  "in_stock": True,  "description": "100% paxta, S/M/L/XL/XXL",       "seller_id": 4, "seller": "Fashion UZ",  "approved": True},
    {"id": 4, "name": "Xiaomi Robot Vacuum",         "category_id": 3, "price": 1_850_000, "old_price": 2_100_000, "rating": 4.7, "reviews": 43,  "in_stock": False, "description": "WiFi boshqaruv, 2500Pa",          "seller_id": 3, "seller": "TechShop UZ", "approved": True},
    {"id": 5, "name": "Futbol to'pi Adidas",         "category_id": 5, "price": 250_000,   "old_price": None,      "rating": 4.5, "reviews": 21,  "in_stock": True,  "description": "Original, o'lcham 5",             "seller_id": 5, "seller": "SportMax",    "approved": False},
]

# ─── BUYURTMALAR ──────────────────────────────────────────────────────────────
MOCK_ORDERS = {
    1: {"id": 1, "order_number": "ORD-2024-001", "user_id": 1, "seller_id": 3, "status": "shipped",   "status_uz": "🚚 Yo'lda",           "total": 2_890_000, "created_at": (datetime.now()-timedelta(days=2)).strftime("%d.%m.%Y %H:%M"), "estimated_delivery": (datetime.now()+timedelta(days=1)).strftime("%d.%m.%Y"), "items": [{"name": "Samsung Galaxy A35", "qty": 1, "price": 2_890_000}], "address": "Toshkent, Chilonzor, 7-mavze, 15-uy", "courier": "Abdullayev Sherzod", "courier_phone": "998901112233"},
    2: {"id": 2, "order_number": "ORD-2024-002", "user_id": 1, "seller_id": 4, "status": "delivered", "status_uz": "✅ Yetkazildi",        "total": 189_000,   "created_at": (datetime.now()-timedelta(days=7)).strftime("%d.%m.%Y %H:%M"), "estimated_delivery": (datetime.now()-timedelta(days=5)).strftime("%d.%m.%Y"), "items": [{"name": "Erkaklar ko'ylagi", "qty": 2, "price": 94_500}],        "address": "Toshkent, Chilonzor, 7-mavze, 15-uy", "courier": "Karimov Bobur",     "courier_phone": "998902223344"},
    3: {"id": 3, "order_number": "ORD-2024-003", "user_id": 1, "seller_id": 3, "status": "pending",   "status_uz": "⏳ Tasdiqlanmoqda",   "total": 320_000,   "created_at": datetime.now().strftime("%d.%m.%Y %H:%M"),                       "estimated_delivery": (datetime.now()+timedelta(days=3)).strftime("%d.%m.%Y"), "items": [{"name": "Simsiz quloqchin JBL", "qty": 1, "price": 320_000}],   "address": "Toshkent, Chilonzor, 7-mavze, 15-uy", "courier": None,               "courier_phone": None},
    4: {"id": 4, "order_number": "ORD-2024-004", "user_id": 2, "seller_id": 4, "status": "confirmed", "status_uz": "✅ Tasdiqlandi",       "total": 378_000,   "created_at": (datetime.now()-timedelta(days=1)).strftime("%d.%m.%Y %H:%M"), "estimated_delivery": (datetime.now()+timedelta(days=2)).strftime("%d.%m.%Y"), "items": [{"name": "Erkaklar ko'ylagi", "qty": 2, "price": 189_000}],       "address": "Toshkent, Yunusobod, 10-mavze, 5-uy",  "courier": None,               "courier_phone": None},
}

# ─── BILDIRISHNOMALAR ─────────────────────────────────────────────────────────
MOCK_NOTIFICATIONS = [
    {"id": 1, "text": "🚚 ORD-2024-001 buyurtmangiz yo'lga chiqdi!", "time": "Bugun, 10:30", "read": False},
    {"id": 2, "text": "✅ ORD-2024-002 muvaffaqiyatli yetkazildi!", "time": "5 kun oldin",   "read": True},
    {"id": 3, "text": "🎉 SAVE20 promo-kodi bilan 20% chegirma!",    "time": "1 hafta oldin", "read": True},
]

# ─── YANGI SOTUVCHI SO'ROVLARI ────────────────────────────────────────────────
SELLER_REQUESTS = [
    {"id": 5, "name": "Bekzod Umarov", "phone": "998903333333", "shop_name": "SportMax", "registered_at": "2024-05-20"},
]

# ─── STATISTIKA ───────────────────────────────────────────────────────────────
STATS = {
    "total_orders":    156,
    "today_orders":    12,
    "total_revenue":   45_600_000,
    "today_revenue":   3_200_000,
    "total_users":     1_240,
    "total_sellers":   48,
    "pending_sellers": 3,
    "platform_fee":    10,
}

STATUS_STEPS = {
    "pending":   ["⏳ Tasdiqlanmoqda", "✅ Tasdiqlandi", "📦 Omborga keldi", "🚚 Yo'lda", "🎉 Yetkazildi"],
    "confirmed": ["✅ Tasdiqlandi",     "📦 Omborga keldi", "🚚 Yo'lda", "🎉 Yetkazildi"],
    "warehouse": ["📦 Omborga keldi",   "🚚 Yo'lda", "🎉 Yetkazildi"],
    "shipped":   ["🚚 Yo'lda",          "🎉 Yetkazildi"],
    "delivered": ["🎉 Yetkazildi"],
}

def format_price(amount: int) -> str:
    return f"{amount:,}".replace(",", " ") + " so'm"

def get_user_orders(user_id: int):
    return [o for o in MOCK_ORDERS.values() if o["user_id"] == user_id]

def get_seller_orders(seller_id: int):
    return [o for o in MOCK_ORDERS.values() if o["seller_id"] == seller_id]

def get_seller_products(seller_id: int):
    return [p for p in MOCK_PRODUCTS if p["seller_id"] == seller_id]
