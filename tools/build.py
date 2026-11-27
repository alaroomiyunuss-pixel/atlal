"""يبني موقع «أطلال» الثابت من data/startups.json إلى مجلد docs/"""
import json, os, shutil, html, csv, re
from urllib.parse import quote
from collections import Counter, defaultdict
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs')
BASE = 'https://alaroomiyunuss-pixel.github.io/atlal/'
D = json.load(open(os.path.join(ROOT, 'data', 'startups.json')))
UPDATED = date.today().isoformat()
e = lambda s: html.escape(str(s if s is not None else ''), quote=True)

CATS = {
 'fintech': 'التقنية المالية', 'ecommerce': 'التجارة الإلكترونية', 'marketplace': 'الأسواق والمنصات الوسيطة',
 'social': 'التواصل الاجتماعي', 'media': 'الإعلام والترفيه', 'music': 'الموسيقى', 'transport': 'النقل والتنقل',
 'food': 'الأغذية والتوصيل', 'travel': 'السفر والضيافة', 'hardware': 'الأجهزة والعتاد', 'software': 'البرمجيات وSaaS',
 'productivity': 'الإنتاجية والأعمال', 'marketing': 'التسويق والإعلان', 'analytics': 'البيانات والتحليلات',
 'education': 'التعليم', 'health': 'الصحة', 'realestate': 'العقار ومساحات العمل', 'services': 'الخدمات عند الطلب',
 'gaming': 'الألعاب', 'energy': 'الطاقة والمركبات', 'legal': 'الخدمات القانونية', 'ai': 'الذكاء الاصطناعي',
 'crypto': 'العملات الرقمية', 'logistics': 'الشحن واللوجستيات'}

CAUSES = {
 'business_model': ('نموذج عمل فاشل', 'وجدت الشركة مستخدمين وربما أحبّوها، لكنها لم تجد طريقة مستدامة لتحويل هذا الحب إلى دخل يغطي التكاليف. كثير من هذه الشركات اعتمدت على «نكبر أولاً ونفكر في الربح لاحقاً» حتى نفد الوقت.', 'اختبر الاستعداد للدفع من أول شهر، ولو بسعر رمزي، قبل أن تنفق على النمو.'),
 'unit_economics': ('اقتصاديات وحدة خاسرة', 'كل طلب أو عميل جديد كان يكلّف الشركة أكثر مما يدرّ عليها. ومع النمو لم تتحسن الصورة بل تضاعفت الخسارة، لأن الخلل في المعادلة نفسها لا في الحجم.', 'احسب تكلفة الطلب الواحد وهامشه قبل التوسع، ولا تفترض أن الحجم سيصلح معادلة خاسرة.'),
 'competition': ('المنافسة', 'دخل لاعب أكبر أو أسرع أو أغنى إلى السوق نفسها، فسحب المستخدمين أو أسقط الأسعار إلى مستوى لا تستطيع الشركة مجاراته.', 'ابنِ ميزة يصعب نسخها: شبكة، بيانات حصرية، علاقة توزيع، أو تخصص عميق في شريحة يتجاهلها الكبار.'),
 'no_market': ('لا حاجة في السوق', 'حلّت الشركة مشكلة لا يشعر بها عدد كافٍ من الناس، أو يشعرون بها لكن ليس إلى حد الدفع مقابل حلها.', 'تحدّث مع عشرات العملاء المحتملين قبل كتابة سطر برمجة، وابحث عن ألم يدفعون اليوم لتخفيفه.'),
 'no_pmf': ('لم يتوافق المنتج مع السوق', 'كان هناك سوق، لكن المنتج لم يصبه تماماً: الاستخدام يبدأ ثم يخبو، والنمو يحتاج دفعاً مستمراً بالإعلانات بدل أن ينتشر وحده.', 'راقب الاحتفاظ بالمستخدمين قبل الاستحواذ عليهم، ولا تتوسع قبل أن ترى استخداماً متكرراً طبيعياً.'),
 'cash': ('نفاد التمويل', 'انتهت السيولة قبل الوصول إلى الربحية أو إلى جولة التمويل التالية، وغالباً في توقيت ساءت فيه شهية المستثمرين.', 'احتفظ بمدرج سيولة لا يقل عن 18 شهراً، وابنِ خطة تعمل حتى لو لم تأتِ الجولة القادمة.'),
 'burn': ('حرق السيولة وسوء إدارة الأموال', 'جمعت الشركة أموالاً كبيرة وأنفقتها بسرعة على التوظيف والتسويق والمقرات قبل أن يثبت النموذج نفسه.', 'اربط كل إنفاق كبير بمؤشر واضح، وتذكّر أن المال الوفير يخفي الأخطاء ولا يصلحها.'),
 'scaling': ('توسع أسرع من اللازم', 'انتقلت الشركة إلى مدن أو دول أو منتجات جديدة قبل أن تُحكم نموذجها في سوقها الأولى، فتضاعفت التعقيدات والخسائر معاً.', 'أثبت الربحية في مدينة واحدة أولاً، ثم انسخ الوصفة الناجحة لا الوصفة الأمل.'),
 'legal': ('عقبات قانونية وتنظيمية', 'اصطدم النموذج بقوانين الملكية الفكرية أو تراخيص القطاع أو حماية المستهلك، فجاءت الدعاوى أو الغرامات أو قرارات الإيقاف.', 'اعرف الجهة المنظِّمة لقطاعك من اليوم الأول، وابنِ الامتثال داخل المنتج بدل التعامل معه لاحقاً.'),
 'acquisition': ('لعنة الاستحواذ', 'اشترتها شركة أكبر ثم أهملتها أو دمجتها أو أغلقتها، لأن الهدف كان الفريق أو التقنية لا المنتج نفسه.', 'إن كان البيع خيارك، فاشترط التزامات واضحة للمنتج والعملاء، أو تقبّل أن المنتج قد ينتهي.'),
 'focus': ('تشتت التركيز', 'لاحقت الشركة أفكاراً ومنتجات وشرائح كثيرة في وقت واحد، فلم تتقن أياً منها.', 'اختر عميلاً واحداً ومشكلة واحدة، وقل «لا» لكل ما عداهما حتى تنتصر فيهما.'),
 'product': ('منتج ضعيف أو فشل تقني', 'لم يعمل المنتج كما وُعد، أو كان بطيئاً أو معقداً أو مليئاً بالأعطال، فخسر ثقة المستخدمين.', 'أطلق نسخة صغيرة تعمل بإتقان بدل نسخة كبيرة تعمل نصف عمل.'),
 'management': ('سوء الإدارة وخلافات المؤسسين', 'خلافات بين المؤسسين، أو قيادة غير مستقرة، أو ثقافة داخلية مسمومة أوقفت الشركة من الداخل.', 'اتفقوا كتابياً على الأدوار والحصص وآلية حسم الخلاف قبل أن تكبر الشركة.'),
 'timing': ('توقيت خاطئ', 'جاءت الفكرة قبل أوانها أو بعده: البنية التحتية أو سلوك المستهلك أو ظروف السوق لم تكن جاهزة.', 'اسأل: لماذا الآن؟ وإن كانت إجابتك ضعيفة، فقد تكون الفكرة صحيحة في توقيت خاطئ.'),
 'pivot': ('فشل التحول', 'حاولت الشركة تغيير اتجاهها لإنقاذ نفسها، لكن التحول جاء متأخراً أو في الاتجاه الخطأ.', 'حدّد مؤشرات مسبقة تقول لك متى تتحول، ولا تنتظر حتى ينفد المال.'),
 'marketing': ('تسويق ضعيف', 'كان المنتج جيداً لكن لم يعرف به أحد، أو كانت تكلفة جلب العميل أعلى من قيمته.', 'ابنِ قناة توزيع واحدة فعّالة قبل التوسع في المنتج.'),
 'dependence': ('الاعتماد على طرف واحد', 'اعتمدت الشركة على منصة أو مورد أو شريك واحد، فلما غيّر قواعده انهار كل شيء.', 'لا تجعل وجودك رهينة قرار شركة أخرى، ونوّع قنواتك ومورديك مبكراً.'),
 'fraud': ('احتيال وتضليل', 'قدّمت الشركة وعوداً أو أرقاماً غير حقيقية للمستثمرين أو العملاء، وانهارت حين انكشفت الحقيقة.', 'الشفافية ليست رفاهية؛ والمستثمر الجاد يفحص، والسوق لا يرحم من يكذب.'),
}
VERD = {'strong': ('فرصة قوية', 'green'), 'conditional': ('فرصة مشروطة', 'amber'), 'avoid': ('لا يُنصح', 'red')}
REG = {'ksa': 'السعودية', 'gulf': 'الخليج', 'europe': 'أوروبا'}
REG_FULL = {'ksa': 'المملكة العربية السعودية', 'gulf': 'الإمارات وقطر والكويت والبحرين وعُمان', 'europe': 'أوروبا (ومنها هولندا)'}
CAP = {'low': 'رأس مال منخفض', 'medium': 'رأس مال متوسط', 'high': 'رأس مال مرتفع'}
DIF = {'easy': 'تنفيذ سهل', 'medium': 'صعوبة متوسطة', 'hard': 'تنفيذ صعب'}
OUTC = {'shutdown': 'أُغلقت', 'acquired': 'استُحوذ عليها', 'bankrupt': 'أعلنت إفلاسها', 'pivoted': 'غيّرت مسارها'}
FLAGS = {'United States': 'US', 'India': 'IN', 'United Kingdom': 'GB', 'Denmark': 'DK', 'Australia': 'AU', 'Germany': 'DE',
 'Canada': 'CA', 'Indonesia': 'ID', 'Sweden': 'SE', 'Philippines': 'PH', 'China': 'CN', 'Latvia': 'LV', 'The Netherlands': 'NL',
 'Netherlands': 'NL', 'Spain': 'ES', 'Japan': 'JP', 'Iceland': 'IS', 'Israel': 'IL', 'France': 'FR', 'Hong Kong': 'HK',
 'Mexico': 'MX', 'Belgium': 'BE', 'Singapore': 'SG', 'Ireland': 'IE', 'Switzerland': 'CH', 'Italy': 'IT', 'Brazil': 'BR',
 'Nigeria': 'NG', 'Finland': 'FI', 'Norway': 'NO', 'Austria': 'AT', 'Poland': 'PL', 'Estonia': 'EE', 'Russia': 'RU'}

