# Configora

**Modern Multi-Panel VPN Config Sales Platform**  
پلتفرم مدرن و ماژولار فروش کانفیگ VPN

---

### English

**Configora** is a powerful, modular, and production-ready system for selling VPN configurations.

It features a fully modular design that supports multiple panels (Pasargad, Marzban, and more), a dual admin interface (Telegram + Web Dashboard), bilingual support (Persian & English), and flexible payment methods (Card-to-Card + Online Gateways).

#### Key Features

- **Modular Panel System** — Easily add and manage multiple panels (Pasargad, Marzban, and more)
- **Dual Admin Panel**
  - Full-featured Telegram Admin
  - Modern Web Dashboard
- **Bilingual** — Persian (فارسی) + English
- **Flexible Payments**
  - Card-to-Card
  - Online Payment Gateways
  - User chooses the payment method
- Automatic Config Delivery
- Referral System
- Support Ticket System
- Advanced User & Service Management
- Clean and scalable architecture

#### Tech Stack

- **Bot**: Python + aiogram 3
- **Web Admin**: FastAPI
- **Database**: SQLAlchemy + SQLite / PostgreSQL
- **Architecture**: Modular & Extensible

#### Project Structure

```text
Configora/
├── bot/                  # Telegram Bot
├── web/                  # Web Admin Panel
├── core/
│   ├── panels/           # Modular Panel System
│   ├── payments/         # Payment Modules
│   └── database/
├── main.py
└── requirements.txt
```

#### Roadmap

- [x] Project structure
- [ ] Core system & database
- [ ] Modular panel system (Pasargad + Marzban)
- [ ] Telegram Bot (User + Admin)
- [ ] Web Admin Dashboard
- [ ] Payment system (Card-to-Card + Online)
- [ ] Multi-language support
- [ ] Referral & Ticket system
- [ ] Full Documentation

#### License

This project is licensed under the **MIT License**.

---

### فارسی

**Configora** یک پلتفرم قدرتمند، ماژولار و آماده تولید برای فروش کانفیگ‌های VPN است.

این پروژه با طراحی کاملاً ماژولار ساخته شده و از چندین پنل مختلف (پاسارگاد، مارزبون و بیشتر) پشتیبانی می‌کند. دارای پنل مدیریت دوگانه (تلگرام + داشبورد وب)، پشتیبانی دو زبانه (فارسی و انگلیسی) و سیستم پرداخت انعطاف‌پذیر (کارت به کارت + درگاه آنلاین) می‌باشد.

#### امکانات اصلی

- **سیستم پنل ماژولار** — امکان اضافه کردن راحت پنل‌های مختلف (پاسارگاد، مارزبون و ...)
- **پنل مدیریت دوگانه**
  - پنل ادمین کامل داخل تلگرام
  - داشبورد وب مدرن
- **دو زبانه** — فارسی + English
- **سیستم پرداخت انعطاف‌پذیر**
  - کارت به کارت
  - درگاه‌های پرداخت آنلاین
  - انتخاب روش پرداخت توسط کاربر
- تحویل خودکار کانفیگ
- سیستم معرفی دوستان (ریفرال)
- سیستم تیکت پشتیبانی
- مدیریت پیشرفته کاربران و سرویس‌ها
- معماری تمیز و مقیاس‌پذیر

#### تکنولوژی‌ها

- **ربات**: Python + aiogram 3
- **پنل وب**: FastAPI
- **دیتابیس**: SQLAlchemy + SQLite / PostgreSQL
- **معماری**: ماژولار و قابل توسعه

#### لایسنس

این پروژه تحت لایسنس **MIT** منتشر شده است.

---

> Built with focus on cleanliness, scalability, and real-world usage.  
> ساخته شده با تمرکز روی تمیزی کد، مقیاس‌پذیری و استفاده واقعی.
