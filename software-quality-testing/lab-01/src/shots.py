"""Скріншоти головних сторінок програм-аналогів (playwright headless, 1366x768, без логіну)."""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).parent / "out"
SITES = [
    ("fig1_notebooklm", "https://notebooklm.google/"),
    ("fig2_khanmigo", "https://www.khanmigo.ai/"),
    ("fig3_quizlet", "https://quizlet.com/"),
    ("fig4_anki", "https://apps.ankiweb.net/"),
    ("fig5_prometheus", "https://prometheus.org.ua/"),
]

res = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, url in SITES:
        ctx = b.new_context(viewport={"width": 1366, "height": 768}, locale="en-US")
        page = ctx.new_page()
        try:
            r = page.goto(url, wait_until="domcontentloaded", timeout=45000)
            page.wait_for_timeout(5000)
            page.screenshot(path=str(OUT / f"{name}.png"))
            res[name] = {"url": url, "final": page.url, "status": r.status if r else None, "title": page.title()}
        except Exception as e:
            res[name] = {"url": url, "error": str(e)[:200]}
        ctx.close()
    b.close()
(OUT / "shots.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
print(json.dumps(res, ensure_ascii=False, indent=1))