def flag(c):
    cc = FLAGS.get(c or '')
    return ''.join(chr(0x1F1E6 + ord(x) - 65) for x in cc) if cc else ''

def money(v, short=False):
    if not v: return 'غير معلن'
    if v >= 1e9: n, u = v / 1e9, 'مليار'
    elif v >= 1e6: n, u = v / 1e6, 'مليون'
    elif v >= 1e3: n, u = v / 1e3, 'ألف'
    else: return f'{int(v)} دولار'
    s = f'{n:.2f}'.rstrip('0').rstrip('.') if n < 100 else f'{n:.0f}'
    return f'<span class="num">{s}</span> {u}' + ('' if short else ' دولار')

def years(r):
    a, b = r.get('founded'), r.get('closed')
    if a and b: return f'{a} – {b}'
    return str(a or b or '')

def life(r):
    a, b = r.get('founded'), r.get('closed')
    return (b - a) if a and b and b >= a else None

def verdict(r):
    v = (r.get('clone') or {}).get('verdict')
    s = score(r)
    if v not in VERD: v = 'strong' if s >= 8 else 'conditional' if s >= 5 else 'avoid'
    return v

def score(r):
    try: return int(round(float((r.get('clone') or {}).get('score') or 0)))
    except Exception: return 0

def rscore(r, k):
    try: return int(round(float(((r.get('clone') or {}).get(k) or {}).get('score') or 0)))
    except Exception: return 0

def age(n):
    if n is None: return '—'
    if n == 0: return 'أقل من سنة'
    if n == 1: return 'سنة واحدة'
    if n == 2: return 'سنتان'
    return f'<span class="num">{n}</span> ' + ('سنوات' if n <= 10 else 'سنة')

