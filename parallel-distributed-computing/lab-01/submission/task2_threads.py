"""ЛР1, завдання 2: асинхронне завантаження сторінок через ThreadPoolExecutor + requests.

Порівнюється паралельне (потоки) і послідовне завантаження тих самих URL.
"""
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

URLS = [
    "https://www.example.com",
    "https://www.python.org",
    "https://www.openai.com",
    "https://github.com",
    "https://www.wikipedia.org",
    "https://this-domain-does-not-exist-12345.invalid",  # навмисно неіснуючий домен
]
TIMEOUT = 10
# Без User-Agent деякі сайти віддають 403; brotli не просимо (у середовищі він не декодується)
HEADERS = {"User-Agent": "Mozilla/5.0 (lab-01 educational client)", "Accept-Encoding": "gzip, deflate"}


def fetch_url(url):
    """Повертає (url, статус-код або None, повідомлення про помилку або None, час, с)."""
    t0 = time.perf_counter()
    try:
        response = requests.get(url, timeout=TIMEOUT, headers=HEADERS)
        return url, response.status_code, None, time.perf_counter() - t0
    except requests.exceptions.RequestException as exc:
        return url, None, f"{type(exc).__name__}: {str(exc)[:90]}", time.perf_counter() - t0


def report(res):
    url, status, err, dt = res
    if err is None:
        print(f"  {url:<52} статус {status}   {dt:6.2f} с")
    else:
        print(f"  {url:<52} ПОМИЛКА   {dt:6.2f} с\n      {err}")


if __name__ == "__main__":
    # --- Паралельно: submit + as_completed (результати у порядку завершення)
    print("== ThreadPoolExecutor (submit + as_completed) ==")
    t0 = time.perf_counter()
    status_codes = {}
    with ThreadPoolExecutor(max_workers=len(URLS)) as executor:
        futures = {executor.submit(fetch_url, u): u for u in URLS}
        for fut in as_completed(futures):
            exc = fut.exception()  # виняток, що вилетів із самої fetch_url (тут не очікується)
            if exc is not None:
                print(f"  {futures[fut]}: необроблений виняток {exc!r}")
                continue
            res = fut.result()
            status_codes[res[0]] = res[1]
            report(res)
    parallel_time = time.perf_counter() - t0
    print(f"Загальний час (потоки): {parallel_time:.2f} с")
    print("Status-code:", [status_codes[u] for u in URLS])

    # --- Послідовно: ті самі URL
    print("\n== Послідовне завантаження ==")
    t0 = time.perf_counter()
    seq_results = []
    for u in URLS:
        res = fetch_url(u)
        seq_results.append(res)
        report(res)
    sequential_time = time.perf_counter() - t0
    print(f"Загальний час (послідовно): {sequential_time:.2f} с")
    print(f"Сума часів окремих запитів: {sum(r[3] for r in seq_results):.2f} с")
    print(f"Прискорення потоками: {sequential_time / parallel_time:.2f}x")
