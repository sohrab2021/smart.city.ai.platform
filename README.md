# Smart City AI Platform

**پلتفرم ماژولار هوش مصنوعی برای زیرساخت شهری؛ شروع با آب و سدها (Smart Water & Dams).**

[English](README.en.md) · [Architecture](docs/ARCHITECTURE.md) · [API](docs/API.md) · [Roadmap](docs/ROADMAP.md) · [Security](docs/SECURITY.md) · [Dataset governance](docs/DATASET_REPOSITORY.md)

## نسخه 0.2 — MVP داده‌های آب
- API واقعی FastAPI برای ثبت دارایی، سد، مخزن، ایستگاه و حسگر
- دریافت تله‌متری، کنترل واحد اندازه‌گیری، کیفیت و منشأ داده و جلوگیری از ثبت تکراری
- ذخیره مشاهدات در PostgreSQL و تولید هشدار هنگام خروج از آستانه تعریف‌شده
- چرخه وضعیت هشدار: باز، بررسی‌شده و رفع‌شده با اقدام از داشبورد
- داشبورد متصل به API با ثبت دارایی، حسگر و ورود دستی مشاهده توسط اپراتور؛ نام ثبت‌کننده و منشأ داده ذخیره می‌شود
- خروجی GeoJSON برای دارایی‌های دارای مختصات
- نمایش داده هواشناسی عملیاتی فقط پس از ثبت توسط اپراتور؛ endpointهای مدل هواشناسی بیرونی اختیاری‌اند و در داشبورد به‌صورت خودکار فراخوانی نمی‌شوند
- ورود گروهی داده‌های تاریخی ایستگاه‌های هیدرومتری با کنترل واحد، منشأ، کیفیت و شناسه یکتا
- پیش‌بینی روند آماری با بازه عدم‌قطعیت و تشخیص ناهنجاری با روش مقاوم؛ خروجی‌ها صرفاً تصمیم‌یار و نیازمند بررسی انسان هستند
- اتصال اختیاری MQTT از طریق worker مجزا
- مهاجرت نسخه‌بندی‌شده دیتابیس با Alembic؛ در Compose پیش از اجرای API اعمال می‌شود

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

در `.env` رمز تصادفی طولانی PostgreSQL را تعیین کنید و همان مقدار را در `DATABASE_URL` قرار دهید. برای فعال‌شدن فرم ثبت اپراتور، `ADMIN_API_TOKEN` را با یک مقدار تصادفی قوی جایگزین کنید. `INGEST_API_TOKEN` فقط در صورت فعال‌سازی اتصال دستگاه/MQTT لازم است. این کلیدها را مستقل از رمز دیتابیس بسازید. کلید مدیریت در فیلد رمز داشبورد وارد می‌شود و فقط تا زمان بازبودن صفحه در حافظه می‌ماند. فایل `.env` را commit نکنید.

```bash
docker compose up --build -d
```

- داشبورد: http://localhost:3000
- API: http://localhost:8000
- مستندات تعاملی API: http://localhost:8000/docs

## ورود داده توسط اپراتور (مسیر اصلی)
ابتدا دارایی و حسگر را در داشبورد تعریف کنید. سپس اپراتور با کلید مدیریت، مقدار اندازه‌گیری‌شده، زمان مشاهده، نام خود و منبع ثبت را وارد می‌کند. کیفیت به‌صورت پیش‌فرض `unverified` است و تا زمان تأیید صریح وارد تحلیل هوش مصنوعی نمی‌شود:

```bash
curl -X POST http://localhost:8000/api/v1/observations/manual \
  -H 'Content-Type: application/json' \
  -H 'X-Admin-Token: YOUR_ADMIN_TOKEN' \
  -d '{"sensor_code":"LEVEL-001","operator_name":"نام اپراتور","observed_at":"2026-12-22T10:00:00Z","value":12.4,"unit":"m","quality":"unverified","source_label":"manual_form","event_id":"operator-000001"}'
```

`operator_name` و `X-Admin-Token` الزامی‌اند. داده‌ها بدون تأیید اپراتور معتبر تلقی نمی‌شوند. endpoint تله‌متری دستگاه و MQTT صرفاً یکپارچه‌سازی اختیاری‌اند و به‌صورت پیش‌فرض فعال نیستند. داده‌های Demo ساختگی‌اند و به دیتابیس وارد نمی‌شوند.

## فعال‌سازی MQTT
ابتدا در `.env` مقدارهای `MQTT_USERNAME`، `MQTT_PASSWORD` و `INGEST_API_TOKEN` را تنظیم کنید. سپس فایل رمز Mosquitto را بسازید:

```bash
mkdir -p infra/mosquitto
docker run --rm -it --user root -v "$PWD/infra/mosquitto:/mosquitto/config" eclipse-mosquitto:2 mosquitto_passwd -c /mosquitto/config/passwordfile sensor_ingest
docker run --rm --user root -v "$PWD/infra/mosquitto:/mosquitto/config" alpine chown 1883:1883 /mosquitto/config/passwordfile
docker run --rm --user root -v "$PWD/infra/mosquitto:/mosquitto/config" alpine chmod 600 /mosquitto/config/passwordfile
```

رمزی که اینجا وارد می‌کنید باید با `MQTT_PASSWORD` در `.env` یکسان باشد و نام کاربری باید با `MQTT_USERNAME` یکسان باشد. فایل رمز را به Git اضافه نکنید. سپس:

```bash
docker compose --profile iot up --build -d
```

Worker به موضوع `smartcity/telemetry/SENSOR_CODE` گوش می‌دهد و payload JSON را به API می‌فرستد. قالب کامل پیام در [راهنمای یکپارچه‌سازی](docs/INTEGRATIONS.md) آمده است. پروفایل پایه MQTT برای آزمایش شبکه محلی است؛ برای محیط واقعی TLS، هویت مستقل هر دستگاه و ACL موضوعی ضروری است.

## توسعه محلی
Backend: Python 3.12، نصب `backend/requirements.txt` و اجرای `pytest -q` از مسیر backend.
Frontend: Node.js 22، اجرای `npm install` و `npm run typecheck` و `npm run build` از مسیر frontend.

## محدودیت‌های نسخه
احراز هویت فردی و RBAC، مدل هیدرولوژیک کالیبره‌شده، ارزیابی خارج از نمونه، مدیریت هویت کاربران و پایش تولیدی هنوز تکمیل نشده‌اند. کلید مشترک مدیریت فقط یک لایه حفاظتی پایه است و جایگزین ورود کاربران نیست. نصب تازه هیچ داده میدانی ندارد؛ داده عملیاتی باید توسط اپراتور ثبت شود یا از یک اتصال مشخص و مجاز وارد شود. داده‌های نمایشی ثابت‌اند و به دیتابیس تزریق نمی‌شوند. این پروژه جایگزین ICS/SCADA یا سامانه‌های ایمنی نیست.

مجوز: [MIT](LICENSE)
