"""Пасивний огляд публічних сторінок (тільки GET, без форм/логіну). <=50 документних запитів на сайт, пауза 1.5 с.
Використання: scan.py URL [URL...]  -> друкує звіт у stdout."""
import sys, time, datetime, urllib.request, urllib.parse, ssl
from playwright.sync_api import sync_playwright

UA = "Mozilla/5.0 (compatible; student-lab-QA/1.0; read-only)"
PAUSE = 1.5
MAXREQ = 40

def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def status(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        r = urllib.request.urlopen(req, timeout=20, context=ssl.create_default_context())
        return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:
        return f"ERR {type(e).__name__}: {e}"

def scan(site, pw):
    print(f"\n=== {site}  [{now()}]")
    n = 0
    b = pw.chromium.launch()
    ctx = b.new_context(user_agent=UA, viewport={"width": 1280, "height": 800})
    pg = ctx.new_page()
    cons, failed = [], []
    pg.on("console", lambda m: cons.append((m.type, m.text, pg.url)) if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: cons.append(("pageerror", str(e), pg.url)))
    pg.on("requestfailed", lambda r: failed.append((r.url, r.failure)))
    pg.on("response", lambda r: failed.append((r.url, f"HTTP {r.status}")) if r.status >= 400 else None)
    resp = pg.goto(site, wait_until="load", timeout=45000); n += 1
    print("home status", resp.status, "final", pg.url, "title:", repr(pg.title()))
    pg.wait_for_timeout(2000)
    links = pg.evaluate("""() => [...document.querySelectorAll('a[href]')].map(a=>[a.href,(a.innerText||'').trim().slice(0,50)])""")
    host = urllib.parse.urlparse(pg.url).netloc
    seen, todo = set(), []
    for h, t in links:
        h = h.split('#')[0]
        if urllib.parse.urlparse(h).netloc == host and h.startswith('http') and h not in seen:
            seen.add(h); todo.append((h, t))
    print("internal links:", len(todo))
    imgs = pg.evaluate("""() => [...document.images].filter(i=>i.complete && i.naturalWidth==0).map(i=>i.currentSrc||i.src)""")
    print("broken images:", imgs)
    mixed = pg.evaluate("""() => [...document.querySelectorAll('[src],[href]')].map(e=>e.getAttribute('src')||e.getAttribute('href')).filter(u=>u&&u.startsWith('http://')&&location.protocol=='https:')""")
    print("http:// refs on https page:", mixed[:10])
    print("console:", cons[:10])
    print("failed/4xx resources:", failed[:10])
    # mobile
    m = b.new_context(user_agent=UA, viewport={"width": 375, "height": 800}, is_mobile=True).new_page()
    m.goto(site, wait_until="load", timeout=45000); n += 1
    m.wait_for_timeout(1500)
    print("mobile scrollWidth/innerWidth:", m.evaluate("[document.documentElement.scrollWidth, innerWidth]"))
    # link check
    bad = []
    for h, t in todo[:MAXREQ - n]:
        time.sleep(PAUSE); n += 1
        s = status(h)
        if s != 200:
            bad.append((h, t, s))
    print("non-200 links:")
    for x in bad: print("   ", x)
    print("requests used:", n)
    b.close()

if __name__ == "__main__":
    with sync_playwright() as pw:
        for u in sys.argv[1:]:
            try: scan(u, pw)
            except Exception as e: print("FAIL", u, e)
            time.sleep(PAUSE)
