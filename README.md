# Found footage made in Blender

<img src="media/film.webp" width="100%" alt="The film: a man with a torch next to a parked taxi in the fog, then a tunnel whose lamps go out">

A foggy night in an old Iranian Peykan taxi, filmed on a phone from 2007. Except nobody filmed it. It is a Blender scene built by Python scripts, and all of it is here: the car, the road, the tunnel, the phone filter and the sound.

Watch it with sound: [the film](https://x.com/AmirAnonn/status/2135758376688627741), [the film layer by layer](https://x.com/AmirAnonn/status/2136071529687646510). [به فارسی](#فارسی)

## Open it

1. Install [Blender 5.2](https://www.blender.org/download/) or newer.
2. Download [peykan-chalus.blend](https://github.com/atmirrr/blender-found-footage/releases/latest/download/peykan-chalus.blend) (80 MB) and open it.

You are in the front seat, looking through the phone. `Space` plays the film, `F12` renders the picture you are on. Drag with the middle mouse button to climb out and look around, `0` on the number pad puts you back behind the phone. The car never moves: the road is driven past it.

![The same picture as wireframe, clay, materials, lamps, fog and lens, and through the phone](media/layers.jpg)

## Make an old phone video of your own

```
python3 phone/phone2007.py my-video.mp4 old.mp4
```

It needs Python 3 and [ffmpeg](https://ffmpeg.org/download.html), nothing from Blender. Wide and vertical videos keep their shape, the sound stays as it is. All the numbers are in [phone/look.txt](phone/look.txt). On Windows write `python` instead of `python3`.

## Render the film

```
blender -b peykan-chalus.blend -a -- --cycles-device METAL
python3 phone/phone2007.py frames film.mp4 --sound sound/film4.m4a
```

The first line draws 966 pictures into `frames/`, about 3 seconds each on an M4 Mac mini. `METAL` is for a Mac. Write `OPTIX` for an NVIDIA card, `HIP` for AMD, or stop after `-a` to let the processor do it slowly. The second line makes the film out of them. If `blender` isn't a command on your computer, write the full path to it.

## Build it from the code

```
python3 build.py
```

This makes the whole scene again in about 40 seconds and leaves it in `scene/film4.blend`. Change something, run it again, and only what changed is built.

| Where | What |
|---|---|
| `car/` | the Peykan, 917 parts, and the script that models it |
| `scene/film4.py` | the film: the route, the speed, who comes when. Its parts are the `f4_*.py` files: road, cabin, dashboard, prayer beads, roadside, tunnel, camera |
| `scene/film.py`, `film2.py`, `film3.py` | the earlier cuts. `film4.py` still takes functions out of `film2.py` and `film3.py` while it runs, so don't delete them |
| `scene/scene.py`, `scene_road.py` | the first two tests. The people and the wet road still come from there |
| `scene/bd_*.py` | the layers in the picture above: `python3 build.py wire clay mat night raw` |
| `phone/` | the 2007 phone |
| `sound/` | the radio, the car, everything that passes it |

It is working code, not tidy code: long lines, short names.

![The Peykan on its own](media/car.webp)

## What isn't here

The song. In the film the radio plays «مرا ببوس», and that isn't mine to give away. `sound/film4.m4a` is the same sound without it. To put your own song on the radio:

```
blender -b -P sound/sound4.py -- --song my-song.mp3 --stop 116.7
```

Second 116.7 of your song then falls on the moment the headlamps die, and the music stops there. The result is `sound/film4-song.m4a`: use it in place of `film4.m4a` when you make the film.

## Made with

Claude Opus 5.6 wrote the scripts. The film took about 20 hours, most of it waiting for renders. The look started from [Kayıp Adam](https://github.com/avenoxai/kayip-adam) by Avenox, a night film made the same way.

## License

MIT, see [LICENSE](LICENSE). The few things made by others are listed in [CREDITS.md](CREDITS.md).

<div dir="rtl" lang="fa">

## فارسی

یه پیکان تاکسی تو یه شب مه گرفته تو جاده چالوس، انگار یکی با گوشی سال ۲۰۰۷ ازش فیلم گرفته. ولی کسی فیلم نگرفته، همه‌ش یه صحنه‌ی Blender هست که با کد Python ساخته شده و کاملش اینجاست: ماشین، جاده، تونل، فیلتر گوشی و صدا.

با صدا ببینید: [خود فیلم](https://x.com/AmirAnonn/status/2135758376688627741)، [لایه لایه](https://x.com/AmirAnonn/status/2136071529687646510)

### بازش کنید

اول [Blender 5.2](https://www.blender.org/download/) یا جدیدتر رو نصب کنید، بعد فایل [peykan-chalus.blend](https://github.com/atmirrr/blender-found-footage/releases/latest/download/peykan-chalus.blend) رو دانلود و باز کنید (۸۰ مگابایت).

رو صندلی جلو نشستید و از تو گوشی نگاه میکنید. با `Space` پخش میشه و `F12` از همون لحظه رندر میگیره. دکمه‌ی وسط mouse رو نگه دارید و بکشید تا از ماشین بیاید بیرون و دورش بچرخید، با `0` برمیگردید پشت گوشی.

### فیلتر گوشی ۲۰۰۷ رو ویدیوی خودتون

فقط Python 3 و [ffmpeg](https://ffmpeg.org/download.html) میخواد. ویدیو افقی باشه یا عمودی، شکلش عوض نمیشه. تو Windows به جای `python3` بنویسید `python`.

</div>

```
python3 phone/phone2007.py my-video.mp4 old.mp4
```

<div dir="rtl" lang="fa">

### رندر گرفتن

خط اول ۹۶۶ تا عکس میسازه، رو M4 Mac mini هر کدوم حدود ۳ ثانیه. خط دوم از عکس‌ها فیلم میسازه. اگه کارت گرافیکتون NVIDIA هست به جای `METAL` بنویسید `OPTIX`، برای AMD بنویسید `HIP`.

</div>

```
blender -b peykan-chalus.blend -a -- --cycles-device METAL
python3 phone/phone2007.py frames film.mp4 --sound sound/film4.m4a
```

<div dir="rtl" lang="fa">

### ساختن از روی کد

این یه خط کل صحنه رو تو حدود ۴۰ ثانیه از صفر میسازه. یه چیزی رو تو فایل‌های `scene/f4_*.py` عوض کنید و دوباره اجراش کنید.

</div>

```
python3 build.py
```

<div dir="rtl" lang="fa">

کد تمیزی نیست. نسخه‌ی نهایی `film4.py` هست ولی هنوز یه سری تابع رو از وسط `film2.py` و `film3.py` برمیداره، پس پاکشون نکنید.

### چی توش نیست

آهنگ. «مرا ببوس» که تو فیلم از رادیو پخش میشه مال من نیست. همون صدا بدون آهنگ تو `sound/film4.m4a` هست، آهنگ خودتون رو هم اینجوری میتونید بذارید رو رادیو. ثانیه‌ی ۱۱۶.۷ آهنگ میفته رو لحظه‌ای که چراغ‌های ماشین خاموش میشن و همونجا قطع میشه. نتیجه‌ش `sound/film4-song.m4a` هست، موقع ساختن فیلم به جای `film4.m4a` اون رو بدید.

</div>

```
blender -b -P sound/sound4.py -- --song my-song.mp3 --stop 116.7
```