def vclass(s): return 'strong' if s >= 8 else 'conditional' if s >= 5 else 'avoid'
def ini(r): return (re.sub(r'[^A-Za-z0-9]', '', r['name']) or r['name'])[:1].upper()

# ---------- ترتيب البيانات ----------
D = [r for r in D if r.get('name')]
for r in D:
    if r.get('category') not in CATS: r['category'] = 'software'
    if r.get('cause') not in CAUSES: r['cause'] = 'business_model'
D.sort(key=lambda r: r['name'].lower())
BY = {r['id']: r for r in D}

ICON = {
 'story': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 19.5V5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2.5Z"/><path d="M8 7h7M8 11h5"/></svg>',
 'why': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 9v4M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/></svg>',
 'lesson': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.3 1 2.1V17h6v-.2c0-.8.4-1.6 1-2.1A7 7 0 0 0 12 2Z"/></svg>',
 'sprout': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22V11"/><path d="M12 11C12 7 9 4 4 4c0 5 3 7 8 7Z"/><path d="M12 13c0-4 3-7 8-7 0 5-3 7-8 7Z"/></svg>',
 'search': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
}
LOGO = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M7 29V13a9 9 0 0 1 18 0v16Z" fill="#fff" stroke="#1C1B18" stroke-width="2"/><path d="M3 29h26" stroke="#1C1B18" stroke-width="2" stroke-linecap="round"/><path d="M16 25v-7" stroke="#0D7657" stroke-width="2" stroke-linecap="round"/><path d="M16 19c0-3-2-5-5-5 0 3 2 5 5 5Zm0 1c0-3 2-5 5-5 0 3-2 5-5 5Z" fill="#0D7657"/></svg>'

NAV = [('', 'الرئيسية'), ('cemetery/', 'المقبرة'), ('opportunities/', 'فرص الاستنساخ'), ('causes/', 'أسباب الوفاة'), ('about/', 'عن المشروع')]

def page(path, title, desc, body, active=''):
    depth = path.count('/')
    root = '../' * depth
    nav = ''.join(f'<a href="{root}{h}" class="{"on" if h == active else ""}">{t}</a>' for h, t in NAV)
    full_title = f'{title} | أطلال' if title != 'أطلال' else 'أطلال — مقبرة الشركات الناشئة وفرص إحيائها'
    url = BASE + path.replace('index.html', '')
    doc = f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{e(url)}">
<meta property="og:locale" content="ar_AR">
<meta name="theme-color" content="#F7F5F0">
<link rel="canonical" href="{e(url)}">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@300;400;500;600;700&family=Inter:wght@500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/style.css?v={UPDATED}">
</head>
<body>
<header class="top"><div class="wrap">
<a class="brand" href="{root}" aria-label="أطلال — الرئيسية">{LOGO}<span>أطلال<small>مقبرة الشركات الناشئة</small></span></a>
<nav class="nav" id="nav">{nav}</nav>
<button class="menu-btn" aria-label="القائمة" aria-controls="nav" aria-expanded="false"><span></span><span></span><span></span></button>
</div></header>
<main>
{body.replace("{{root}}", root)}
</main>
<footer class="foot"><div class="wrap">
<div><a class="brand" href="{root}">{LOGO}<span>أطلال<small>مقبرة الشركات الناشئة</small></span></a>
<p>دليل عربي لـ {len(D)} شركة ناشئة فشلت: لماذا ماتت، وماذا نتعلم منها، وهل يمكن إحياء فكرتها اليوم في السعودية والخليج وأوروبا.</p></div>
<div><h4>تصفّح</h4>{''.join(f'<a href="{root}{h}">{t}</a>' for h, t in NAV)}</div>
<div><h4>المصادر</h4><a href="https://www.failory.com/cemetery" target="_blank" rel="noopener">Failory Cemetery</a><a href="https://startupgraveyard.io/" target="_blank" rel="noopener">Startup Graveyard (.io)</a><a href="https://www.startupgraveyard.co/" target="_blank" rel="noopener">Startup Graveyard (.co)</a><p>آخر تحديث: <span class="num">{UPDATED}</span></p></div>
</div></footer>
<script src="{root}assets/app.js?v={UPDATED}" defer></script>
</body>
</html>'''
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(doc)

def card(r):
    s = score(r); v = verdict(r); cl = r.get('clone') or {}
    q = ' '.join([r['name'], r.get('name_ar', ''), r.get('tagline_ar', ''), CATS[r['category']], r.get('country_ar') or '', CAUSES[r['cause']][0], ' '.join(r.get('founders') or [])])
    lf = life(r)
    return f'''<a class="s-card" href="{{{{root}}}}c/{e(r['id'])}/" data-q="{e(q)}" data-name="{e(r['name'].lower())}" data-cat="{e(r['category'])}" data-cause="{e(r['cause'])}" data-country="{e(r.get('country_ar') or '')}" data-verdict="{v}" data-score="{s}" data-funding="{r.get('funding_usd') or 0}" data-closed="{r.get('closed') or 0}" data-life="{lf or 0}" data-ksa="{rscore(r,'ksa')}" data-gulf="{rscore(r,'gulf')}" data-europe="{rscore(r,'europe')}">
