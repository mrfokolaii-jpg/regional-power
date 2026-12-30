# گرافیک فوتورئال مراحل

## سبک هدف (Higgsfield / Golden Hour)
- نور غروب طلایی (Golden Hour) با سایه نرم
- لایه‌های پارالاکس: آسمان → کوه/افق → خیابان
- سایه تماس زیر شخصیت‌ها
- متریال طبیعی روی عکس‌های واقعی محله‌ها

## لایه‌ها در بازی
1. `sky.png` — آسمان (parallax 0.08)
2. `<city>_layer_far.png` — خط افق / ساختمان دور (0.3)
3. `*_layer_street.png` — خیابان و محله (1.0)

## نکته
بازی ۲بعدی موبایل است؛ مدل High-Poly سه‌بعدی مستقیم اجرا نمی‌شود.
کیفیت فوتورئال از **عکس‌های واقعی محله + نورپردازی Golden Hour + سایه** تامین می‌شود.

---

## پرامپت ثابت ارتقای تصویر پس‌زمینه (برای ویرایش عکس محله)

پیشوند ثابت (اول همه‌ی پرامپت‌ها):

```
Edit this image. Keep the exact composition, camera angle, building layout, street, signs and Persian text unchanged. 2D side-scrolling game background, orthographic side view, 1920x1080, photorealistic. Change only the following:
```

### ۱۲ جلوه

1. **Procedural detail** — weathered stone, brick, plaster, irregular grain, chips, dirt, no repeating patterns  
2. **Normal map** — cracks in asphalt, worn curb edges, tile grout, brick depth  
3. **Roughness** — matte dusty plaster, glossy tiles, shiny glass, metal shutters, damp road spots  
4. **Ambient occlusion** — soft darkening under balconies, trees, doorways, wall bases, cars  
5. **HDRI sky** — warm late-afternoon golden-hour sky, sun low from left, soft clouds  
6. **Soft shadows** — trees/poles/buildings across sidewalk & road toward right, blurred penumbra  
7. **Reflections** — sky in shop windows, puddles on asphalt, glossy car paint  
8. **Backlit leaves** — translucent leaves, warm green-yellow edges, light through canopy  
9. **Atmosphere / particles** — light dust, floating leaves, distant haze  
10. **Volumetric light** — soft god rays between buildings and through trees  
11. **Depth** — far buildings hazier, lower contrast; foreground crisp  
12. **Color grade** — warm highlights, slightly teal shadows, rich contrast, filmic AAA look  

### منفی
```
cartoon, painting, blurry, distorted buildings, changed layout, extra text, watermark, people, characters
```

## جلوه‌های runtime در بازی (بدون نیاز به رندر مجدد همه عکس‌ها)
در `tools/apply_vfx_to_main.py` روی `main.gd` اعمال می‌شود:
- Golden Hour overlay + gradient آسمان
- vignette لبه
- سایه نرم زیر شخصیت و درخت
- درختان با برگ پشت‌نور (backlit)
- پرتو نور حجمی (god rays)
- غبار / ذرات سبک
- color grade گرم + سایه teal
- AO نرم پایین صفحه و کنار دیوار
