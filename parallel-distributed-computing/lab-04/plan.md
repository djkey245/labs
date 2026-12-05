# План ЛР4. Паралельне програмування в Java

Спільні правила оформлення — `../README.md`. Звіт збирає `src/build_report.py` (хелпер `../_tools/docfmt.py`).

Мова: Java 21 у Docker (`eclipse-temurin:21-jdk`). Файли: `src/...java` у `submission/java/`, `run.sh`, `output/`.

Прочитати повну умову й лістинги в `materials/LDS4.txt`, взяти код методички за основу.
1. **Task1Runnable** — клас, що реалізує Runnable, 3–5 потоків, вивід імені потоку + номери ітерацій з невеликим sleep (видно чергування).
2. **Task2Thread** — клас extends Thread, перевизначений run; продемонструвати додаткові методи: setName, setPriority, join, isAlive, getState до/після, interrupt (один потік переривається під час sleep і коректно завершується).
3. **Task3Sync** — спільний лічильник: без synchronized (втрачені інкременти, 4 потоки × 100000) vs synchronized метод vs AtomicInteger; час кожного варіанту.
4. **Task4Executor** — ExecutorService fixed pool + Callable (наприклад, сума простих чисел у діапазонах), список Future, get(); invokeAll; shutdown/awaitTermination; порівняти час з послідовним.
5. `run.sh`: `docker run --rm -v "$PWD":/app -w /app eclipse-temurin:21-jdk sh -c "javac -d out java/*.java && java -cp out Task1Runnable ..."`; вивід кожного → `output/taskN.txt`.
6. Звіт `ЛР4_Ковальчук_ПІ-23.docx`: усі завдання, усі запитання обговорення з методички, висновки.