<div class="hd"><div class="ini" aria-hidden="true">{e(ini(r))}</div><div><div class="nm">{e(r['name'])}</div><div class="ar">{e(r.get('name_ar',''))}</div></div></div>
<div class="tg">{e(r.get('tagline_ar',''))}</div>
<div class="meta"><span class="chip">{e(CATS[r['category']])}</span>{f'<span class="chip line">{flag(r.get("country"))} {e(r.get("country_ar"))}</span>' if r.get('country_ar') else ''}<span class="chip red">{e(CAUSES[r['cause']][0])}</span></div>
<div class="ft"><span class="num">{e(years(r))}</span><span class="score {v}" title="قابلية الاستنساخ"><b>{s}</b>{VERD[v][0]}</span></div>
</a>'''

def bars(items, total, link=None):
    mx = max(c for _, _, c in items) or 1
    rows = []
    for key, label, c in items:
        pct = round(c / total * 100)
        tag = 'a' if link else 'div'
        href = f' href="{link(key)}"' if link else ''
        rows.append(f'<{tag} class="bar-row"{href} data-tip="{e(label)}: {c} شركة ({pct}٪ من المجموع)"><span class="lb">{e(label)}</span><span class="tr"><span class="fl" style="display:block;width:{c / mx * 100:.1f}%"></span></span><span class="vl">{c}</span></{tag}>')
    return '<div class="bars" role="list">' + ''.join(rows) + '</div>'

# ---------- الرئيسية ----------
def home():
    total_f = sum(r.get('funding_usd') or 0 for r in D)
    countries = len({r.get('country') for r in D if r.get('country')})
    lives = [life(r) for r in D if life(r) is not None]
    avg = sum(lives) / len(lives) if lives else 0
    strong = sum(1 for r in D if verdict(r) == 'strong')
    famous = [i for i in ['wework', 'quibi', 'vine', 'theranos', 'juicero', 'homejoy', 'myspace', 'pebble'] if i in BY][:5]
    pos = [(2, 210, 92), (21, 260, 104), (41, 300, 118), (62, 245, 100), (81, 200, 88)]
    stones = ''
    for (x, h, w), i in zip(pos, famous):
        r = BY[i]
        stones += f'<a class="stone-t" href="c/{i}/" style="right:{x - 1}%;height:{h}px;width:{w + 24}px"><span class="rip">R.I.P</span><b>{e(r["name"])}</b><span>{e(years(r))}</span><i>{e(CAUSES[r["cause"]][0])}</i></a>'
    yard = f'<div class="yard" aria-hidden="false">{stones}<div class="ground"></div></div>'

    tabs, panels = '', ''
    for n, (k, lbl) in enumerate(REG.items()):
        top = sorted(D, key=lambda r: (-rscore(r, k), -score(r), r['name']))[:6]
        tabs += f'<button role="tab" id="t-{k}" aria-controls="p-{k}" aria-selected="{"true" if n == 0 else "false"}" data-key="{k}">{lbl}</button>'
        panels += f'<div role="tabpanel" id="p-{k}" aria-labelledby="t-{k}" {"" if n == 0 else "hidden"}><div class="grid">' + ''.join(opp_card(r, k) for r in top) + '</div></div>'

    cc = Counter(r['cause'] for r in D)
    cause_items = [(k, CAUSES[k][0], c) for k, c in cc.most_common(10)]
    cat = Counter(r['category'] for r in D)
    cats = ''.join(f'<a class="cat" href="cemetery/?cat={k}"><span>{CATS[k]}</span><span class="num">{c}</span></a>' for k, c in cat.most_common())
    rich = sorted([r for r in D if r.get('funding_usd')], key=lambda r: -r['funding_usd'])[:8]
    fun = ''.join(f'<a class="fun" href="c/{r["id"]}/"><div class="rip">R.I.P</div><b>{e(r["name"])}</b><div class="y">{e(years(r))}</div><div class="m">{money(r["funding_usd"], True)}<small>تمويل تبخّر بالدولار</small></div></a>' for r in rich)

    body = f'''
<section class="hero"><div class="wrap">
<div>
<span class="eyebrow">{ICON['sprout'].replace('<svg', '<svg width="15" height="15"')} دليل عربي شامل</span>
<h1 style="margin-top:18px">{len(D)} شركة ناشئة ماتت…<br><em>وبعضها يستحق الحياة من جديد</em></h1>
<p class="lead">نروي قصة كل شركة: ماذا بَنَت، وكم جمعت، ولماذا سقطت. ثم نسأل السؤال الذي يهمّك: هل تنجح فكرتها اليوم في <b>السعودية</b> أو <b>الخليج</b> أو <b>أوروبا</b>؟ ولكل شركة تقييم استنساخ من 10 وخطة إحياء.</p>
<div class="hero-actions"><a class="btn primary" href="opportunities/">أفضل فرص الاستنساخ</a><a class="btn ghost" href="cemetery/">تجوّل في المقبرة</a></div>
</div>
{yard}
</div></section>

<div class="wrap"><div class="stats">
<div class="stat"><span class="v">{len(D)}</span><div class="l">شركة موثّقة</div></div>
<div class="stat"><span class="v">{total_f / 1e9:.1f}</span><div class="l">مليار دولار تمويل تبخّر</div></div>
<div class="stat"><span class="v">{countries}</span><div class="l">دولة</div></div>
<div class="stat"><span class="v">{avg:.1f}</span><div class="l">سنة متوسط عمر الشركة</div></div>
<div class="stat"><span class="v">{strong}</span><div class="l">فرصة استنساخ قوية</div></div>
</div></div>

<section><div class="wrap">
<div class="sec-head"><div><h2>أفضل الأفكار القابلة للاستنساخ</h2><p>مرتّبة حسب تقييمنا لكل سوق. التقييم رأي تحريري يوازن حجم الحاجة والمنافسة المحلية والتنظيم وسبب الفشل الأصلي.</p></div>
<div class="tabs" data-tabs role="tablist" aria-label="اختر السوق">{tabs}</div></div>
{panels}
<p style="margin-top:22px"><a class="link-more" href="opportunities/">القائمة الكاملة لفرص الاستنساخ ←</a></p>
</div></section>

<section style="background:var(--paper);border-block:1px solid var(--line)"><div class="wrap">
<div class="sec-head"><div><h2>لماذا تموت الشركات الناشئة؟</h2><p>السبب الرئيسي للوفاة في {len(D)} شركة. مرّر المؤشر على أي عمود لترى النسبة، واضغط لتقرأ الشرح والشركات.</p></div><a class="link-more" href="causes/">كل الأسباب ←</a></div>
{bars(cause_items, len(D), lambda k: f'causes/#{k}')}
</div></section>

<section><div class="wrap">
<div class="sec-head"><div><h2>أغلى الجنازات</h2><p>الشركات التي جمعت أكبر قدر من التمويل قبل أن تُغلق أبوابها.</p></div></div>
<div class="funerals">{fun}</div>
</div></section>

