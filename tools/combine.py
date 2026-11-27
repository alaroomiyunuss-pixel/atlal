"""يدمج مخرجات الكتابة (out_*.json) مع الحقائق المستخرجة (merged.json) في data/startups.json"""
import json, glob, re, sys, os

facts_dir, out_path = sys.argv[1], sys.argv[2]
merged = {m['id']: m for m in json.load(open(os.path.join(facts_dir, 'merged.json')))}
rows = []
for f in sorted(glob.glob(os.path.join(facts_dir, 'out_[0-9].json'))):
    rows += json.load(open(f))

def money(s):
    if not s: return None
    m = re.search(r'\$?\s*([\d.,]+)\s*([KMB])?', s.replace(',', ''), re.I)
    if not m: return None
    v = float(m.group(1)); u = (m.group(2) or '').upper()
    return int(v * {'K': 1e3, 'M': 1e6, 'B': 1e9}.get(u, 1))

def year(s):
    m = re.search(r'(19|20)\d\d', str(s or ''))
    return int(m.group(0)) if m else None

out, seen = [], set()
for r in rows:
    i = r['id']
    if i in seen or i not in merged: continue
    seen.add(i)
    m = merged[i]; fa = m.get('facts', {})
    r['sources'] = m['sources']
    # الحقائق المهيكلة من المصدر لها الأولوية عند غياب قيمة الكاتب
    # القيمة null من الكاتب مقصودة (تصحيح لخطأ في المصدر)، فلا نعيد ملأها إلا إن غاب المفتاح كلياً
    if 'founded' not in r: r['founded'] = year(fa.get('started'))
    if 'closed' not in r: r['closed'] = year(fa.get('closed'))
    if 'funding_usd' not in r: r['funding_usd'] = money(fa.get('funding'))
    if 'employees' not in r: r['employees'] = fa.get('employees')
    if 'founders' not in r and fa.get('founders'):
        r['founders'] = [x.strip() for x in re.split(r',| and ', fa['founders']) if x.strip()]
    if 'country' not in r and fa.get('country'): r['country'] = fa['country']
    out.append(r)

missing = [k for k in merged if k not in seen]
json.dump(out, open(out_path, 'w'), ensure_ascii=False, indent=1)
print('combined', len(out), 'missing', missing)
