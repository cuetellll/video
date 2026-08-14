# Telegram Video → Direct Link Bot

یه ربات تلگرام که ویدیو/فایل رو از کاربر می‌گیره، ذخیره‌ش می‌کنه و یه لینک دانلود مستقیم بهش می‌ده. آماده برای دیپلوی روی [Railway](https://railway.com/).

## محدودیت مهم
Telegram Bot API فقط اجازه می‌ده فایل‌های تا **20 مگابایت** رو با `getFile` دانلود کنید — این محدودیت خود تلگرامه و ربطی به سرور شما نداره. برای فایل‌های بزرگ‌تر (تا 2GB) باید یک [Local Bot API Server](https://github.com/tdlib/telegram-bot-api) جدا راه‌اندازی کنید که کمی پیچیده‌تره؛ اگه لازمه بگو تا راهنمایی جداگانه بدم.

## مراحل راه‌اندازی

### 1. ساخت ربات و گرفتن توکن
با [@BotFather](https://t.me/BotFather) در تلگرام یه ربات جدید بسازید و `BOT_TOKEN` رو کپی کنید.

### 2. آپلود پروژه در گیت‌هاب
```bash
cd telegram-video-bot
git init
git add .
git commit -m "Initial commit: telegram video bot"
git branch -M main
git remote add origin https://github.com/<username>/<repo-name>.git
git push -u origin main
```

### 3. دیپلوی روی Railway
1. وارد [railway.com](https://railway.com/) بشید و **New Project → Deploy from GitHub repo** رو بزنید.
2. ریپازیتوری که ساختید رو انتخاب کنید.
3. Railway به‌صورت خودکار `railway.json` و `requirements.txt` رو تشخیص می‌ده و پروژه رو build می‌کنه.

### 4. تنظیم متغیرهای محیطی (Environment Variables)
توی تب **Variables** پروژه در Railway این‌ها رو اضافه کنید:
| Key | Value |
|---|---|
| `BOT_TOKEN` | توکنی که از BotFather گرفتید |
| `PUBLIC_URL` | آدرس اپ روی Railway (مرحله بعد توضیح داده شده) |
| `WEBHOOK_SECRET` | یه رشته‌ی رندوم دلخواه، مثلاً از `openssl rand -hex 16` |

### 5. فعال کردن دامنه عمومی و گرفتن PUBLIC_URL
1. توی تب **Settings → Networking** پروژه، روی **Generate Domain** بزنید.
2. آدرسی که ساخته می‌شه (مثل `https://your-app.up.railway.app`) رو کپی کنید و به‌عنوان مقدار `PUBLIC_URL` در Variables ثبت کنید.
3. بعد از ثبت، Railway پروژه رو دوباره دیپلوی می‌کنه و ربات خودش webhook رو تنظیم می‌کنه.

### 6. تست
توی تلگرام به ربات‌تون `/start` بزنید، بعد یه ویدیو براش بفرستید. باید لینک دانلود دریافت کنید.

## ساختار پروژه
```
telegram-video-bot/
├── bot.py            # کد اصلی ربات (aiogram + aiohttp webhook)
├── requirements.txt  # وابستگی‌های پایتون
├── Procfile          # دستور اجرا (پشتیبان)
├── railway.json       # تنظیمات build/deploy برای Railway
├── .env.example       # نمونه متغیرهای محیطی
├── .gitignore
└── downloads/         # فایل‌های دانلودشده اینجا سرو می‌شن (/files/...)
```

## نکات مهم برای Production
- **فضای ذخیره‌سازی موقتی است**: روی Railway فایل‌سیستم persistent نیست مگر یک [Volume](https://docs.railway.com/reference/volumes) وصل کنید؛ در غیر این صورت با هر ری‌استارت فایل‌های داخل `downloads/` پاک می‌شن.
- برای مقیاس بزرگ‌تر یا نگهداری دائمی فایل‌ها، بهتره به‌جای ذخیره روی دیسک محلی از یک object storage مثل **Cloudflare R2** یا **AWS S3** استفاده کنید و لینک presigned بسازید.
- اگه می‌خواید فایل‌های بزرگ‌تر از 20MB هم پشتیبانی بشه، باید یک container جدا برای Local Bot API Server کنار این سرویس در Railway اجرا کنید.
