# turkish-postpositions-fa — حرف‌های اضافهٔ ترکی برای فارسی‌زبان‌ها

یک **Agent Skill** قطعی برای بخشی از دستور زبان ترکی که فارسی‌زبان‌ها
هر روز در آن گیر می‌کنند: حرف‌های اضافه (پس‌اضافه‌ها). بعد از
[`turkish-nouns-fa`](https://github.com/mohammad-abbasi-sh/turkish-nouns-fa)
(حالت‌های اسم) و
[`turkish-verbs-fa`](https://github.com/mohammad-abbasi-sh/turkish-verbs-fa)
(صرف فعل)، این ستون سوم است — *benim için* در برابر *bana göre* در
برابر *benden sonra*، *sabaha kadar* در برابر *ev kadar*، و پسوند
-le/-la که `araba ile` را به `arabayla` تبدیل می‌کند.

فارسی برای «برای» / «با» / «تا» یک کلمه دارد؛ ترکی یک دستگاه کامل:
هر حرف اضافه یک حالت می‌خواهد، یک کلمهٔ فارسی به سه حرف اضافهٔ
ترکیِ مختلف با سه حالت مختلف می‌رسد، و ضمیرها با گروه حرف اضافه
حالتشان عوض می‌شود. `turkish-postpositions-fa` همهٔ این انتخاب‌ها را
**قطعی** می‌کند: یک موتور پایتون بدون وابستگی + جدول دستی A1 تا B1
(۳۰ حرف اضافه، ۱۵۶ اسم، ۴۶ فعل، جدول کامل ضمیرها، با معنی فارسی)،
با همهٔ توضیح‌ها به فارسی.

بدون فراخوانی مدل. بدون دانلود. بدون کلید API. فقط کتابخانهٔ استاندارد
پایتون ۳٫۸ به بالا.

## مسئله

```
زبان‌آموز می‌نویسد:   Ben için geldim.     /  Ev göre bu doğru.
ایجنت (از حفظ):      درست به نظر می‌رسد ✓   ← هر دو غلط‌اند، و حالا
                                              زبان‌آموز هر دو غلط را حفظ می‌کند

با turkish-postpositions-fa:
$ python3 scripts/turkish_postpositions.py check "Ben için geldim."
✗ [TPP-01] «için» با ضمیر حالت مالکیت می‌خواهد: «benim için»، نه «Ben için».
  درستش: Benim için geldim.

$ python3 scripts/turkish_postpositions.py check "Ders sonra geldim."
✗ [TPP-04] «sonra» حالت Ablative می‌خواهد: «dersten sonra»، نه «ders sonra».
  درستش: Dersten sonra geldim.
```

قبل/بعد، از موتور:

| قبل (حدسی) | بعد (turkish-postpositions-fa) |
|---|---|
| *Ben için geldim* | *Benim için geldim* — için ضمیر مالکیت می‌خواهد |
| *Benim göre bu doğru* | *Bana göre bu doğru* — göre ضمیر -e می‌خواهد |
| *Ben sonra gel* | *Benden sonra gel* — sonra ضمیر -den می‌خواهد |
| *Onların için aldım* | *Onlar için aldım* — onlar استثناست |
| *Eve için geldim* | *Ev için geldim* — için اسم ساده می‌خواهد |
| *Ev göre bu doğru* | *Eve göre bu doğru* — göre حالت -e می‌خواهد |
| *Ders sonra geldim* | *Dersten sonra geldim* — sonra حالت -den می‌خواهد |
| *Kitaple yazdım* | *Kitapla yazdım* — واکهٔ پسین → -la |
| *Arabala gittim* | *Arabayla gittim* — بعد از واکه y واسط می‌گیرد |
| *Sabah kadar çalıştım* | *Sabaha kadar çalıştım* — kadar در معنی «تا» حالت -e می‌خواهد |
| *Geldi sonra eve gittim* | *Geldikten sonra eve gittim* — بعد از فعل -DIktAn می‌آید |

## چه چیزی داخلش است

```
skills/turkish-postpositions-fa/
  SKILL.md                     اسکیل ایجنت (قرارداد)
  scripts/turkish_postpositions.py  موتور — lookup, pron, ile, case, check, fix, quiz, anki
  data/postpositions.json      ۳۰ حرف اضافه + ۱۵۶ اسم + ۴۶ فعل + ضمیرها (دستی و بررسی‌شده)
  references/
    postposition-tables.md     سه گروه حالتی، جدول عدم تقارن ضمیر، نقشهٔ برخورد فارسی
    persian-traps.md           خطاهای تداخل فارسی (دو معنای kadar، beri/ itibaren، dolayı/ötürü/yüzünden)
cursor/turkish-postpositions-fa.mdc  قانون کرسر (همان قرارداد، خلاصه‌شده)
mcp-server/                    سرور MCP (stdio) با ۹ ابزار
tests/                         ۹۸ تست، همه پاس (unittest استاندارد)
dist/turkish-postpositions-fa-skill.zip  بستهٔ آمادهٔ آپلود در Claude.ai
```

دستورها:

```bash
python3 scripts/turkish_postpositions.py lookup göre
python3 scripts/turkish_postpositions.py pron ben sonra   # → benden sonra
python3 scripts/turkish_postpositions.py pron onlar için  # → onlar için (استثنا)
python3 scripts/turkish_postpositions.py ile araba         # → arabayla
python3 scripts/turkish_postpositions.py case kitap göre   # → kitaba göre
python3 scripts/turkish_postpositions.py check "Ben için geldim."
python3 scripts/turkish_postpositions.py fix "Ders sonra geldim."
python3 scripts/turkish_postpositions.py quiz --n 5 --level A1 --seed 42
python3 scripts/turkish_postpositions.py anki --kind pronouns --out cards.tsv   # ۲۰۷ کارت
python3 scripts/turkish_postpositions.py anki --out all.tsv   # ۱٬۰۶۹ کارت
python3 scripts/turkish_postpositions.py list --group abl
```

## نصب

**Claude Code** — پوشهٔ `skills/turkish-postpositions-fa/` را در پوشهٔ
اسکیل‌های پروژه (یا `~/.claude/skills/` برای استفادهٔ سراسری) کپی
کنید. فرانت‌متر `SKILL.md` آن را قابل کشف می‌کند؛ مسیر اسکریپت در
دستورها نسبت به پوشهٔ اسکیل است.

**Claude.ai** — فایل `dist/turkish-postpositions-fa-skill.zip` را به‌عنوان
اسکیل آپلود کنید (زیپ شامل `SKILL.md`، اسکریپت، داده و مراجع است).

**Cursor** — فایل `cursor/turkish-postpositions-fa.mdc` را در
`.cursor/rules/` و پوشهٔ `skills/turkish-postpositions-fa/` را در پروژه
کپی کنید. Windsurf / Cline / Continue: ببینید `cursor/README.md`.

**هر کلاینت MCP** — کلاینت را به سرور stdio وصل کنید:

```json
{
  "mcpServers": {
    "turkish-postpositions-fa": {
      "command": "python3",
      "args": ["/path/to/mcp-server/turkish_postpositions_mcp_server.py"]
    }
  }
}
```

ابزارها: `lookup_postposition`، `pronoun_form`، `ile_form`،
`case_form`، `check_sentence`، `fix_sentence`، `quiz`، `anki_export`،
`list_postpositions`.

## چرا نه فقط یک اپ دیگر؟

راهنماهای حرف اضافهٔ ترکی (Turkish Textbook، elon.io، turklogic) و
دسته‌های فلش‌کارت (Brainscape) *مرجع برای زبان‌آموز* هستند — این
پروژه *ابزار برای ایجنت* است: قطعی، اسکریپتی، مناسب CI، با خروجی
JSON، بررسی‌کنندهٔ جمله با نه کلاس خطا (TPP-01 تا TPP-09)، کوئیز،
خروجی Anki و رابط MCP؛ پس یک ایجنت معلم، یک خط لولهٔ محتوا یا یک
بات کلاسی می‌تواند بدون حدس زدن، جست‌وجو کند، بررسی کند و تمرین
بدهد. مجموعه‌دادهٔ ۳۰ حرف اضافه اصیل و دستی بررسی‌شده است، با معنی
فارسی و تله‌های تداخل فارسی (یک کلمهٔ فارسی برای چند حرف اضافهٔ
ترکی، دو معنای kadar، عدم تقارن ضمیر، استثنای onlar) که راهنماهای
انگلیسی‌زبان هرگز پوشش نمی‌دهند.

## محدودیت‌های صادقانه

- فهرست، واژگان اصلی A1 تا B1 است (نسخهٔ ۱٫۰٫۰) — جایگزین فرهنگ لغت
  برای حرف‌های اضافهٔ خارج از آن نیست؛ کلمات ناشناخته با برچسب
  *در فهرست نیست* برمی‌گردند، نه با جواب.
- بررسی‌کنندهٔ جمله عمداً محافظه‌کار است: جمله‌های ساده با اسم،
  ضمیر، کلمهٔ زمانی یا عدد شناخته‌شده قبل از حرف اضافه. خوانش مالکیت
  (`evi için` = برای خانهٔ او)، قید تنها (`Sonra gel`)، بند فعلی
  (`geldikten sonra`، `gelmek için`، `gelmiş gibi`)، عبارت اندازه
  (`iki saat kadar`، `üç gün önce`) و متن نقل‌قول حدس زده نمی‌شوند.
  «یافت نشد» یعنی «درست است» نیست.
- `doğru` و `başka` صفت هم هستند (`Bu doğru.` = این درست است) —
  بررسی‌کننده فقط وقتی آن‌ها را حرف اضافه می‌گیرد که بعدشان فعل بیاید.
- `yedi` هم عدد هفت است و هم گذشتهٔ `yemek` (خوردن): قبل از
  sonra/önce بررسی‌کننده هر دو خوانش را فهرست می‌کند به‌جای آنکه
  حدس بزند.
- یک مرجع قطعی است، نه معلم: سبک یا طبیعی بودن جمله را قضاوت
  نمی‌کند.

## نزدیک‌ترین‌ها — و تفاوت

تا امروز (دسامبر ۲۰۲۶) هیچ اسکیل ایجنت، CLI یا سرور MCP برای حرف‌های
اضافهٔ ترکی وجود ندارد. نزدیک‌ترین پروژه‌ها مسئلهٔ دیگری را حل
می‌کنند:

- [timaxmetov/turkish-postpositions](https://github.com/timaxmetov/turkish-postpositions)
  (★0) — یک وب‌اپ تمرینی برای زبان‌آموزان روسی‌زبان: ابزار مطالعه
  برای انسان، بدون اسکیل ایجنت، بدون CLI، بدون MCP، بدون فارسی.
- [oguzhankayan/turkish-native](https://github.com/oguzhankayan/turkish-native)
  (★95) — یک اسکیل ترجمه‌زدگی (ترکیِ بومی در برابر ترکیِ ترجمه‌شده):
  دربارهٔ طبیعی بودن عبارت است، بدون موتور حرف اضافه، بدون جدول حالت،
  بدون فارسی.
- [yucezerey/turkish-anti-ai-skill](https://github.com/yucezerey/turkish-anti-ai-skill)
  (★351) — یک اسکیل انسانی‌ساز (ترکیِ هوش مصنوعی را انسانی کن):
  دربارهٔ سبک است، بدون موتور حرف اضافه و بدون فارسی.

این پروژه اولین بررسی‌کنندهٔ قطعی حرف اضافه برای فارسی‌زبان‌هاست:
جدول دستی حالت هر حرف اضافه، ماتریس حالت ضمیر با استثنای onlar،
بررسی‌کنندهٔ جمله با نه کلاس خطا، کوئیز، ۱٬۰۶۹ کارت Anki، قانون
کرسر و سرور MCP — همه با توضیح فارسی.

## نقشهٔ راه

- اسم‌های مکانی پس‌اضافه‌ای (`içinde`، `üstünde`، `yanında`،
  `arasında`) — الگوی مضاف‌الیه + پسوند مالکیت.
- شکل‌های شخص‌دار (`yerime`، `sayende`، `adına`، `açımdan`).
- `nedeniyle` / `sonucunda` / `gereğince` بعد از یک دور راستی‌آزمایی.
- رشد فهرست اسم به ۲۵۰ (B2)؛ مشارکت آزاد است (طرحواره در
  `SKILL.md` — هر ترکیب را با مرجع دستور زبان بررسی کنید).
- زمان‌بندی تکرار فاصله‌دار برای `quiz`.

## مجوز

MIT — ببینید LICENSE.
