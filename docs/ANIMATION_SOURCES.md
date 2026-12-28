# انیمیشن راه رفتن و منابع رایگان

## واقعیت فنی
عکس‌های واقع‌گرایانهٔ تمام‌قد شما (ایران/روسیه/چین/کره) **اسپرایت‌شیت walk cycle ندارند**.
از یک عکس ثابت نمی‌شود فریم‌های راه رفتن حرفه‌ای ساخت مگر با ابزار AI جدا (مثل Loopixel / Spriterrific) که خروجی را باید دستی آپلود کرد.

## راه‌حل داخل بازی (الان)
در `main.gd` انیمیشن **procedural** اضافه شده:
- هنگام حرکت: bob عمودی (بالا-پایین پا)
- هنگام مشت/لگد: lean به جلو
بدون نیاز به فایل walk جدا.

## ریپوهای مفید GitHub / رایگان

### قالب beat-em-up (Godot)
1. **quiver-dev/template-beat-em-up** — قالب کامل Streets of Rage برای Godot 4 (۱۳۷⭐)
   https://github.com/quiver-dev/template-beat-em-up
2. **WIL-TZY/beat-em-up** — دمو Godot سبک شورش در شهر
   https://github.com/WIL-TZY/beat-em-up
3. **yockgen/godot-tut01** — آموزش ساده beat-em-up
   https://github.com/yockgen/godot-tut01

### اسپرایت رایگان (پیکسل — نه واقع‌گرایانه)
4. **Streets of Fight (Ansimuz)** — CC0 روی OpenGameArt
   https://opengameart.org/content/streets-of-fight
5. **godotengine/godot-demo-projects** → `2d/skeleton` — اسکلت ۲بعدی
   https://github.com/godotengine/godot-demo-projects

### تولید walk از یک عکس (خارج از گیت‌هاب)
- Voidless Pixel Walk Cycle Generator
- Loopixel / Spriterrific (AI sprite from still)

## توصیه برای پروژهٔ شما
- شخصیت‌های واقع‌گرا = یک فریم تمام‌قد + bob در کد (همین الان)
- دشمنان می‌توانند از پک پیکسل CC0 Ansimuz باشند
- اگر بعداً شیت walk داشتید: پوشه `assets/characters/<name>_walk.png` و AnimatedSprite2D
