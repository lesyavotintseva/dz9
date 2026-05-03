"""
Генерация документа «Описание алгоритма действий при выполнении задания ЛР8».
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn

doc = Document()

style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(14)
style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

for section in doc.sections:
    section.top_margin    = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin   = Cm(3)
    section.right_margin  = Cm(1.5)


def p(text, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
      size=14, italic=False, indent=True):
    par = doc.add_paragraph()
    par.alignment = align
    if indent and align == WD_ALIGN_PARAGRAPH.JUSTIFY:
        par.paragraph_format.first_line_indent = Cm(1.25)
    par.paragraph_format.line_spacing = 1.5
    par.paragraph_format.space_after  = Pt(0)
    run = par.add_run(text)
    run.bold      = bold
    run.italic    = italic
    run.font.size = Pt(size)
    run.font.name = "Times New Roman"
    return par


def h(text, level=1):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.LEFT
    par.paragraph_format.space_before = Pt(12)
    par.paragraph_format.space_after  = Pt(6)
    par.paragraph_format.line_spacing = 1.5
    run = par.add_run(text)
    run.bold      = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(16 if level == 1 else 14)
    return par


def step(num, title, body_lines, sub=False):
    """Нумерованный шаг алгоритма."""
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    par.paragraph_format.line_spacing  = 1.5
    par.paragraph_format.space_before  = Pt(6)
    par.paragraph_format.space_after   = Pt(0)
    par.paragraph_format.left_indent   = Cm(1.25) if sub else Cm(0)
    par.paragraph_format.first_line_indent = Cm(0)
    r_num = par.add_run(f"{num}. ")
    r_num.bold      = True
    r_num.font.name = "Times New Roman"
    r_num.font.size = Pt(14)
    r_title = par.add_run(title)
    r_title.bold      = True
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(14)
    for line in body_lines:
        bp = doc.add_paragraph()
        bp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        bp.paragraph_format.line_spacing = 1.5
        bp.paragraph_format.space_after  = Pt(0)
        bp.paragraph_format.left_indent  = Cm(2.0) if sub else Cm(1.25)
        bp.paragraph_format.first_line_indent = Cm(0)
        run = bp.add_run("— " + line)
        run.font.name = "Times New Roman"
        run.font.size = Pt(14)


def make_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for i, ht in enumerate(headers):
        hdr[i].text = ""
        par = hdr[i].paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = par.add_run(ht)
        run.bold      = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)
        hdr[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    for r_idx, row in enumerate(rows, start=1):
        cells = table.rows[r_idx].cells
        for c_idx, val in enumerate(row):
            cells[c_idx].text = ""
            par = cells[c_idx].paragraphs[0]
            par.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = par.add_run(str(val))
            run.font.name = "Times New Roman"
            run.font.size = Pt(11)
    if col_widths:
        for row in table.rows:
            for i, w in enumerate(col_widths):
                row.cells[i].width = Cm(w)
    return table


# ===================== ТИТУЛ =====================
p("МИНОБРНАУКИ РОССИИ", bold=True,
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
p("Федеральное государственное бюджетное образовательное учреждение\n"
  "высшего образования\n«Поволжский государственный университет сервиса»",
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
for _ in range(4):
    p("", indent=False)
p("ОПИСАНИЕ АЛГОРИТМА ДЕЙСТВИЙ", bold=True,
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=18)
p("при выполнении задания лабораторной работы №8",
  bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=16)
p("«Сопровождение программного обеспечения»",
  bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=16)
p("по дисциплине «Безопасность ПО»",
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
for _ in range(6):
    p("", indent=False)
p("Выполнил: студент гр. АВТ",
  align=WD_ALIGN_PARAGRAPH.RIGHT, indent=False)
p("Проверил: Корнеев Н.В.",
  align=WD_ALIGN_PARAGRAPH.RIGHT, indent=False)
for _ in range(4):
    p("", indent=False)
p("Тольятти, 2026", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
doc.add_page_break()

# ===================== ВВЕДЕНИЕ =====================
h("Введение", level=1)
p("Настоящий документ описывает алгоритм (последовательность действий), "
  "который был выполнен при решении задания лабораторной работы №8 по теме "
  "«Сопровождение программного обеспечения». Задание состояло из 7 пунктов "
  "и было выполнено применительно к контейнеру защиты от форсированного "
  "веб-браузинга ForcedBrowsingProtection (веб-сайт ПАО «Русснефть»).")
p("Задача сопровождения: существующее приложение работало по незащищённому "
  "протоколу HTTP. Руководство компании-заказчика потребовало перевести сайт "
  "на HTTPS. Исходный код был реализован на Django (Python).")
p("Алгоритм приведён в виде последовательных шагов с указанием выполняемых "
  "действий, используемых инструментов и получаемых результатов.")

# ===================== ОБЩАЯ СХЕМА =====================
h("Общая схема алгоритма", level=1)
p("Выполнение задания разделено на 7 этапов (по числу пунктов задания). "
  "Каждый этап имеет чёткий вход, действия и выход. Ниже приведена "
  "сводная таблица, после которой дано подробное описание каждого шага.")
make_table(
    ["Этап", "Пункт задания", "Вход", "Действие", "Выход"],
    [
        ["1", "П.1 — Стратегия сопровождения",
         "Условие задачи, данные вендоров",
         "Анализ компонентов, выбор версий, описание стратегии выпусков",
         "Таблица обновлений 6 компонентов, тип сопровождения"],
        ["2", "П.2 — Изменения в системе",
         "Исходный код v1.0 (security/views.py)",
         "Анализ и описание архитектурных, операционных изменений и изменений интерфейсов",
         "Таблица обратной совместимости, описание изменений"],
        ["3", "П.3 — Обновлённая документация ЕСПД",
         "Оригинальный ЕСПД (8 документов), изменения v2.0",
         "Внесение изменений в каждый из 8 документов ЕСПД",
         "Файл ЕСПД_v2.0_Обновлённый_комплект.docx"],
        ["4", "П.4 — Модифицированный продукт",
         "security/views.py v1.0",
         "Разработка v2.0: новые методы, middleware, константа, расширенный контекст",
         "security/views.py v2.0 (5 изменений)"],
        ["5", "П.5 — Тесты по ГОСТ Р 56920 / IEEE 829",
         "security/tests.py (25 тестов), код v2.0",
         "Написание 28 новых тест-кейсов; прогон 53 тестов; анализ результатов",
         "53 теста — OK; отчёт по тестированию"],
        ["6", "П.6 — Помещение в среду заказчика",
         "Код v2.0, требования по HTTPS",
         "Описание пошагового развёртывания: Certbot, Nginx, Django settings",
         "Инструкция по развёртыванию v2.0"],
        ["7", "П.7 — Оповещение сторон",
         "Список затронутых участников",
         "Разработка матрицы информирования: каналы, сроки, содержание для 7 сторон",
         "Матрица информирования + Release Notes v2.0"],
    ],
    col_widths=[1, 3, 3.5, 5, 4.5],
)
doc.add_page_break()

# ===================== ПОШАГОВОЕ ОПИСАНИЕ =====================
h("Пошаговое описание алгоритма выполнения задания", level=1)

# --- ШАГ 1
h("Шаг 1. Разработка стратегии сопровождения (Пункт 1 задания)", level=2)
p("Исходные данные: условие задачи (переход HTTP → HTTPS), данные о версиях "
  "компонентов от вендоров (Python, Django, Nginx, SQLite, TLS, контейнер FBP).")
p("Последовательность действий:", bold=True, indent=False)
step("1.1", "Определение вида сопровождения по ГОСТ Р ИСО/МЭК 12207-2010:", [
    "корректирующее — устранение уязвимости незашифрованной передачи данных (CWE-319);",
    "адаптивное — перевод на новую среду (TLS 1.3);",
    "профилактическое — добавление заголовков HSTS, CSP.",
])
step("1.2", "Сбор сведений о текущих и целевых версиях компонентов:", [
    "Python: 3.11 → 3.12 (12 CVE устранено);",
    "Django: 4.2 LTS → 5.1 LTS (поддержка до апреля 2027);",
    "TLS: не используется → TLS 1.3 (RFC 8446);",
    "Nginx: 1.24 → 1.27 (mainline, патчи 2024);",
    "SQLite: 3.40 → 3.45 (CVE-2023-7104);",
    "Контейнер FBP: 1.0 → 2.0 (HTTPS + заголовки).",
])
step("1.3", "Определение стратегии выпусков:", [
    "ежеквартальные patch-релизы;",
    "major-релиз v2.0 — после завершения перехода на HTTPS.",
])
step("1.4", "Оформление результата — Таблица обновлений 6 компонентов в отчёте.", [])
p("Результат шага: таблица стратегии выпусков; тип сопровождения обоснован.",
  italic=True, indent=False)

# --- ШАГ 2
h("Шаг 2. Описание изменений в системе (Пункт 2 задания)", level=2)
p("Исходные данные: исходный код security/views.py v1.0.")
p("Последовательность действий:", bold=True, indent=False)
step("2.1", "Чтение исходного кода v1.0:", [
    "анализ класса ForcedBrowsingProtection: атрибуты, методы, алгоритм;",
    "выявление отсутствующих механизмов безопасности.",
])
step("2.2", "Формирование перечня необходимых изменений (три уровня):", [
    "Архитектурные: добавить HttpsRedirectMiddleware, расширить класс;",
    "Операционные: HTTP 80 → HTTPS 443, HSTS, счётчик нарушений;",
    "Интерфейсные: check_path() + параметр scheme; новые методы; расширенная статистика.",
])
step("2.3", "Составление таблицы обратной совместимости интерфейсов:", [
    "check_path(): scheme имеет значение по умолчанию 'https' — обратная совместимость сохранена;",
    "get_statistics(): расширен новым ключом — совместим;",
    "get_security_headers(): новый метод — без конфликтов.",
])
step("2.4", "Оформление результата в отчёте — таблицы изменений v1.0 → v2.0.", [])
p("Результат шага: таблица обратной совместимости; описание изменений трёх уровней.",
  italic=True, indent=False)

# --- ШАГ 3
h("Шаг 3. Обновление документации ЕСПД (Пункт 3 задания)", level=2)
p("Исходные данные: оригинальный комплект ЕСПД (8 документов, PDF).")
p("Последовательность действий:", bold=True, indent=False)
step("3.1", "Изучение структуры исходного ЕСПД:", [
    "прочитан файл ЕСПД_Вотинцева_1777820025049.pdf (1297 строк);",
    "выявлены 8 поддокументов: 001, 002, 003, 004, 005, ЭД1, ЭД2, ЭД3.",
])
step("3.2", "Для каждого из 8 документов — внесение изменений v2.0:", [
    "001 Спецификация: добавлены новые компоненты (HttpsRedirectMiddleware, "
    "SECURITY_HEADERS, новые методы); обновлена таблица документации; "
    "добавлен раздел сокращений (HTTPS, TLS, HSTS, CSP); версия → 2.0.",
    "002 Текст программы: полный текст кода v2.0 с пометками [Изм. v2.0] "
    "на каждом изменённом фрагменте.",
    "003 Описание программы: обновлено ПО (Python 3.12, Django 5.1, Nginx, Certbot); "
    "расширен алгоритм — шаг 5.0 (check_protocol); обновлена структура, выходные данные.",
    "004 Пояснительная записка: добавлены требования 5–7 (HTTPS, HSTS, счётчик); "
    "обновлены таблицы ПО и технико-экономических показателей.",
    "005 Программа и методика испытаний: добавлены тест-кейсы Н-1…Н-6; "
    "таблица результатов расширена столбцом v2.0.",
    "ЭД1 Ведомость: добавлен раздел инструкций по настройке HTTPS/Certbot.",
    "ЭД2 Формуляр: версия 2.0, дата 2026-05-03; журнал изменений пополнен.",
    "ЭД3 Описание применения: добавлено назначение v2.0, HTTPS-адрес, "
    "таблица ошибок (4 новых записи).",
])
step("3.3", "Оформление изменений:", [
    "все изменённые фрагменты помечены меткой [Изм. v2.0] и выделены красным;",
    "добавлен лист регистрации изменений (версия 1.0 → 2.0).",
])
step("3.4", "Генерация документа:", [
    "написан Python-скрипт build_espd_v2.py с использованием библиотеки python-docx;",
    "получен файл ЕСПД_v2.0_Обновлённый_комплект.docx.",
])
p("Результат шага: файл ЕСПД_v2.0_Обновлённый_комплект.docx — "
  "полный обновлённый комплект из 8 документов ЕСПД.",
  italic=True, indent=False)

# --- ШАГ 4
h("Шаг 4. Разработка модифицированного контейнера v2.0 (Пункт 4 задания)", level=2)
p("Исходные данные: security/views.py v1.0.")
p("Последовательность действий:", bold=True, indent=False)
step("4.1", "Добавление параметра enforce_https в __init__():", [
    "параметр типа bool со значением по умолчанию True;",
    "счётчик http_violations = 0.",
])
step("4.2", "Реализация нового метода check_protocol(scheme):", [
    "нормализация схемы: strip + lower;",
    "флаг is_secure = (scheme == 'https');",
    "если HTTP и enforce_https — инкремент http_violations;",
    "возврат словаря: secure, scheme, redirect_required.",
])
step("4.3", "Реализация нового метода get_security_headers():", [
    "возвращает копию константы SECURITY_HEADERS (dict).",
])
step("4.4", "Добавление константы SECURITY_HEADERS:", [
    "Strict-Transport-Security: max-age=31536000; includeSubDomains; preload;",
    "X-Frame-Options: DENY;",
    "X-Content-Type-Options: nosniff;",
    "Content-Security-Policy: default-src 'self' ...;",
    "Referrer-Policy: strict-origin-when-cross-origin.",
])
step("4.5", "Модификация метода check_path():", [
    "добавлен параметр scheme='https';",
    "в начале метода вызывается check_protocol(scheme);",
    "при redirect_required=True возврат результата с code=301 "
    "и category='HTTP → HTTPS редирект' (до проверки путей);",
    "в словарь result добавлены ключи scheme и secure.",
])
step("4.6", "Расширение get_statistics():", [
    "добавлено поле http_violations в возвращаемый словарь.",
])
step("4.7", "Создание класса HttpsRedirectMiddleware:", [
    "метод __init__(get_response);",
    "метод __call__(request): если не DEBUG и не secure — redirect 301;",
    "добавление всех заголовков из SECURITY_HEADERS к каждому ответу.",
])
step("4.8", "Расширение функции run_security_checks() и index():", [
    "добавлены HTTP-тестовые сценарии с scheme='http';",
    "контекст шаблона расширен: enforce_https, http_violations, security_headers.",
])
p("Результат шага: security/views.py v2.0 — 5 новых элементов, "
  "2 изменённых метода, расширенный контекст.",
  italic=True, indent=False)

# --- ШАГ 5
h("Шаг 5. Разработка и выполнение тестов (Пункт 5 задания)", level=2)
p("Исходные данные: security/tests.py с 25 тестами (ЛР7); код v2.0.")
p("Последовательность действий:", bold=True, indent=False)
step("5.1", "Сохранение всех 25 тестов ЛР7 (регрессионный набор):", [
    "классы: InitializationTests, CheckPathTests, StatisticsTests, "
    "SecurityCheckTests, ViewTests.",
])
step("5.2", "Написание 28 новых тестов в 6 классах:", [
    "EnforceHttpsInitTests (3 теста): enforce_https по умолчанию, "
    "отключение, начальное значение http_violations;",
    "CheckProtocolTests (7 тестов): HTTPS безопасен, HTTP небезопасен, "
    "флаг redirect_required, нечувствительность к регистру, "
    "инкремент счётчика, HTTPS не инкрементирует;",
    "CheckPathHttpsTests (7 тестов): разрешение HTTPS-пути, блокировка HTTP (301), "
    "HTTP /admin/ → 301 (не 403), поля scheme и secure в результате;",
    "SecurityHeadersTests (5 тестов): возврат dict, HSTS, "
    "X-Frame-Options, CSP, независимость копии;",
    "HttpsStatisticsTests (4 теста): поле http_violations в stats, "
    "корректный подсчёт, категория и код 301 в статистике;",
    "HttpsRedirectMiddlewareTests (2 теста): инициализация, "
    "добавление заголовков к HTTPS-ответу.",
])
step("5.3", "Выполнение прогона всех 53 тестов:", [
    "команда: python manage.py test security -v 2;",
    "результат: Ran 53 tests in 0.044s — OK;",
    "регрессий не выявлено.",
])
step("5.4", "Оформление отчётных материалов:", [
    "план тестирования TP-FBP-2026-002;",
    "спецификация процедуры TPS-FBP-2026-002;",
    "спецификация тест-кейсов TC-H01…TC-H28;",
    "лог прогона в отчёте ЛР8.",
])
p("Результат шага: 53 теста — OK; тестовая документация по ГОСТ Р 56920 / IEEE 829 оформлена.",
  italic=True, indent=False)

# --- ШАГ 6
h("Шаг 6. Описание помещения продукта в среду заказчика (Пункт 6 задания)", level=2)
p("Исходные данные: код v2.0; требования по HTTPS; инфраструктура заказчика (Linux-сервер).")
p("Последовательность действий:", bold=True, indent=False)
step("6.1", "Описание подготовки окружения:", [
    "установка Python 3.12, Django 5.1, зависимостей через pip.",
])
step("6.2", "Описание получения TLS-сертификата:", [
    "apt install certbot python3-certbot-nginx;",
    "certbot --nginx -d russneft.ru;",
    "настройка cron для автоматического обновления.",
])
step("6.3", "Описание настройки Nginx:", [
    "блок server {listen 80} с return 301 https://;",
    "блок server {listen 443 ssl} с TLS-параметрами;",
    "директива add_header Strict-Transport-Security.",
])
step("6.4", "Описание развёртывания Django-приложения:", [
    "python manage.py migrate;",
    "python manage.py collectstatic --noinput;",
    "systemctl restart gunicorn russneft; reload nginx;",
    "добавление HttpsRedirectMiddleware в MIDDLEWARE;",
    "установка SECURE_SSL_REDIRECT=True, SESSION_COOKIE_SECURE=True.",
])
step("6.5", "Описание smoke-тестирования после развёртывания:", [
    "curl -I http://russneft.ru → ожидается 301;",
    "curl -I https://russneft.ru → ожидается 200 + HSTS;",
    "проверка SSL Labs → целевая оценка A+.",
])
p("Результат шага: пошаговая инструкция по развёртыванию v2.0 в среде заказчика.",
  italic=True, indent=False)

# --- ШАГ 7
h("Шаг 7. Оповещение затронутых сторон (Пункт 7 задания)", level=2)
p("Исходные данные: список участников проекта (7 сторон).")
p("Последовательность действий:", bold=True, indent=False)
step("7.1", "Определение затронутых сторон:", [
    "заказчик (Компания 1, ПАО «Русснефть»);",
    "конечные пользователи сайта;",
    "команда разработки (Компания 2);",
    "команда QA;",
    "DevOps / администраторы;",
    "служба информационной безопасности;",
    "helpdesk (служба поддержки).",
])
step("7.2", "Для каждой стороны определены:", [
    "содержание уведомления (что изменилось, что делать);",
    "канал доставки (Email, Git, Jira, Confluence, Mattermost, Сайт);",
    "срок уведомления (за 1–5 рабочих дней до релиза или в день релиза).",
])
step("7.3", "Разработка содержания Release Notes v2.0:", [
    "версия 2.0.0, дата 2026-05-03;",
    "устранённые уязвимости: CWE-319;",
    "несовместимые изменения: scheme в check_path() (обратно совместим);",
    "ссылка на инструкцию по обновлению.",
])
step("7.4", "Оформление матрицы информирования в отчёте:", [
    "таблица 7×4 (сторона, информация, канал, сроки).",
])
p("Результат шага: матрица информирования 7 сторон; Release Notes v2.0.",
  italic=True, indent=False)

doc.add_page_break()

# ===================== ИТОГОВАЯ БЛОК-СХЕМА =====================
h("Итоговая схема алгоритма выполнения задания", level=1)
p("Ниже приведена последовательная схема выполнения задания в виде "
  "«вход → действие → выход» для каждого из 7 пунктов.")
make_table(
    ["Шаг", "Пункт\nзадания", "Действие", "Инструмент/метод", "Результат"],
    [
        ["1", "П.1",
         "Изучить компоненты; определить вид сопровождения; "
         "выбрать целевые версии по данным вендоров 2024",
         "ГОСТ Р ИСО/МЭК 12207-2010; данные Python/Django/Nginx/TLS",
         "Таблица обновлений 6 компонентов; тип сопровождения"],
        ["2", "П.2",
         "Проанализировать исходный код; сформулировать "
         "изменения трёх уровней; составить таблицу совместимости",
         "Анализ security/views.py v1.0",
         "Таблица обратной совместимости интерфейсов"],
        ["3", "П.3",
         "Прочитать 8 документов ЕСПД; внести изменения v2.0 "
         "в каждый документ; сгенерировать .docx",
         "python-docx; build_espd_v2.py",
         "ЕСПД_v2.0_Обновлённый_комплект.docx"],
        ["4", "П.4",
         "Реализовать код v2.0: 5 новых элементов, "
         "2 изменённых метода, HttpsRedirectMiddleware",
         "Django; Python; SaaS Replit",
         "security/views.py v2.0"],
        ["5", "П.5",
         "Написать 28 новых тестов (6 классов); "
         "прогнать все 53 теста; оформить документацию",
         "unittest; django.test; ГОСТ Р 56920; IEEE 829",
         "53 теста — OK; TP/TPS/TC-документация"],
        ["6", "П.6",
         "Описать шаги развёртывания: Certbot, Nginx TLS, "
         "Django HTTPS-настройки, smoke-тесты",
         "Certbot; Nginx; gunicorn; curl; SSL Labs",
         "Инструкция по развёртыванию v2.0"],
        ["7", "П.7",
         "Определить 7 затронутых сторон; "
         "описать каналы, сроки, содержание уведомлений",
         "Release Notes; матрица информирования",
         "Матрица информирования 7 сторон"],
    ],
    col_widths=[1, 1.2, 5, 4, 5.8],
)

p("", indent=False)
h("Выводы", level=1)
p("Алгоритм выполнения задания ЛР8 представляет собой линейную "
  "последовательность из 7 этапов, соответствующих пунктам задания. "
  "Каждый этап имеет чёткие входные данные, определённый набор действий "
  "и конкретный измеримый результат.")
p("Ключевая особенность алгоритма — последовательность «документация → "
  "код → тесты → развёртывание → оповещение», которая соответствует "
  "процессу управления модификацией по ГОСТ Р ИСО/МЭК 12207-2010 "
  "(п. 6.4 «Процесс сопровождения»).")
p("Все 7 пунктов задания выполнены; полученные артефакты:")
for item in [
    "security/views.py v2.0 — модифицированный контейнер безопасности;",
    "security/tests.py — 53 теста (25 регрессионных + 28 новых), все прошли;",
    "Отчёт_ЛР8_Сопровождение_ПО.docx — полный отчёт по 7 пунктам задания;",
    "ЕСПД_v2.0_Обновлённый_комплект.docx — обновлённый комплект из 8 документов ЕСПД;",
    "Настоящий документ — описание алгоритма действий при выполнении задания.",
]:
    bp = doc.add_paragraph()
    bp.paragraph_format.line_spacing = 1.5
    bp.paragraph_format.space_after  = Pt(0)
    bp.paragraph_format.left_indent  = Cm(1.25)
    run = bp.add_run("— " + item)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)

doc.save("Алгоритм_выполнения_ЛР8.docx")
print("OK: Алгоритм_выполнения_ЛР8.docx создан.")
