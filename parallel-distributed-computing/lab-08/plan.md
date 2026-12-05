# План ЛР8. Розподілені системи

Спільні правила оформлення — `../README.md`. Звіт збирає `src/build_report.py` (хелпер `../_tools/docfmt.py`).

Мова: Java 21 + Docker. Файли: `server/` (Server.java, Dockerfile), `client/` (Client.java, Dockerfile), `docker-compose.yml`, `architecture.png`, `make_diagram.py`, `output/`.

Повна умова — `materials/L8.txt`.
1. **Завдання 1** (теорія у звіті): поняття розподіленої системи, переваги/недоліки, компоненти (вузли, мережа, middleware, сервіси імен, координація), прозорість, CAP-теорема.
2. **Завдання 2**: огляд архітектур (клієнт-сервер, P2P, багаторівнева, мікросервіси, event-driven). Діаграма обраної архітектури (клієнти → TCP-сервер з пулом потоків → сховище в пам'яті; Docker-мережа) — `make_diagram.py` малює matplotlib-ом прямокутники/стрілки → `architecture.png`.
3. **Завдання 3**: TCP-сервер (ServerSocket, порт 5000, `Executors.newFixedThreadPool`), текстовий протокол рядками: `PING`, `TIME`, `ECHO <txt>`, `SUM a b ...`, `PUT k v`/`GET k` (ConcurrentHashMap), `QUIT`; лог з ім'ям потоку. Клієнт: host/port з env (`SERVER_HOST`), `setSoTimeout`, повторні спроби підключення з back-off (поки сервер стартує), сценарій команд + N паралельних клієнтів.
4. **Завдання 4**: Dockerfile багатоетапні (build: eclipse-temurin:21-jdk → run: eclipse-temurin:21-jre), `docker-compose.yml` (server + client, `depends_on`, мережа). `docker compose up --build --abort-on-container-exit`, логи → `output/compose.txt`; також `docker images` з образами.
5. Звіт `ЛР8_Ковальчук_ПІ-23.docx`: усі завдання, запитання обговорення, висновки.
