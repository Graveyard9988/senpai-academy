# ابزارهای محلی سنپای

از نسخهٔ کامل فورک استفاده کنید. بستهٔ Starter مخزن اصلی این ابزارها را ندارد. با پایتون ۳٫۱۲ در پوشهٔ پروژه اجرا کنید. در ویندوز به جای دستور فعال‌سازی، از مسیر پایتون محیط مجازی استفاده کنید.

```sh
git clone https://github.com/Graveyard9988/senpai-academy.git
cd senpai-academy
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r tools/extras/requirements.txt
python tools/plus.py --help
python tools/plus.py dashboard tests/fixtures/vault/Courses/feedback "$HOME/demo.html"
```

فایل demo.html را باز کنید. این نمونه ساختگی است. مسیرهای بعدی را با مسیرهای شخصی خارج از مخزن جایگزین کنید. فایل‌های خروجی خصوصی‌اند و باید نام تازه داشته باشند. هنگام آزمون مستقل از ابزارهای تمرین و پاسخ‌گویی استفاده نکنید.

## گزارش

```sh
course="$HOME/Academy/Courses/math"
python tools/plus.py dashboard "$course" "$HOME/week.html"
```

گزارش ایستا است. برای به‌روزرسانی دوباره بسازید. میانگین سطح، مشاهده‌های بدون شواهد را حساب نمی‌کند. هنگام بستن جلسه با tools/state.py تاریخ محلی دستگاه در انتهای فایل ثبت می‌شود. برای جلسات قدیمی یا دستی، تنها اگر تاریخ واقعی را می‌دانید، یک خط مانند `<!-- academy-date: 2025-03-21 -->` در پایان فایل بگذارید. تاریخ ورودی میلادی است و تقویم شمسی نمایش داده می‌شود. جلسهٔ بدون تاریخ در نمودار کلی باقی می‌ماند و در آمار هفتگی و تقویم محاسبه نمی‌شود. خطای حل‌نشده در چند مشاهده ممکن است همان خطای قدیمی باشد. برنامه هنگام مسدود بودن نمایش شواهد گزارشی نمی‌سازد. فونت [وزیرمتن](https://github.com/rastikerdar/vazirmatn/tree/6e553e33489a8f9dfaccc76860a2e3f3c1e66de7) با [مجوز OFL](extras/OFL.txt) در HTML جاسازی می‌شود.

## آنکی و مرور

```sh
python tools/plus.py import "$HOME/anki.tsv" "$course/cards.jsonl"
python tools/plus.py review "$course/cards.jsonl" "$course/math.fsrs.json"
python tools/plus.py export "$course/cards.jsonl" "$HOME/return.txt"
```

از آنکی متن سادهٔ UTF-8 با جداکنندهٔ تب و فقط دو ستون سؤال و جواب بگیرید. HTML، برچسب و رسانه را غیرفعال کنید. برای ورود به آنکی نوع Basic را انتخاب کنید. فقط متن کارت ساده منتقل می‌شود. شناسه از سؤال ساخته می‌شود و مهارت ورودی Anki است. این مسیر متنی شناسه و زمان‌بندی قبلی را منتقل نمی‌کند. برای هر دسته یک فایل زمان‌بندی اختصاصی داشته باشید و هم‌زمان دو مرور باز نکنید. کارت‌های جدید و سررسیدشده را با Enter برگردانید و امتیاز ۱ تا ۴ بدهید. FSRS بعد از هر امتیاز فایل زمان‌بندی را به‌روز می‌کند. برنامهٔ جلسات اصلی مستقل است.

## بسته‌های آنکی

برای جابه‌جایی رسانه، قالب‌ها و اطلاعات زمان‌بندی موجود در بسته، از مسیر پوشهٔ مستقل استفاده کنید. هنگام خروجی گرفتن در آنکی، گزینه‌های رسانه و زمان‌بندی را فعال کنید. فقط بسته‌های مورد اعتماد را باز کنید. پوشهٔ خروجی خصوصی است. مقصد بستهٔ تازه باید بیرون از آن پوشه باشد.

```sh
python tools/plus.py import "$HOME/source.apkg" "$HOME/study.ankidir"
python tools/plus.py export "$HOME/study.ankidir" "$HOME/copy.apkg"
```

برای تمرین در سنپای، کارت‌های متنی دو فیلدی ساده، دوطرفه و جای‌خالی را به JSONL تبدیل کنید. در این مسیر قالب‌بندی، برچسب، رسانه و سوابق آنکی منتقل نمی‌شوند. هر دو فیلد باید متن داشته باشند. برای کارت جای‌خالی در فیلد اول از الگوی `{{c1::پاسخ}}` استفاده کنید. هر جهت و هر شمارهٔ جای‌خالی زمان مرور مستقل دارد.

```sh
python tools/plus.py import "$HOME/text.apkg" "$HOME/study.jsonl"
python tools/plus.py review "$HOME/study.jsonl" "$HOME/cards.fsrs.json"
python tools/plus.py export "$HOME/study.jsonl" "$HOME/new.apkg"
```

## پشتیبان

```sh
python tools/plus.py backup "$course" "$HOME/math.senpai"
python tools/plus.py restore "$HOME/math.senpai" "$HOME/Academy/Courses/math-restored"
```

تمام فایل‌های پوشهٔ دوره، از جمله فایل‌های مخفی، در حافظه خوانده می‌شوند. برای پوشه‌های کوچک و مورد اعتماد استفاده کنید. هنگام پشتیبان‌گیری دوره را تغییر ندهید. گذرواژهٔ بلند و یکتا را در مدیر رمز نگه دارید. **رمز فراموش‌شده قابل بازیابی نیست.** پشتیبان از Scrypt و Fernet استفاده می‌کند. اصل فایل‌ها و خروجی بازیابی رمزگذاری نمی‌شوند. بازیابی را در یک پوشهٔ جدید امتحان کنید و پیش از حذف اصل، محتوای آن را بررسی کنید.

## منابع و آموزش محلی

```sh
python tools/plus.py extract "$HOME/course.pdf" "$HOME/lesson.txt"
python tools/plus.py extract "$HOME/slides.pptx" "$HOME/slides.txt"
python -m pip install -r tools/extras/audio.txt
python tools/plus.py extract "$HOME/talk.wav" "$HOME/talk.txt" --model "$HOME/models/whisper"
python tools/plus.py ask qwen3:4b --source "$HOME/lesson.txt" --compact
```

PDF متنی، متن شکل‌های اسلاید، TXT و Markdown با نشانی منبع استخراج می‌شوند. OCR موجود نیست. فقط برای صوت به faster-whisper و مدل محلی سازگار با CTranslate2 نیاز دارید. خروجی صوت دارای زمان است.

برای پرسش، Ollama را با مدل محلی نصب‌شده و قابلیت ابری خاموش اجرا کنید. نام مدل خود را جایگزین کنید. اتصال به 127.0.0.1 روی پورت 11434 است. بدون گزینهٔ منبع هم می‌توانید سؤال بپرسید. در حالت عادی حداکثر ۱۲ هزار نویسه از ابتدای منبع و ۱۰۲۴ توکن پاسخ استفاده می‌شود. حالت کم‌مصرف بر اساس واژه‌های مشترک سه قطعهٔ حداکثر ۵۰۰ نویسه‌ای را انتخاب می‌کند و سقف پاسخ ۲۵۶ توکن است. ممکن است بخشی از زمینه حذف شود. پاسخ و ارجاع مدل را با متن اصلی تطبیق دهید.
