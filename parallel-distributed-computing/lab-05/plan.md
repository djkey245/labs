# План ЛР5. Проектування паралельних алгоритмів

Спільні правила оформлення — `../README.md`. Звіт збирає `src/build_report.py` (хелпер `../_tools/docfmt.py`).

Мова: Java 21 у Docker; графіки — Python (`../.venv`) з CSV. Файли: `java/`, `run.sh`, `plot.py`, `output/`, `*.png`, `results.csv`.

Повна умова й лістинги — `materials/LDS5.txt`.
1. **Task1Decomposition** — ForkJoin `RecursiveTask<Long>`: сума елементів великого масиву (5·10^7) розбиттям на підзадачі з порогом THRESHOLD; порівняння з послідовною сумою; перевірка рівності результатів.
2. **Task2QuickSort** — паралельний QuickSort на ForkJoin (RecursiveAction): (а) наївний — fork на кожному рівні; (б) оптимізований — поріг, нижче якого `Arrays.sort`/вставка, медіана трьох; порівняти з послідовним QuickSort і `Arrays.parallelSort`. Масиви 10^5, 10^6, 10^7 (seed фіксований). Перевіряти відсортованість.
3. **Task3Pattern** — патерн «Master–Worker» (Робітник): master кладе задачі в `BlockingQueue`, N workers обробляють, результати в іншу чергу; poison pill для завершення. Плюс коротко Producer–Consumer у тому ж прикладі.
4. **Task4Benchmark** — для QuickSort (оптимізованого) і суми: час seq vs par при різній кількості потоків ForkJoinPool (1,2,4,…,availableProcessors) і різних розмірах; прогрів JVM (кілька холостих запусків), медіана з 5 замірів. Запис у `results.csv`. `plot.py` будує: час від розміру (`time_vs_size.png`), прискорення від потоків (`speedup.png`).
5. Звіт `ЛР5_Ковальчук_ПІ-23.docx`: усе вище, запитання обговорення, висновки (поріг гранулярності, закон Амдаля).
