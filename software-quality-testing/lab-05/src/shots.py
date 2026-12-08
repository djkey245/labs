"""Повторна перевірка 5 знайдених помилок (окремий запуск) + скріншоти з червоною рамкою.
Тільки GET-перегляд сторінок. Лог -> submission/output/scan_log.txt (дописується), рисунки -> src/out/."""
import datetime, time, urllib.request, urllib.error, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "out"; OUT.mkdir(exist_ok=True)
LOG = ROOT.parent / "submission" / "output" / "scan_log.txt"
UA = "Mozilla/5.0 (compatible; student-lab-QA/1.0; read-only)"
lines = []

def log(s=""):
    print(s); lines.append(s)

def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        r = urllib.request.urlopen(req, timeout=25)
        return r.status, r.headers.get("Content-Type")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type")

RED = "outline:4px solid #ff0000 !important; outline-offset:2px !important;"

def outline(page, sel):
    page.evaluate("""([s,css])=>{const e=document.querySelector(s); if(e){e.style.cssText+=';'+css; e.scrollIntoView({block:'center'});}}""", [sel, RED])

def overlay(page, title, text):
    page.evaluate("""([t,x])=>{const d=document.createElement('div');
      d.style.cssText='position:fixed;left:0;right:0;bottom:0;z-index:2147483647;background:#1e1e1e;color:#ffb4b4;font:13px/1.4 monospace;padding:8px 12px;border-top:4px solid #f00;white-space:pre-wrap;max-height:40%;overflow:hidden';
      d.textContent=t+'\\n'+x; document.body.appendChild(d);}""", [title, text])

def short(s, n=420):
    return s if len(s) <= n else s[:n] + " ..."