<section style="padding-top:0"><div class="wrap">
<div class="sec-head"><div><h2>تصفّح حسب القطاع</h2></div><a class="link-more" href="cemetery/">كل الشركات ←</a></div>
<div class="cats">{cats}</div>
</div></section>'''
    page('index.html', 'أطلال', f'دليل عربي لـ {len(D)} شركة ناشئة فشلت: أسباب الوفاة، الدروس، وتقييم قابلية استنساخ كل فكرة في السعودية والخليج وأوروبا.', body, '')

def opp_card(r, k):
    s = rscore(r, k); cl = r.get('clone') or {}
    note = (cl.get(k) or {}).get('note', '')
    return f'''<a class="s-card" href="{{{{root}}}}c/{e(r['id'])}/">
<div class="hd"><div class="ini" aria-hidden="true">{e(ini(r))}</div><div><div class="nm">{e(r['name'])}</div><div class="ar">{e(r.get('name_ar',''))} · {e(CATS[r['category']])}</div></div></div>
<div class="tg">{e(note)}</div>
<div class="ft"><span>{e(CAP.get(cl.get('capital'), ''))}</span><span class="score {vclass(s)}"><b>{s}</b>في {REG[k]}</span></div>
</a>'''

# ---------- المقبرة ----------
def cemetery():
    cat = Counter(r['category'] for r in D); cc = Counter(r['cause'] for r in D)
    co = Counter(r.get('country_ar') for r in D if r.get('country_ar'))
    opt = lambda items: ''.join(f'<option value="{e(k)}">{e(l)} ({c})</option>' for k, l, c in items)
    body = f'''
<div class="wrap p-head"><span class="eyebrow stone">المقبرة</span><h1>كل الشركات</h1><p class="lead">{len(D)} شركة ناشئة، لكل واحدة قصتها وأسباب وفاتها وتقييم لإمكانية إحيائها. ابحث بالاسم العربي أو الإنجليزي أو المجال.</p></div>
<div class="filters"><div class="wrap"><div class="frow">
<label class="search"><span class="sr">ابحث</span>{ICON['search']}<input id="q" type="search" placeholder="ابحث: توصيل، Vine، سيارات، موسيقى…" autocomplete="off"></label>
<select data-f="cat" aria-label="القطاع"><option value="">كل القطاعات</option>{opt([(k, CATS[k], c) for k, c in cat.most_common()])}</select>
<select data-f="cause" aria-label="سبب الوفاة"><option value="">كل أسباب الوفاة</option>{opt([(k, CAUSES[k][0], c) for k, c in cc.most_common()])}</select>
<select data-f="country" aria-label="الدولة"><option value="">كل الدول</option>{opt([(k, k, c) for k, c in co.most_common()])}</select>
<select data-f="verdict" aria-label="الحكم"><option value="">كل الأحكام</option>{''.join(f'<option value="{k}">{v[0]}</option>' for k, v in VERD.items())}</select>
<select data-f="region" aria-label="قوية في سوق"><option value="">فرصة قوية في…</option>{''.join(f'<option value="{k}">{v}</option>' for k, v in REG.items())}</select>
<select id="sort" aria-label="الترتيب"><option value="score">الأعلى قابلية للاستنساخ</option><option value="funding">الأكبر تمويلاً</option><option value="closed">الأحدث إغلاقاً</option><option value="life">الأطول عمراً</option><option value="ksa">الأنسب للسعودية</option><option value="gulf">الأنسب للخليج</option><option value="europe">الأنسب لأوروبا</option><option value="name">أبجدياً</option></select>
<button class="reset" id="reset" type="button">مسح الفلاتر</button>
</div></div></div>
<div class="wrap" style="padding-bottom:40px">
<p class="fcount" aria-live="polite">عدد النتائج: <b id="cnt">{len(D)}</b></p>
<div class="grid" id="grid">{''.join(card(r) for r in sorted(D, key=lambda r: (-score(r), r['name'].lower())))}</div>
<div class="empty" id="empty" hidden>لا توجد شركات تطابق بحثك. جرّب كلمة أخرى أو امسح الفلاتر.</div>
</div>'''
    page('cemetery/index.html', 'المقبرة: كل الشركات', f'تصفّح {len(D)} شركة ناشئة فاشلة مع البحث والفلترة حسب القطاع وسبب الوفاة والدولة وقابلية الاستنساخ.', body, 'cemetery/')

# ---------- فرص الاستنساخ ----------
def opportunities():
    tabs, panels = '', ''
    for n, (k, lbl) in enumerate(REG.items()):
        lst = sorted([r for r in D if rscore(r, k) >= 5], key=lambda r: (-rscore(r, k), -score(r), r['name']))
        items = ''
        for i, r in enumerate(lst, 1):
            cl = r.get('clone') or {}; s = rscore(r, k)
            items += f'''<article class="opp" data-cap="{e(cl.get('capital',''))}" data-dif="{e(cl.get('difficulty',''))}">
<div class="rk num">{i}</div>
<div><h3><a href="../c/{e(r['id'])}/" class="lat">{e(r['name'])}</a><small>{e(r.get('name_ar',''))} · {e(CATS[r['category']])} · ماتت بسبب: {e(CAUSES[r['cause']][0])}</small></h3>
<p>{e((cl.get(k) or {}).get('note',''))}</p>
<div class="idea"><b>كيف تُبنى اليوم:</b> {e(cl.get('rebuild_ar',''))}</div></div>
<div class="side"><div class="meter {vclass(s)}"><span class="trk"><i style="width:{s * 10}%"></i></span><span class="n num">{s}<small>/10</small></span></div>
<div class="kv"><span class="chip">{e(CAP.get(cl.get('capital'), ''))}</span><span class="chip">{e(DIF.get(cl.get('difficulty'), ''))}</span></div>
<a class="link-more" href="../c/{e(r['id'])}/">التحليل الكامل ←</a></div>
</article>'''
        tabs += f'<button role="tab" id="t-{k}" aria-controls="p-{k}" aria-selected="{"true" if n == 0 else "false"}" data-key="{k}">{lbl} <span class="num" style="opacity:.6">({len(lst)})</span></button>'
        panels += f'<div role="tabpanel" id="p-{k}" aria-labelledby="t-{k}" {"" if n == 0 else "hidden"}><p class="muted" style="margin:0 0 16px">{REG_FULL[k]}: {len(lst)} فكرة بتقييم 5 فأكثر، مرتبة من الأعلى.</p><div class="opp-list">{items}</div></div>'
    body = f'''
