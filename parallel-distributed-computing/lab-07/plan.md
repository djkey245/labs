# План ЛР7. Паралельні обчислення в реальних задачах

Спільні правила оформлення — `../README.md`. Звіт збирає `src/build_report.py` (хелпер `../_tools/docfmt.py`).

Мова: Python (`../.venv/bin/python`, torch вже є). Файли: `task1_fib.py`, `task2_bigdata.py`, `task3_mapreduce.py`, `task4_train.py`, `output/`, `*.png`, `*.csv`.

Повна умова — `materials/L7.txt`.
1. **task1_fib.py** — рекурсивний fib(n). (а) Обчислення fib для списку n=[30..34] послідовно vs ProcessPoolExecutor; (б) одне fib(n) розбити: fib(n-1) і fib(n-2) у двох процесах (або глибше — 4 підзадачі на рівні n-2), порівняти час; (в) показати, що ThreadPoolExecutor не дає прискорення (GIL). Таблиця часу.
2. **task2_bigdata.py** — numpy масив 5·10^7 випадкових float (seed), середнє: послідовно (`arr.mean()` і чистий Python-цикл на підвибірці не треба), паралельно через multiprocessing з поділом на k частин (k=1,2,4,8,cpu) — передача через `multiprocessing.shared_memory` (щоб не копіювати), зважене об'єднання сум. Перевірити рівність з `arr.mean()`. Графік час від k → `bigdata_chunks.png`.
3. **task3_mapreduce.py** — згенерувати текст (словник ~200 слів, 2·10^6 слів, seed) у пам'яті; map: Pool розбиває на чанки → Counter у кожному; reduce: злиття Counter'ів (functools.reduce). Порівняти з послідовним Counter, перевірити рівність, вивести топ-10 слів і час.
4. **task4_train.py** — PyTorch: синтетичний датасет класифікації (100k×64, seed), MLP. Порівняти час епохи: `torch.set_num_threads(1)` vs `cpu_count` (внутрішньоопераційний паралелізм), і DataLoader num_workers=0 vs 4. Друкувати loss/accuracy. Якщо доступний MPS (`torch.backends.mps.is_available()`) — додатково один запуск на MPS. Графік часу → `train_times.png`. Коротко згадати DDP/DataParallel у звіті (теоретично).
5. Звіт `ЛР7_Ковальчук_ПІ-23.docx`: усі завдання, запитання обговорення, висновки.
