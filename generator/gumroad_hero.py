"""Gumroad page-first hero: big, readable real screenshot + one clear promise.
Usage: python3 generator/gumroad_hero.py budget  -> covers/gumroad-hero/budget.jpg (2400x1350)
Only real screenshots from shots/. No invented numbers or badges."""
import base64, os, subprocess, sys, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONTS = os.path.join(HERE, 'remotion', 'public')
CHROME = next(p for p in ['/opt/pw-browsers/chromium-1194/chrome-linux/chrome',
                          '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'] if os.path.exists(p))

SPECS = {
    'budget': dict(
        shot='shots/hd/budget-categories.jpg', crop=(0, 0, 1292, 460),
        kicker='NOTION BUDGET PLANNER',
        title='See what’s left <em>before</em> you spend.',
        sub='Every category shows what you spent, what’s left and if you’re on track.',
        # highlight box in crop pixels (x0, y0, x1, y1) + label
        hl=(895, 135, 1292, 460), hl_label='What’s left, live',
        pills=['Bills with due dates', 'Savings goals', 'Debt-free date', 'Bonus PDF'],
    ),
}


def b64(p):
    return base64.b64encode(open(p, 'rb').read()).decode()


def build(key):
    s = SPECS[key]
    im = Image.open(os.path.join(ROOT, s['shot'])).convert('RGB').crop(s['crop'])
    tmp = tempfile.mkdtemp()
    shot = os.path.join(tmp, 'shot.png'); im.save(shot)
    cw, ch = im.size
    W, H = 1200, 675          # CSS px, rendered at 2x
    card_w = 1000
    sc = card_w / cw
    x0, y0, x1, y1 = s['hl']
    hl = f'left:{x0*sc - 6:.0f}px;top:{y0*sc - 6:.0f}px;width:{(x1-x0)*sc + 6:.0f}px;height:{(y1-y0)*sc + 12:.0f}px'
    pills = ''.join(f'<span>✓ {p}</span>' for p in s['pills'])
    html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:DMS;src:url(data:font/woff2;base64,{b64(os.path.join(ROOT,'brand/fonts/dmserif.woff2'))})}}
@font-face{{font-family:InterW;src:url(file://{FONTS}/inter500.woff2);font-weight:500}}
@font-face{{font-family:InterW;src:url(file://{FONTS}/inter700.woff2);font-weight:700}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden}}
body{{background:#F6F1E9;font-family:InterW;color:#2E2A25;position:relative}}
.band{{position:absolute;left:0;right:0;bottom:0;height:330px;background:#1F3324}}
.ring{{position:absolute;right:-120px;top:-160px;width:420px;height:420px;border-radius:50%;background:#EFDCCB;opacity:.55}}
.head{{position:absolute;left:60px;top:44px;right:60px}}
.k{{font-weight:700;font-size:13px;letter-spacing:.16em;color:#7A8B6F}}
h1{{font-family:DMS;font-weight:400;font-size:52px;line-height:1.02;margin-top:10px;color:#1F3324}}
h1 em{{font-style:italic;color:#B5734F}}
.sub{{margin-top:10px;font-weight:500;font-size:17px;color:#5C554C}}
.card{{position:absolute;left:100px;top:196px;width:{card_w}px;background:#fff;border-radius:14px;
  box-shadow:0 30px 60px rgba(0,0,0,.28);overflow:hidden}}
.bar{{height:30px;background:#F1EDE6;display:flex;align-items:center;gap:7px;padding:0 14px}}
.bar i{{width:10px;height:10px;border-radius:50%;background:#D8D1C6}}
.shot{{position:relative}}.shot img{{display:block;width:{card_w}px}}
.hl{{position:absolute;{hl};border:3px solid #C98B6B;border-radius:10px;background:rgba(201,139,107,.07)}}
.tag{{position:absolute;right:-3px;top:-34px;background:#C98B6B;color:#fff;font-weight:700;font-size:14px;
  padding:6px 12px;border-radius:8px 8px 0 8px}}
.pills{{position:absolute;left:60px;right:60px;bottom:22px;display:flex;gap:10px}}
.pills span{{background:rgba(243,236,226,.12);color:#F3ECE2;font-weight:700;font-size:14px;padding:8px 14px;border-radius:99px}}
</style></head><body>
<div class="band"></div><div class="ring"></div>
<div class="head"><div class="k">{s['kicker']}</div><h1>{s['title']}</h1><div class="sub">{s['sub']}</div></div>
<div class="card"><div class="bar"><i></i><i></i><i></i></div>
<div class="shot"><img src="file://{shot}"><div class="hl"><div class="tag">{s['hl_label']}</div></div></div></div>
<div class="pills">{pills}</div>
</body></html>'''
    hp = os.path.join(tmp, 'h.html'); open(hp, 'w').write(html)
    png = os.path.join(tmp, 'o.png')
    subprocess.run([CHROME, '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
                    '--allow-file-access-from-files', f'--window-size={W},{H}', '--force-device-scale-factor=2',
                    f'--screenshot={png}', 'file://' + hp], check=True, capture_output=True)
    out = os.path.join(ROOT, 'covers', 'gumroad-hero', f'{key}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    Image.open(png).convert('RGB').save(out, quality=86, optimize=True, progressive=True)
    print(out, Image.open(out).size, os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    for k in sys.argv[1:] or SPECS:
        build(k)