def main():
    log(f"##### Повторна перевірка, початок {now()}")
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        # ---- 1. cbsbook.com.ua: 404 з головного меню
        log("\n=== [1] https://cbsbook.com.ua/  -> меню «Послуги»")
        ctx = b.new_context(user_agent=UA, viewport={"width": 1280, "height": 800}); p = ctx.new_page()
        r = p.goto("https://cbsbook.com.ua/", wait_until="load"); t = now()
        log(f"{t} GET / -> {r.status}")
        href = p.evaluate("document.querySelector('a[href*=\"platni-poslugi\"]').href")
        txt = p.evaluate("document.querySelector('a[href*=\"platni-poslugi\"]').innerText")
        log(f"menu link text={txt!r} href={href}")
        outline(p, 'a[href*="platni-poslugi"]'); p.evaluate("window.scrollTo(0,0)")
        p.screenshot(path=str(OUT / "bug1_menu.png"))
        time.sleep(1.5)
        r2 = p.goto(href, wait_until="load"); t2 = now()
        log(f"{t2} GET {href} -> HTTP {r2.status}; title={p.title()!r}")
        p.screenshot(path=str(OUT / "bug1_404.png"))
        ctx.close(); time.sleep(1.5)

        # ---- 2. www.libr.dp.ua: JS-помилки
        log("\n=== [2] https://www.libr.dp.ua/  -> помилки JS у консолі")
        ctx = b.new_context(user_agent=UA, viewport={"width": 1280, "height": 800}); p = ctx.new_page()
        errs = []
        p.on("pageerror", lambda e: errs.append((str(e), (e.stack or "")[:300])))
        r = p.goto("https://www.libr.dp.ua/", wait_until="load"); p.wait_for_timeout(3000)
        log(f"{now()} GET / -> {r.status}")
        for m, st in errs:
            log(f"pageerror: {m}\n   stack: {st.replace(chr(10), ' | ')}")
        overlay(p, "Консоль браузера (Uncaught, захоплено Playwright, " + now() + "):",
                "\n".join("Uncaught TypeError/Error: " + m for m, _ in errs))
        p.screenshot(path=str(OUT / "bug2_console.png"))
        ctx.close(); time.sleep(1.5)

        # ---- 3. polonne-crb.at.ua: зображення-банер не завантажується
        log("\n=== [3] https://polonne-crb.at.ua/  -> банер artbanner.com.ua")
        ctx = b.new_context(user_agent=UA, viewport={"width": 1280, "height": 800}); p = ctx.new_page()
        r = p.goto("https://polonne-crb.at.ua/", wait_until="load"); p.wait_for_timeout(2000)
        log(f"{now()} GET / -> {r.status}")
        info = p.evaluate("""()=>[...document.images].filter(i=>i.complete&&!i.naturalWidth&&i.getBoundingClientRect().width>0).map(i=>[i.src,i.naturalWidth,i.width,i.height])""")
        log(f"зображення з naturalWidth=0: {info}")
        p.evaluate("""()=>{const i=[...document.images].find(i=>i.complete&&!i.naturalWidth&&i.getBoundingClientRect().width>0); i.id='bugimg';}""")
        outline(p, "#bugimg")
        p.screenshot(path=str(OUT / "bug3_img.png"))
        ctx.close()
        for u in ["http://www.artbanner.com.ua/bannermake/banners16/1248461884972416.jpg"]:
            time.sleep(1.5); st, ct = get(u)
            log(f"{now()} GET {u} -> HTTP {st}, Content-Type: {ct}")
        time.sleep(1.5)

        # ---- 4. lib.zt.ua: немає адаптивності на 375 px
        log("\n=== [4] https://lib.zt.ua/  -> ширина 375 px")
        ctx = b.new_context(user_agent=UA, viewport={"width": 375, "height": 800}); p = ctx.new_page()
        r = p.goto("https://lib.zt.ua/", wait_until="load"); p.wait_for_timeout(2000)
        d = p.evaluate("""()=>({sw:document.documentElement.scrollWidth,iw:innerWidth,vp:(document.querySelector('meta[name=viewport]')||{}).content||null,pw:document.getElementById('page-wrapper').getBoundingClientRect().width})""")
        log(f"{now()} GET / -> {r.status}; {d}")
        p.evaluate("""([css,sw])=>{document.getElementById('page-wrapper').style.cssText+=';'+css;
          const l=document.createElement('div'); l.style.cssText='position:absolute;top:0;left:375px;width:3px;height:1000px;background:#0a0;z-index:99999';document.body.appendChild(l);
          const t=document.createElement('div'); t.textContent='зелена лінія = права межа екрана 375 px; контент і скрол до '+sw+' px'; t.style.cssText='position:absolute;top:0;left:385px;z-index:99999;background:#fff;color:#a00;font:bold 16px sans-serif;padding:4px;border:2px solid #0a0'; document.body.appendChild(t);}""", [RED, d["sw"]])
        p.screenshot(path=str(OUT / "bug4_mobile.png"), full_page=True, clip={"x": 0, "y": 0, "width": d["sw"], "height": 900})
        ctx.close(); time.sleep(1.5)

        # ---- 5. cgntb.dp.ua: mixed content
        log("\n=== [5] https://cgntb.dp.ua/  -> mixed content (шрифти)")
        ctx = b.new_context(user_agent=UA, viewport={"width": 1280, "height": 800}); p = ctx.new_page()
        cons, bad = [], []
        p.on("console", lambda m: cons.append(m.text) if m.type == "error" else None)
        p.on("requestfailed", lambda q: bad.append((q.url, q.failure)))
        r = p.goto("https://cgntb.dp.ua/", wait_until="load"); p.wait_for_timeout(3000)
        log(f"{now()} GET / -> {r.status}; final URL {p.url}")
        mx = [c for c in cons if "Mixed Content" in c]
        mx = list(dict.fromkeys(mx))
        log(f"унікальних повідомлень Mixed Content у консолі: {len(mx)}; перше:")
        log("console error: " + short(mx[0], 500))
        blocked = sorted({u for u, f in bad if u.startswith("http://")})
        log(f"унікальних заблокованих http:// ресурсів: {len(blocked)}; перші 3:")
        for u in blocked[:3]: log(f"  blocked: {u}")
        overlay(p, "Консоль браузера (захоплено Playwright, " + now() + "):", "\n".join(short(c, 260) for c in mx[:3]))
        p.screenshot(path=str(OUT / "bug5_mixed.png"))
        ctx.close(); b.close()
    log(f"\n##### Кінець {now()}")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

main()
