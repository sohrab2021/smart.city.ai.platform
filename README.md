# Smart City AI Platform

**پلتفرم ماژولار هوش مصنوعی برای زیرساخت شهری؛ شروع با آب و سدها (Smart Water & Dams).**

[English](README.en.md) · [Architecture](docs/ARCHITECTURE.md) · [Roadmap](docs/ROADMAP.md) · [Security](docs/SECURITY.md)

## چشم‌انداز
محیط تصمیم‌یار برای پایش و تحلیل منابع آب، سدها، ایستگاه‌های سنجش، بارندگی، ورودی/خروجی مخازن و سپس سایر زیرساخت‌های شهری.

### اصول
- آب و سدها اولویت نخست هستند.
- سامانه تصمیم‌یار است؛ هیچ فرمان خودکاری برای دریچه، پمپ، شیر یا تجهیزات حیاتی صادر نمی‌کند.
- داده نمایشی یا شبیه‌سازی‌شده هرگز داده زنده معرفی نمی‌شود.
- کلیدها و رمزها در Git قرار نمی‌گیرند؛ MQTT با احراز هویت فعال می‌شود.
- معماری مرحله‌ای و سبک برای سرورهای محدود در نظر گرفته می‌شود.

## وضعیت نسخه 0.1
این نسخه پایه اجرایی شامل API سلامت FastAPI، داشبورد اولیه Next.js، PostgreSQL/PostGIS، پیکربندی اختیاری MQTT و CI است. ذخیره‌سازی تله‌متری، احراز هویت کاربران، GIS عملیاتی و مدل‌های AI هنوز پیاده‌سازی نشده‌اند؛ این نسخه سامانه عملیاتی سد یا منبع داده زنده نیست.

## فناوری‌ها
| لایه | فناوری | وضعیت |
|---|---|---|
| API | Python, FastAPI | پایه سلامت |
| Dashboard | Next.js, TypeScript | پوسته اولیه |
| Data | PostgreSQL, PostGIS | سرویس دیتابیس |
| IoT | Mosquitto, MQTT | اختیاری و احراز هویت‌شده |
| AI | RAG، بینایی ماشین، مدل‌های ابری/محلی | نقشه راه |
| Delivery | Docker Compose, GitHub Actions | پیکربندی پایه |

## شروع سریع
نیازمند Git، Docker Engine و Docker Compose است.

```bash
git clone https://github.com/sohrab2021/smart.city.ai.platform.git
cd smart.city.ai.platform
cp .env.example .env
```

در .env یک رمز تصادفی و طولانی برای PostgreSQL تعیین کنید و همان مقدار را در DATABASE_URL نیز قرار دهید. فایل .env را commit نکنید.

```bash
docker compose up --build -d
docker compose ps
```

- داشبورد: http://localhost:3000
- API: http://localhost:8000
- مستندات API: http://localhost:8000/docs

### فعال‌سازی MQTT
ابتدا فایل رمز محلی بسازید؛ این فایل در Git نادیده گرفته می‌شود:

```bash
docker run --rm -it -v "$PWD/infra/mosquitto:/mosquitto/config" eclipse-mosquitto:2 mosquitto_passwd -c /mosquitto/config/passwordfile sensor_ingest
docker compose --profile iot up -d mqtt
```

برای production، TLS، محدودیت شبکه و چرخش رمز ضروری است.

## توسعه
Backend: از backend، محیط مجازی Python بسازید، requirements.txt را نصب و pytest -q را اجرا کنید.
Frontend: از frontend، npm install و npm run typecheck و npm run dev را اجرا کنید.

## ایمنی
این پروژه جایگزین ICS/SCADA یا سامانه‌های ایمنی نیست. هیچ کنترل خودکاری بر زیرساخت حیاتی مجاز نیست. هر داده باید منشأ، زمان، کیفیت و وضعیت زنده/شبیه‌سازی را مشخص کند.

راهنمای مشارکت: [CONTRIBUTING](docs/CONTRIBUTING.md) · مجوز: [MIT](LICENSE)
