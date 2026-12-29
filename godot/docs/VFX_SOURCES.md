# منابع جلوه‌های بصری

این پروژه از ایده‌ها و الگوهای مخازن زیر الهام گرفته (کد سبک‌شده برای Canvas2D موبایل):

| منبع | کاربرد در بازی |
|------|----------------|
| [haowg/GODOT-VFX-LIBRARY](https://github.com/haowg/GODOT-VFX-LIBRARY) | جرقه ضربه، انفجار کشتن، حلقه مشت، گردوغبار |
| [ArseniyMirniy/Godot-4-Color-Correction](https://github.com/ArseniyMirniy/Godot-4-Color-Correction-and-Screen-Effects) | Golden Hour، vignette، گرمای رنگ |
| [quiver-dev/template-beat-em-up](https://github.com/quiver-dev/template-beat-em-up) | حس مبارزه، لرزش صفحه، فیدبک ضربه |
| [GDQuest/godot-shaders](https://github.com/GDQuest/godot-shaders) | الگوی hit_flash.gdshader |
| [alexnikop/VFEZ-godot](https://github.com/alexnikop/VFEZ-godot) | ایده لایه‌بندی افکت |

## فایل‌های محلی
- `godot/shaders/hit_flash.gdshader`
- `godot/shaders/golden_hour.gdshader`
- `tools/patch_vfx_pack.py` — در CI روی main.gd اعمال می‌شود

## محدودیت
افزونه‌های سنگین مثل Lit (نیاز 4.5+) و کل کتابخانه ۳۵ افکت روی APK موبایل با بیلد فعلی (Godot 4.2.2 + Canvas draw) کپی کامل نشده‌اند؛ معادل سبک آن‌ها در کد بازی پیاده شده است.