<div class="wrap p-head"><span class="eyebrow">{ICON['sprout'].replace('<svg', '<svg width="15" height="15"')} فرص الاستنساخ</span><h1>أفكار ماتت هناك… وقد تعيش هنا</h1>
<p class="lead">لكل سوق ترتيبه الخاص: ما يصلح في الرياض قد لا يصلح في أمستردام. اخترنا الأفكار التي حصلت على 5 من 10 فأكثر، مع طريقة بنائها اليوم بشكل يتجنب سبب موتها الأصلي.</p></div>
<div class="wrap" style="padding-bottom:40px">
<div class="frow" style="justify-content:space-between;margin-bottom:22px">
<div class="tabs" data-tabs data-hash="1" role="tablist" aria-label="اختر السوق">{tabs}</div>
<div class="frow"><select data-capf="cap" aria-label="رأس المال"><option value="">كل أحجام رأس المال</option>{''.join(f'<option value="{k}">{v}</option>' for k, v in CAP.items())}</select>
<select data-capf="dif" aria-label="الصعوبة"><option value="">كل مستويات الصعوبة</option>{''.join(f'<option value="{k}">{v}</option>' for k, v in DIF.items())}</select>
<a class="btn ghost" href="../data/atlal-opportunities.csv" download style="padding:9px 16px;font-size:14.5px">تحميل الجدول (Excel)</a></div>
</div>
{panels}
<p class="note" style="margin-top:28px">التقييمات تحليل تحريري لمساعدتك على الفرز الأولي، وليست دراسة جدوى ولا نصيحة استثمارية. قبل أي خطوة: تحقّق من التراخيص والمنافسين الحاليين وحجم السوق الفعلي.</p>
</div>'''
    page('opportunities/index.html', 'فرص الاستنساخ في السعودية والخليج وأوروبا', 'أفكار شركات ناشئة فشلت ويمكن إعادة بنائها اليوم في السعودية والخليج وأوروبا، مرتبة حسب التقييم مع خطة الإحياء.', body, 'opportunities/')

# ---------- أسباب الوفاة ----------
def causes():
    cc = Counter(r['cause'] for r in D)
    members = defaultdict(list)
    for r in D: members[r['cause']].append(r)
    blocks = ''
    for k, c in cc.most_common():
        lbl, desc, tip = CAUSES[k]
        names = ''.join(f'<a href="../c/{e(r["id"])}/">{e(r["name"])}</a>' for r in sorted(members[k], key=lambda r: -(r.get('funding_usd') or 0)))
        blocks += f'''<article class="cause" id="{k}"><div><div class="ct num">{c}<small> شركة · {round(c / len(D) * 100)}٪</small></div><h3>{e(lbl)}</h3></div>
<div><p>{e(desc)}</p><div class="tip-box"><b>كيف تتجنبه:</b> {e(tip)}</div><div class="names" style="margin-top:16px">{names}</div></div></article>'''
    body = f'''
<div class="wrap p-head"><span class="eyebrow stone">أسباب الوفاة</span><h1>كيف تموت الشركات الناشئة؟</h1><p class="lead">صنّفنا كل شركة حسب السبب الرئيسي لوفاتها. أغلب الشركات ماتت لأكثر من سبب، لكن هناك دائماً سبب حاسم.</p></div>
<div class="wrap"><div class="card" style="padding:26px 28px;margin-bottom:28px">{bars([(k, CAUSES[k][0], c) for k, c in cc.most_common()], len(D), lambda k: f'#{k}')}</div>
{blocks}</div>'''
    page('causes/index.html', 'أسباب وفاة الشركات الناشئة', 'تصنيف أسباب فشل الشركات الناشئة مع الشرح وطريقة التجنب وأمثلة لكل سبب.', body, 'causes/')

# ---------- صفحة الشركة ----------
def company(r, prev, nxt):
    cl = r.get('clone') or {}; s = score(r); v = verdict(r)
    best = cl.get('best_region') if cl.get('best_region') in REG else max(REG, key=lambda k: rscore(r, k))
    color = {'strong': 'var(--green)', 'conditional': 'var(--amber)', 'avoid': 'var(--red)'}[v]
    story = ''.join(f'<p>{e(p)}</p>' for p in (r.get('story_ar') or '').split('\n') if p.strip())
    li = lambda xs: ''.join(f'<li>{e(x)}</li>' for x in (xs or []))
    regs = ''
    for k, lbl in REG.items():
        rs = rscore(r, k)
        regs += f'<div class="reg {vclass(rs)}{" best" if k == best and s >= 5 else ""}"><div class="t"><span>{lbl} {"<span class=best-tag>الأنسب</span>" if k == best and s >= 5 else ""}</span><span class="num">{rs}<small>/10</small></span></div><div class="trk"><i style="width:{rs * 10}%"></i></div><p>{e((cl.get(k) or {}).get("note", ""))}</p></div>'
    extra = ''.join(f'<span class="chip red">{e(CAUSES[c][0])}</span>' for c in (r.get('causes_extra') or []) if c in CAUSES and c != r['cause'])
    founders = '، '.join(f'<span class="lat">{e(f)}</span>' for f in (r.get('founders') or []))
    lf = life(r)
    loc = ' · '.join(x for x in [e(r.get('city') or ''), f'{flag(r.get("country"))} {e(r.get("country_ar") or "")}'.strip()] if x)
    facts = [('سنة التأسيس', f'<span class="num">{r["founded"]}</span>' if r.get('founded') else 'غير معروف'),
             ('سنة الإغلاق', f'<span class="num">{r["closed"]}</span>' if r.get('closed') else 'غير معروف'),
             ('العمر', age(lf)),
             ('إجمالي التمويل', money(r.get('funding_usd')) if r.get('funding_usd') else e(r.get('funding_label') or 'غير معلن')),
             ('المقر', loc or '—'), ('المؤسسون', founders or '—'), ('الموظفون', f'<span class="num">{e(r["employees"])}</span>' if r.get('employees') else '—'),
             ('المصير', e(OUTC.get(r.get('outcome'), 'أُغلقت'))), ('سبب الوفاة', e(CAUSES[r['cause']][0]))]
    facts_html = ''.join(f'<div class="r"><dt>{a}</dt><dd>{b}</dd></div>' for a, b in facts)
    srcs = ''.join(f'<a href="{e(u)}" target="_blank" rel="noopener nofollow">{e(re.sub(r"^https?://(www\.)?", "", u).rstrip("/"))}</a>' for u in r.get('sources') or [])
    rel = [x for x in D if x['category'] == r['category'] and x['id'] != r['id']]
    rel = sorted(rel, key=lambda x: -score(x))[:4]
    share = 'https://wa.me/?text=' + quote(r["name"] + " — " + (r.get("tagline_ar") or "") + " " + BASE + "c/" + r["id"] + "/")
    body = f'''
