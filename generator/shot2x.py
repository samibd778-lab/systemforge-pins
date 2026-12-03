"""Sharp 2x screenshots of public Notion pages (runs in GitHub Actions, not here).
Reads NOTION_SHOT_URLS (env, from a repo secret): one "name url" per line.
Writes shots/2x/<name>.png: the whole page at device scale 2 (2880 px wide), and
shots/2x/<name>-top.png: the first screen only. URLs are never printed or saved."""
import os
from playwright.sync_api import sync_playwright

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'shots', '2x')
os.makedirs(OUT, exist_ok=True)
want = set(filter(None, os.environ.get('ONLY', '').split(',')))
lines = [l.split(None, 1) for l in os.environ.get('NOTION_SHOT_URLS', '').splitlines() if l.strip()]

EXPAND = """() => {
  const sc = document.querySelector('.notion-frame .notion-scroller.vertical') ||
             document.querySelector('.notion-scroller.vertical');
  if (!sc) return 0;
  const h = sc.scrollHeight;
  for (const el of [document.documentElement, document.body,
        document.querySelector('#notion-app'), document.querySelector('.notion-app-inner'),
        document.querySelector('.notion-cursor-listener'), document.querySelector('main'),
        document.querySelector('.notion-frame'), sc]) {
    if (el) { el.style.height = (h + 120) + 'px'; el.style.maxHeight = 'none'; el.style.overflow = 'visible'; }
  }
  document.querySelectorAll('.notion-topbar, .notion-overlay-container, [role=dialog]').forEach(e => e.style.display = 'none');
  return h;
}"""

with sync_playwright() as p:
    b = p.chromium.launch()
    for name, url in lines:
        if want and name not in want:
            continue
        ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=2, color_scheme='light')
        pg = ctx.new_page()
        try:
            pg.goto(url.strip(), wait_until='networkidle', timeout=120000)
            pg.wait_for_timeout(8000)
            # scroll once through the page so lazy images and embeds load
            for _ in range(30):
                pg.mouse.wheel(0, 1200); pg.wait_for_timeout(400)
            pg.evaluate("() => { const s=document.querySelector('.notion-scroller.vertical'); if (s) s.scrollTop = 0; }")
            pg.wait_for_timeout(4000)
            pg.screenshot(path=os.path.join(OUT, f'{name}-top.png'))
            h = pg.evaluate(EXPAND)
            pg.wait_for_timeout(5000)
            pg.screenshot(path=os.path.join(OUT, f'{name}.png'), full_page=True)
            print(name, 'ok, page height', h)
        except Exception as e:
            print(name, 'FAILED', type(e).__name__)
        ctx.close()
    b.close()
