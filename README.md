# Smart City AI Platform

**پلتفرم ماژولار هوش مصنوعی برای زیرساخت شهری؛ شروع با آب و سدها (Smart Water & Dams).**

[English](README.en.md) · [Architecture](docs/ARCHITECTURE.md) · [API](docs/API.md) · [Roadmap](docs/ROADMAP.md) · [Security](docs/SECURITY.md)

## وضعیت نسخه 0.2 — Water Data MVP
- API واقعی FastAPI برای ثبت دارایی، سد، مخزن، ایستگاه و حسگر
- دریافت تله‌متری، کنترل واحد اندازه‌گیری، کیفیت و منشأ داده و جلوگیری از ثبت تکراری
- ذخیره مشاهدات در PostgreSQL و تولید هشدار هنگام خروج از آستانه تعریف‌شده
- چرخه وضعیت هشدار: باز، بررسی‌شده و رفع‌شده
- داشبورد متصل به API با ثبت دارایی و حسگر و نمایش آخرین داده‌ها
- تست خودکار Backend و ساخت داشبورد در CI

این نسخه هنوز اتصال مستقیم MQTT، GIS عملیاتی، ورود کاربران و مدل‌های AI را پیاده‌سازی نکرده است. تا زمانی که منبع واقعی متصل نشده، هیچ داده زنده‌ای تولید نمی‌شود.

## اصول ایمنی و داده
- سامانه تصمیم‌یار انسانی است؛ هیچ فرمانی به دریچه، پمپ، شیر یا تجهیزات حیاتی صادر نمی‌کند.
- داده آزمایشی با برچسب مشخص ذخیره و نمایش داده می‌شود.
- برای هر مشاهده، زمان، واحد، کیفیت و منبع داده نگهداری می‌شود.
- در محیط production، دریافت تله‌متری بدون `INGEST_API_TOKEN` فعال نمی‌شود.

## شروع سریع
نیازمند Git، Docker Engine و Docker Compose است.

```bash
git clone https://github.com/sohrab2021/smart.city.ai.platform.git
cd smart.city.ai.platform
cp .env.example .env
```

در `.env` یک رمز تصادفی طولانی برای PostgreSQL تعیین کنید و همان مقدار را در `DATABASE_URL` قرار دهید. فایل `.env` را commit نکنید.

```bash
docker compose up --build -d
```

- داشبورد: http://localhost:3000
- API: http://localhost:8000
- مستندات تعاملی API: http://localhost:8000/docs

## نمونه استفاده از API
ابتدا یک دارایی و حسگر از طریق `/docs` یا درخواست HTTP بسازید. سپس نمونه زیر را با کد حسگر خود ارسال کنید:

```bash
curl -X POST http://localhost:8000/api/v1/telemetry \\
  -H 'Content-Type: application/json' \\
  -d '{"sensor_code":"LEVEL-001","observed_at":"2026-12-22T10:00:00Z","value":12.4,"unit":"m","quality":"good","source":"field-device-01","is_simulated":false,"event_id":"device-01-000001"}'
```

برای محیط واقعی، `INGEST_API_TOKEN` را در `.env` تنظیم و هدر `X-Ingest-Token` را ارسال کنید. مقادیر آزمایشی را با `is_simulated: true` بفرستید.

## MQTT
Broker اختیاری و فقط با profile `iot` فعال می‌شود. برای ایجاد فایل رمز محلی از `mosquitto_passwd` استفاده کنید؛ این فایل در Git نادیده گرفته می‌شود. نسخه فعلی API هنوز subscriber متصل به MQTT ندارد؛ اتصال MQTT در نقشه راه است.

## توسعه محلی
Backend: Python 3.12، نصب `backend/requirements.txt` و اجرای `pytest -q` از مسیر backend.
Frontend: Node.js 22، اجرای `npm install` و `npm run typecheck` و `npm run build` از مسیر frontend.

## امنیت
این پروژه جایگزین ICS/SCADA یا سامانه‌های ایمنی نیست. قبل از استفاده عملیاتی، احراز هویت کاربران، TLS، مهاجرت دیتابیس، پشتیبان‌گیری، پایش و بررسی امنیتی باید تکمیل شود.

مجوز: [MIT](LICENSE)