<div class="wrap">
<div class="crumbs"><a href="../../">الرئيسية</a> / <a href="../../cemetery/">المقبرة</a> / <a href="../../cemetery/?cat={r['category']}">{e(CATS[r['category']])}</a> / <span class="lat">{e(r['name'])}</span></div>
<header class="c-head">
<div class="tomb" aria-hidden="true"><span class="rip">R.I.P</span><span class="ini">{e(ini(r))}</span><span class="y">{e(years(r))}</span></div>
<div><h1>{e(r['name'])}</h1><div class="ar">{e(r.get('name_ar',''))}</div><p class="tg">{e(r.get('tagline_ar',''))}</p>
<div class="meta"><a class="chip" href="../../cemetery/?cat={r['category']}">{e(CATS[r['category']])}</a>{f'<span class="chip line">{flag(r.get("country"))} {e(r.get("country_ar"))}</span>' if r.get('country_ar') else ''}{f'<span class="chip line num">{e(years(r))}</span>' if years(r) else ''}<a class="chip red" href="../../causes/#{r['cause']}">{e(CAUSES[r['cause']][0])}</a>{extra}</div></div>
<div class="ring" style="--p:{s * 10};--c:{color}" role="img" aria-label="قابلية الاستنساخ {s} من 10"><div><b class="num">{s}<small>/10</small></b><span>{VERD[v][0]}</span></div></div>
</header>
<div class="c-body">
<div class="c-main">
<section class="block"><h2><span class="ic">{ICON['story']}</span>القصة</h2>{story}</section>
<section class="block"><h2><span class="ic" style="color:var(--red);background:var(--red-soft)">{ICON['why']}</span>لماذا ماتت؟</h2><ul class="list">{li(r.get('why_failed_ar'))}</ul></section>
<section class="block"><h2><span class="ic" style="color:var(--amber);background:var(--amber-soft)">{ICON['lesson']}</span>دروس للمؤسس</h2><ul class="list ok">{li(r.get('lessons_ar'))}</ul></section>
<section class="block revive" id="clone"><h2><span class="ic">{ICON['sprout']}</span>هل يمكن استنساخها اليوم؟</h2>
<div class="facts3"><div><small>الحكم العام</small><b style="color:{color}">{VERD[v][0]} · <span class="num">{s}/10</span></b></div><div><small>رأس المال</small><b>{e(CAP.get(cl.get('capital'), '—'))}</b></div><div><small>التنفيذ</small><b>{e(DIF.get(cl.get('difficulty'), '—'))}</b></div></div>
<div class="regions">{regs}</div>
<div class="idea-box"><b>كيف تُبنى الفكرة اليوم</b>{e(cl.get('rebuild_ar',''))}</div>
<p><b>نموذج الإيراد المقترح:</b> {e(cl.get('model_ar',''))}</p>
<h3 style="margin:18px 0 10px;font-size:17px">مخاطر ومتطلبات</h3><ul class="list warn">{li(cl.get('risks_ar'))}</ul>
</section>
<nav class="pn" aria-label="شركات أخرى"><a href="../{prev['id']}/"><small>→ السابقة</small><b>{e(prev['name'])}</b></a><a href="../{nxt['id']}/"><small>التالية ←</small><b>{e(nxt['name'])}</b></a></nav>
</div>
<aside class="c-side">
<div class="card facts"><dl>{facts_html}</dl></div>
<a class="btn green" href="{share}" target="_blank" rel="noopener" style="justify-content:center">شارك عبر واتساب</a>
<div class="card src"><h3>المصادر</h3>{srcs}<p>النص العربي مكتوب من جديد اعتماداً على الحقائق الواردة في هذه المصادر، وتحليل الاستنساخ رأي تحريري خاص بأطلال.</p></div>
</aside>
</div>
{f'<section style="padding:0 0 64px"><h2 style="font-size:24px;margin-bottom:18px">من القطاع نفسه</h2><div class="grid">{"".join(card(x) for x in rel)}</div></section>' if rel else ''}
</div>'''
    desc = f'{r["name"]}: {r.get("tagline_ar","")} — لماذا فشلت، الدروس، وهل يمكن استنساخها في السعودية والخليج وأوروبا (التقييم {s}/10).'
    page(f'c/{r["id"]}/index.html', f'{r["name"]} — لماذا فشلت؟', desc, body, 'cemetery/')

# ---------- عن المشروع ----------
def about():
    body = f'''
