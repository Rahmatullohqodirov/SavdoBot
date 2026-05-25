# 🤖 Bozor.uz — Bitta bot, 3 ta rol

## Kimlar ishlatadi?
- 🛍 **Xaridor** — mahsulot sotib oladi
- 🏪 **Sotuvchi** — mahsulot qo'shadi, buyurtma boshqaradi
- 👨‍💼 **Admin** — hamma narsani nazorat qiladi

## Ishga tushirish

### 1. .env fayl yarating
```
cp .env.example .env
```
`.env` faylni oching:
```
BOT_TOKEN=123456789:AAF_sizning_tokeningiz
```

### 2. Admin ID qo'ying
`data/mock_data.py` faylini oching, birinchi qatorni o'zgartiring:
```python
ADMINS = [SIZNING_TELEGRAM_ID_INGIZ]
```
Telegram ID ni bilish uchun @userinfobot ga /start yuboring.

### 3. O'rnating va ishga tushiring
```bash
pip install -r requirements.txt
python main.py
```

## Test ma'lumotlar
**Xaridor telefon:** 998901234567 yoki 998991234567
**Sotuvchi telefon:** 998901111111 (TechShop) yoki 998902222222 (Fashion UZ)

## Fayl strukturasi
```
marketplace_bot/
├── main.py              ← Ishga tushirish
├── .env                 ← Token (hech kimga bermang!)
├── data/mock_data.py    ← Test ma'lumotlar
├── keyboards/kb.py      ← Barcha tugmalar
└── handlers/
    ├── start.py         ← /start, login, rol tanlash
    ├── buyer.py         ← Xaridor funksiyalari
    ├── seller.py        ← Sotuvchi funksiyalari
    └── admin.py         ← Admin funksiyalari
```