<div class="wrap p-head"><span class="eyebrow stone">عن المشروع</span><h1>لماذا «أطلال»؟</h1></div>
<div class="wrap prose" style="padding-bottom:40px">
<p class="lead">الوقوف على الأطلال تقليد عربي قديم: يتأمل الشاعر ما بقي من الديار ليفهم ما كان. هنا نقف على أطلال {len(D)} شركة ناشئة، لا للرثاء، بل لنستخرج منها فرصاً لرواد الأعمال في السعودية والخليج وأوروبا.</p>
<h2>ماذا ستجد هنا؟</h2>
<ul><li><b>القصة:</b> ماذا بنت الشركة، وكيف كبرت، وكيف انتهت.</li><li><b>أسباب الوفاة:</b> السبب الحاسم وأسباب مساعدة، مصنفة في {len(CAUSES)} نوعاً.</li><li><b>الدروس:</b> نصائح عملية لمؤسس يبني اليوم.</li><li><b>تحليل الاستنساخ:</b> تقييم من 10 لكل سوق (السعودية، الخليج، أوروبا)، مع طريقة إعادة البناء ونموذج الإيراد ورأس المال المطلوب والمخاطر.</li></ul>
<h2>كيف نقيّم قابلية الاستنساخ؟</h2>
<p>نسأل لكل شركة: هل كان سبب موتها خاصاً بها أو بتوقيتها، أم أنه خلل بنيوي في الفكرة نفسها؟ هل الحاجة موجودة في السوق المستهدفة؟ هل يسيطر عليها لاعب محلي قوي؟ ما متطلبات التنظيم؟ وهل تغيّرت الظروف (الذكاء الاصطناعي، الدفع الرقمي، رؤية 2030…) بما يجعل الفكرة أسهل اليوم؟</p>
<div class="scale"><div style="background:var(--green-soft);color:var(--green-ink)"><b>8 – 10 · فرصة قوية</b><br>سبب الفشل لا ينطبق، والحاجة قائمة، والسوق غير مخدومة جيداً.</div><div style="background:var(--amber-soft);color:var(--amber)"><b>5 – 7 · فرصة مشروطة</b><br>تنجح بزاوية مختلفة أو شريحة متخصصة أو شريك محلي.</div><div style="background:var(--red-soft);color:var(--red)"><b>1 – 4 · لا يُنصح</b><br>الخلل بنيوي، أو العمالقة يملكون السوق، أو المخاطر أكبر من العائد.</div></div>
<h2>المصادر</h2>
<p>جمعنا الحقائق (الأسماء، السنوات، التمويل، المؤسسين، أسباب الإغلاق) من ثلاث قواعد بيانات إنجليزية معروفة، ونشكر القائمين عليها:</p>
<ul><li><a href="https://www.failory.com/cemetery" target="_blank" rel="noopener">Failory — Startup Cemetery</a></li><li><a href="https://startupgraveyard.io/" target="_blank" rel="noopener">Startup Graveyard (startupgraveyard.io)</a></li><li><a href="https://www.startupgraveyard.co/" target="_blank" rel="noopener">Startup Graveyard (startupgraveyard.co)</a></li></ul>
<p>كل النصوص العربية في الموقع مكتوبة من جديد ولم تُترجم حرفياً، وتحليل الاستنساخ والتقييمات رأي تحريري خاص بأطلال. لكل شركة رابط مصادرها في صفحتها.</p>
<h2>تنبيه</h2>
<p class="note">المحتوى للتعلم والإلهام والفرز الأولي للأفكار، وليس دراسة جدوى ولا نصيحة استثمارية أو قانونية. الأرقام كما وردت في المصادر وقد تختلف عن مصادر أخرى. قبل البدء بأي مشروع: تحقّق من التراخيص المطلوبة والمنافسين الحاليين وحجم السوق الفعلي.</p>
<h2>البيانات</h2>
<p>يمكنك تحميل <a href="../data/atlal-opportunities.csv" download>جدول فرص الاستنساخ (CSV يفتح في Excel)</a> أو <a href="../data/startups.json">قاعدة البيانات الكاملة (JSON)</a>.</p>
</div>'''
    page('about/index.html', 'عن المشروع والمنهجية', 'عن أطلال: المصادر، ومنهجية تقييم قابلية استنساخ الشركات الناشئة الفاشلة.', body, 'about/')

# ---------- التنفيذ ----------
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(os.path.join(OUT, 'assets')); os.makedirs(os.path.join(OUT, 'data'))
for f in ('style.css', 'app.js'): shutil.copy(os.path.join(ROOT, 'src', f), os.path.join(OUT, 'assets', f))
open(os.path.join(OUT, 'favicon.svg'), 'w').write(LOGO.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" '))
open(os.path.join(OUT, '.nojekyll'), 'w').write('')
home(); cemetery(); opportunities(); causes(); about()
for i, r in enumerate(D): company(r, D[i - 1], D[(i + 1) % len(D)])
page('404.html', 'الصفحة غير موجودة', 'الصفحة غير موجودة', '<div class="wrap p-head" style="text-align:center;padding:100px 0"><h1>هذه الصفحة دُفنت أيضاً</h1><p class="lead" style="margin:16px auto 28px">الرابط غير صحيح أو نُقل.</p><a class="btn primary" href="/atlal/">العودة للرئيسية</a></div>')
# البيانات المفتوحة
json.dump(D, open(os.path.join(OUT, 'data', 'startups.json'), 'w'), ensure_ascii=False)
with open(os.path.join(OUT, 'data', 'atlal-opportunities.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['الشركة', 'الاسم بالعربي', 'القطاع', 'الدولة', 'التأسيس', 'الإغلاق', 'التمويل بالدولار', 'سبب الوفاة', 'التقييم العام', 'الحكم', 'السعودية', 'الخليج', 'أوروبا', 'الأنسب', 'رأس المال', 'الصعوبة', 'كيف تُبنى اليوم', 'نموذج الإيراد', 'الرابط'])
    for r in sorted(D, key=lambda r: -score(r)):
        cl = r.get('clone') or {}
        w.writerow([r['name'], r.get('name_ar'), CATS[r['category']], r.get('country_ar'), r.get('founded'), r.get('closed'), r.get('funding_usd'), CAUSES[r['cause']][0], score(r), VERD[verdict(r)][0], rscore(r, 'ksa'), rscore(r, 'gulf'), rscore(r, 'europe'), REG.get(cl.get('best_region'), ''), CAP.get(cl.get('capital'), ''), DIF.get(cl.get('difficulty'), ''), cl.get('rebuild_ar'), cl.get('model_ar'), BASE + 'c/' + r['id'] + '/'])
urls = ['', 'cemetery/', 'opportunities/', 'causes/', 'about/'] + [f'c/{r["id"]}/' for r in D]
open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{BASE}{u}</loc><lastmod>{UPDATED}</lastmod></url>' for u in urls) + '</urlset>')
open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
print('built', len(D), 'companies →', OUT)
