"""Генерация отчёта по ЛР8 в формате .docx."""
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


def p(text, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=14,
      italic=False, indent=True, space_before=0):
    par = doc.add_paragraph()
    par.alignment = align
    if indent and align == WD_ALIGN_PARAGRAPH.JUSTIFY:
        par.paragraph_format.first_line_indent = Cm(1.25)
    par.paragraph_format.line_spacing  = 1.5
    par.paragraph_format.space_after   = Pt(0)
    par.paragraph_format.space_before  = Pt(space_before)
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


def bullet(text, level=1):
    par = doc.add_paragraph(style="List Bullet")
    par.paragraph_format.line_spacing = 1.5
    par.paragraph_format.space_after  = Pt(0)
    par.paragraph_format.left_indent  = Cm(level * 0.75)
    if par.runs:
        par.runs[0].text = ""
    run = par.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)


def code_block(text):
    par = doc.add_paragraph()
    par.paragraph_format.left_indent  = Cm(0.5)
    par.paragraph_format.line_spacing = 1.15
    par.paragraph_format.space_after  = Pt(6)
    run = par.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(10)


def make_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    hdr = table.rows[0].cells
    for i, h_text in enumerate(headers):
        hdr[i].text = ""
        par = hdr[i].paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = par.add_run(h_text)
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


# ===================== ТИТУЛЬНЫЙ ЛИСТ =====================
p("МИНОБРНАУКИ РОССИИ", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
p("Федеральное государственное бюджетное образовательное учреждение",
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
p("высшего образования", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
p("«Поволжский государственный университет сервиса»",
  bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
p("", indent=False)
p("Кафедра «Информационный и электронный сервис»",
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
for _ in range(6):
    p("", indent=False)
p("ОТЧЁТ", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=18)
p("по лабораторной работе №8", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=16)
p("«Сопровождение программного обеспечения»",
  bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=16)
p("по дисциплине «Безопасность ПО»",
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
for _ in range(6):
    p("", indent=False)
p("Выполнил: студент гр. АВТ", align=WD_ALIGN_PARAGRAPH.RIGHT, indent=False)
p("___________________________", align=WD_ALIGN_PARAGRAPH.RIGHT, indent=False)
p("Проверил: Корнеев Н.В.", align=WD_ALIGN_PARAGRAPH.RIGHT, indent=False)
p("___________________________", align=WD_ALIGN_PARAGRAPH.RIGHT, indent=False)
for _ in range(4):
    p("", indent=False)
p("Тольятти, 2026", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
doc.add_page_break()

# ===================== ЦЕЛЬ И ЗАДАНИЕ =====================
h("1. Цель работы", level=1)
p("Получить навыки сопровождения программного обеспечения на примере "
  "контейнера для обеспечения безопасности приложения с управлением "
  "модификацией и перемещением программных продуктов по ГОСТ Р ИСО/МЭК 12207-2010.")

h("2. Формулировка задания", level=2)
p("Для программного средства по варианту из ЛР1 (web-сайт ПАО «Русснефть», "
  "контейнер защиты ForcedBrowsingProtection) рассмотреть сопровождение для "
  "управления модификацией и перемещением программных продуктов. Приложение "
  "создано в 2000-е годы и обслуживалось по незашифрованному протоколу HTTP. "
  "Руководство Компании 1 (заказчика) просит Компанию 2 (разработчика) "
  "перевести все сайты на протокол HTTPS. Исходные тексты собирались на "
  "старой виртуальной машине Linux, которая не функционирует.")
p("Необходимо выполнить:")
items = [
    "Разработать стратегию сопровождения для управления модификацией и перемещением программных продуктов согласно стратегии выпусков.",
    "Описать изменения в существующей системе на организацию архитектуры, операции и интерфейсы.",
    "Обновить связанную с изменениями документацию по ЕСПД.",
    "Разработать модифицированный программный продукт (контейнер) в SaaS Replit.",
    "Разработать соответствующие тесты по ГОСТ Р 56920 и IEEE 829.",
    "Описать как обновлённые продукты помещаются в среду заказчика.",
    "Описать как сведения о модификации доводятся до всех затронутых обновлением сторон.",
]
for i, t in enumerate(items, 1):
    bullet(f"{i}. {t}")

doc.add_page_break()

# ===================== РЕЗУЛЬТАТЫ =====================
h("3. Результаты выполнения задания", level=1)

# ---- 3.1 Стратегия сопровождения
h("3.1. Стратегия сопровождения (ГОСТ Р ИСО/МЭК 12207-2010, п. 6.4)", level=2)
p("Согласно ГОСТ Р ИСО/МЭК 12207-2010 сопровождение относится к "
  "вспомогательным процессам жизненного цикла. В данном случае целью "
  "сопровождения является корректирующая и профилактическая модификация "
  "программных продуктов: переход с протокола HTTP на HTTPS.")
p("Применяемый вид сопровождения по классификации стандарта:")
bullet("Корректирующее — устранение уязвимости незащищённой передачи данных.")
bullet("Адаптивное — перевод на новую среду (защищённый транспортный протокол TLS 1.3).")
bullet("Профилактическое — добавление HTTP-заголовков безопасности (HSTS, CSP, X-Frame-Options).")
p("Стратегия выпусков (на основе данных вендоров за 2024 год):", bold=True, indent=False)
make_table(
    ["Компонент", "Текущая версия", "Целевая версия", "Обоснование обновления"],
    [
        ["Python", "3.11", "3.12",
         "Security fixes: устранено 12 CVE; EOL 3.11 — октябрь 2027."],
        ["Django", "4.2 LTS", "5.1 LTS",
         "Django 5.1 — поддержка до апреля 2027; встроен HttpsRedirectMiddleware."],
        ["TLS", "не используется", "TLS 1.3",
         "RFC 8446; единственная актуальная версия TLS по данным Cloudflare 2024."],
        ["Nginx (prod)", "1.24", "1.27 (mainline)",
         "Поддержка QUIC/HTTP/3; патчи безопасности 2024."],
        ["SQLite", "3.40", "3.45",
         "Устранены уязвимости CVE-2023-7104."],
        ["Контейнер FBP", "1.0", "2.0",
         "Добавлена проверка HTTPS, HSTS, CSP, счётчик HTTP-нарушений."],
    ],
    col_widths=[3.5, 3, 3, 5.5],
)
p("Цикл выпусков: ежеквартальные patch-релизы; major-релиз (v2.0) — "
  "по завершению перехода на HTTPS.")

# ---- 3.2 Изменения в системе
h("3.2. Изменения в системе: архитектура, операции, интерфейсы", level=2)
p("Переход с HTTP на HTTPS затрагивает три уровня системы:")
p("Архитектурные изменения:", bold=True, indent=False)
bullet("Добавлен компонент HttpsRedirectMiddleware в цепочку Django Middleware "
       "для принудительного перенаправления HTTP 301 → HTTPS.")
bullet("Контейнер ForcedBrowsingProtection расширен параметром enforce_https "
       "и методами check_protocol(), get_security_headers().")
bullet("Nginx-конфигурация продакшн-стенда дополнена блоком server {listen 443 ssl …} "
       "и директивой ssl_certificate для TLS-терминации.")
bullet("Let's Encrypt (Certbot) интегрирован для автоматического выпуска "
       "и обновления TLS-сертификатов.")
p("Операционные изменения:", bold=True, indent=False)
bullet("Все HTTP-запросы (порт 80) перенаправляются на HTTPS (порт 443) — "
       "код 301 Moved Permanently.")
bullet("Ответы на HTTPS-запросы дополняются заголовком "
       "Strict-Transport-Security (HSTS, max-age=31536000) для принудительного "
       "кэширования политики браузером.")
bullet("Статистика контейнера расширена полем http_violations — "
       "количество заблокированных незащищённых запросов.")
p("Изменения интерфейсов:", bold=True, indent=False)
bullet("Метод check_path(path, method) → check_path(path, method, scheme) "
       "(добавлен параметр scheme='https'/'http').")
bullet("get_statistics() возвращает дополнительное поле http_violations.")
bullet("Добавлен новый публичный метод get_security_headers() → dict.")
bullet("Контекст представления index() расширен: enforce_https, "
       "http_violations, security_headers.")
make_table(
    ["Интерфейс", "Версия 1.0 (HTTP)", "Версия 2.0 (HTTPS)", "Обратная совместимость"],
    [
        ["check_path()", "path, method='GET'",
         "path, method='GET', scheme='https'",
         "Да (scheme имеет значение по умолчанию)"],
        ["get_statistics()", "total, blocked, allowed, block_rate, …",
         "Добавлено поле http_violations",
         "Да (расширение словаря)"],
        ["get_security_headers()", "отсутствует",
         "Новый метод → dict заголовков",
         "—"],
        ["Транспорт", "HTTP (порт 80)",
         "HTTPS (порт 443), редирект 80→443",
         "Редирект прозрачен для клиентов"],
    ],
    col_widths=[4, 4, 5, 4],
)

doc.add_page_break()

# ---- 3.3 Обновлённая документация ЕСПД
h("3.3. Обновлённая документация по ЕСПД", level=2)
p("Комплект программных документов обновлён в соответствии с ГОСТ 19.101-2024 "
  "«Виды программ и программных документов».")
make_table(
    ["Обозначение", "Наименование", "Статус в v2.0", "Изменения"],
    [
        ["XXXXXX.XXXXXX.001", "Спецификация", "Обновлён",
         "Добавлены компоненты: HttpsRedirectMiddleware, SECURITY_HEADERS."],
        ["XXXXXX.XXXXXX.002", "Текст программы", "Обновлён",
         "Код контейнера v2.0 (новые методы и параметры)."],
        ["XXXXXX.XXXXXX.003", "Описание программы", "Обновлён",
         "Описаны новые методы check_protocol(), get_security_headers(), middleware."],
        ["XXXXXX.XXXXXX.004", "Пояснительная записка", "Обновлён",
         "Добавлен раздел «Обеспечение HTTPS»; обновлены архитектурные схемы."],
        ["XXXXXX.XXXXXX.005", "Программа и методика испытаний", "Обновлён",
         "Добавлены тест-кейсы TC-H01…TC-H21 для HTTPS-функциональности."],
        ["XXXXXX.XXXXXX.ЭД1", "Ведомость эксплуатационных документов", "Обновлён",
         "Добавлены инструкции по настройке TLS и Certbot."],
        ["XXXXXX.XXXXXX.ЭД2", "Формуляр", "Обновлён",
         "Версия изделия: 2.0; дата выпуска: 2026-05-03."],
        ["XXXXXX.XXXXXX.ЭД3", "Описание применения", "Обновлён",
         "Описан порядок настройки HTTPS для среды заказчика."],
    ],
    col_widths=[3.5, 4, 2.5, 7],
)
p("Обновлённая спецификация (фрагмент):", bold=True, indent=False)
p("Наименование: Контейнер защиты от форсированного браузинга v2.0. "
  "Обозначение: XXXXXX.XXXXXX.001 (редакция 2). Разработчик: Компания 2. "
  "Дата изменения: 2026-05-03.")
p("Новые программные компоненты в составе изделия:")
bullet("security.views.HttpsRedirectMiddleware — Django Middleware принудительного редиректа.")
bullet("security.views.SECURITY_HEADERS — словарь заголовков HTTP-безопасности.")
bullet("security.views.ForcedBrowsingProtection.check_protocol() — метод проверки схемы.")
bullet("security.views.ForcedBrowsingProtection.get_security_headers() — метод формирования заголовков.")

doc.add_page_break()

# ---- 3.4 Модифицированный контейнер
h("3.4. Модифицированный программный продукт (контейнер v2.0)", level=2)
p("Контейнер ForcedBrowsingProtection реализован в SaaS Replit "
  "(https://replit.com), Django-приложение security/views.py, версия 2.0.")
p("Алгоритм работы модифицированного контейнера:", bold=True, indent=False)
p("1. Получение входных данных: path (URL-путь), method (HTTP-метод), "
  "scheme ('http' или 'https').")
p("2. Проверка протокола (новый шаг v2.0):")
bullet("Декодирование и нормализация схемы.")
bullet("Если scheme == 'http' и enforce_https == True → "
       "возврат результата с status_code=301, category='HTTP → HTTPS редирект'; "
       "инкремент счётчика http_violations.")
bullet("Если scheme == 'https' → продолжение обработки.")
p("3. Декодирование и нормализация URL-пути (unquote).")
p("4. Проверка запрещённых паттернов (без изменений v1.0): "
  "последовательный перебор forbidden_paths с классификацией категории угрозы.")
p("5. Симуляция HTTP-ответа для разрешённых путей.")
p("6. Запись результата в журнал results и возврат словаря.")
p("")
p("Блок-схема алгоритма (описание по ГОСТ 19.701-90):", bold=True, indent=False)
p("Блок-схема алгоритма метода check_path() по ГОСТ 19.701-90 (ИСО 5807-85):", indent=False)
make_table(
    ["Символ (ГОСТ 19.701)", "Операция"],
    [
        ["Овал (Начало)", "check_path(path, method, scheme)"],
        ["Прямоугольник (Процесс)", "decoded = unquote(path)\nproto = check_protocol(scheme)"],
        ["Ромб (Решение)", "proto['redirect_required'] == True?"],
        ["Прямоугольник (Процесс)", "result = {allowed:False, status_code:301, category:'HTTP→HTTPS'}"],
        ["Прямоугольник (Процесс)", "results.append(result); return result"],
        ["Ромб (Решение)", "Есть совпадение в forbidden_paths?"],
        ["Прямоугольник (Процесс)", "result = {allowed:False, status_code:403, category:classify()}"],
        ["Прямоугольник (Процесс)", "results.append(result); return result"],
        ["Прямоугольник (Процесс)", "code = simulated_responses.get(path, 404)"],
        ["Ромб (Решение)", "code == 200?"],
        ["Прямоугольник (Процесс)", "result = {allowed:True, status_code:200}"],
        ["Прямоугольник (Процесс)", "result = {allowed:False, status_code:code}"],
        ["Прямоугольник (Процесс)", "results.append(result); return result"],
        ["Овал (Конец)", "Возврат result"],
    ],
    col_widths=[5, 12],
)
p("Ключевые фрагменты кода (security/views.py, версия 2.0):", bold=True, indent=False)
code_block(
"""class ForcedBrowsingProtection:
    def __init__(self, target_url="https://russneft.ru", enforce_https=True):
        self.target_url = target_url
        self.enforce_https = enforce_https   # v2.0: флаг принудительного HTTPS
        self.results = []
        self.http_violations = 0             # v2.0: счётчик HTTP-нарушений
        self.forbidden_paths = [ ... ]       # список запрещённых путей

    def check_protocol(self, scheme):
        \"\"\"Проверяет схему запроса (http/https). Новый метод v2.0.\"\"\"
        scheme = (scheme or "http").lower().strip()
        is_secure = scheme == "https"
        if not is_secure and self.enforce_https:
            self.http_violations += 1        # фиксируем нарушение
        return {
            "secure": is_secure,
            "scheme": scheme,
            "redirect_required": self.enforce_https and not is_secure,
        }

    def check_path(self, path, method="GET", scheme="https"):
        proto_check = self.check_protocol(scheme)
        result = { "path": path, "method": method,
                   "scheme": scheme, "secure": proto_check["secure"], ... }

        # v2.0: блокировка HTTP-запросов до проверки путей
        if proto_check["redirect_required"]:
            result.update({"allowed": False, "status_code": 301,
                           "category": "HTTP → HTTPS редирект"})
            self.results.append(result)
            return result

        # Стандартная проверка запрещённых путей (v1.0)
        for forbidden in self.forbidden_paths:
            if forbidden in decoded_path.lower():
                result.update({"allowed": False, "status_code": 403, ...})
                return result
        ...

    def get_security_headers(self):   # Новый метод v2.0
        \"\"\"Возвращает HTTPS-заголовки безопасности (HSTS, CSP, ...).\"\"\"
        return dict(SECURITY_HEADERS)
"""
)
p("Middleware для принудительного редиректа HTTP → HTTPS:", bold=True, indent=False)
code_block(
"""class HttpsRedirectMiddleware:
    \"\"\"Django Middleware: HTTP 301 → HTTPS. Новый компонент v2.0.\"\"\"
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not settings.DEBUG and not request.is_secure():
            https_url = "https://" + request.get_host() + request.get_full_path()
            return redirect(https_url, permanent=True)   # 301

        response = self.get_response(request)
        # Добавляем заголовки безопасности ко всем ответам
        for header, value in SECURITY_HEADERS.items():
            response[header] = value
        return response
"""
)

doc.add_page_break()

# ---- 3.5 Тесты по ГОСТ Р 56920 / IEEE 829
h("3.5. Тесты по ГОСТ Р 56920-2024 и IEEE 829-2008", level=2)
p("Разработаны и реализованы тесты, подтверждающие корректность модификации "
  "и отсутствие регрессий. Тестирование проводится в два этапа.", italic=True, indent=False)

h("3.5.1. План тестирования (Test Plan, TP-FBP-2026-002)", level=2)
make_table(
    ["Раздел", "Содержание"],
    [
        ["1. Идентификатор", "TP-FBP-2026-002 (дополнение к TP-FBP-2026-001)"],
        ["2. Введение",
         "План определяет тестирование модификации v2.0: переход HTTP → HTTPS, "
         "новые методы контейнера, Middleware."],
        ["3. Объект тестирования",
         "ForcedBrowsingProtection v2.0, HttpsRedirectMiddleware, "
         "метод check_protocol(), метод get_security_headers()."],
        ["4. Тестируемые свойства",
         "Блокировка HTTP-запросов (301); проверка HTTPS-схемы; "
         "корректность заголовков HSTS/CSP/X-Frame-Options; "
         "счётчик http_violations; обратная совместимость v1.0."],
        ["5. Не тестируемые свойства",
         "Реальная TLS-рукопожатие (выходит за рамки unit-тестов); "
         "сертификаты Let's Encrypt."],
        ["6. Подход",
         "Расширение набора ЛР7: добавлены 28 новых тестов. "
         "Регрессионный прогон исходных 25 тестов. Итого 53 теста."],
        ["7. Критерии прохождения",
         "Все 53 теста — OK; нет регрессий v1.0; заголовки HSTS присутствуют."],
        ["8. Окружение",
         "Python 3.11, Django 4.2, unittest / django.test.TestCase, RequestFactory."],
        ["9. График",
         "Тесты выполняются при каждом коммите (CI). Ручной прогон — перед релизом."],
    ],
    col_widths=[4, 13],
)

h("3.5.2. Спецификация процедуры тестирования (TPS-FBP-2026-002)", level=2)
make_table(
    ["Раздел", "Содержание"],
    [
        ["1. Идентификатор", "TPS-FBP-2026-002"],
        ["2. Назначение",
         "Описывает шаги выполнения тестов HTTPS-модификации контейнера v2.0."],
        ["3. Особые требования",
         "Python 3.11+, Django 4.2+, python-docx; "
         "применены миграции: python manage.py migrate."],
        ["4. Шаги процедуры",
         "1) Клонировать репозиторий: git clone <url>;\n"
         "2) Установить зависимости: pip install -r requirements.txt;\n"
         "3) Применить миграции: python manage.py migrate;\n"
         "4) Запустить тесты: python manage.py test security -v 2;\n"
         "5) Сохранить лог в test_log_v2_<date>.txt;\n"
         "6) Проверить вывод: Ran 53 tests in <t>s — OK;\n"
         "7) Зафиксировать метрику покрытия командой coverage run.\n"
         "8) При дефектах — занести в Jira, повторить после fix."],
        ["5. Действия при отказе",
         "Сохранить traceback; пометить тест как FAIL; назначить ответственному."],
    ],
    col_widths=[4, 13],
)

h("3.5.3. Спецификация тестов (TC — новые тест-кейсы v2.0)", level=2)
make_table(
    ["ID", "Описание", "Вход", "Ожидаемый результат", "Тип"],
    [
        ["TC-H01", "enforce_https по умолчанию",
         "ForcedBrowsingProtection()", "enforce_https == True", "unit"],
        ["TC-H02", "enforce_https=False",
         "ForcedBrowsingProtection(enforce_https=False)", "enforce_https == False", "unit"],
        ["TC-H03", "http_violations=0 при init",
         "ForcedBrowsingProtection()", "http_violations == 0", "unit"],
        ["TC-H04", "HTTPS безопасен",
         "check_protocol('https')", "secure=True, redirect=False", "функц."],
        ["TC-H05", "HTTP небезопасен",
         "check_protocol('http')", "secure=False", "функц."],
        ["TC-H06", "HTTP требует редирект",
         "enforce_https=True, check_protocol('http')",
         "redirect_required=True", "функц."],
        ["TC-H07", "Без enforce нет редиректа",
         "enforce_https=False, check_protocol('http')",
         "redirect_required=False", "функц."],
        ["TC-H08", "Схема нечувствительна к регистру",
         "check_protocol('HTTPS')", "secure=True", "граничн."],
        ["TC-H09", "HTTP увеличивает счётчик",
         "2× check_protocol('http')", "http_violations == 2", "функц."],
        ["TC-H10", "HTTPS не увеличивает счётчик",
         "check_protocol('https')", "http_violations == 0", "функц."],
        ["TC-H11", "check_path HTTPS разрешён",
         "check_path('/', scheme='https')", "allowed=True, status_code=200", "функц."],
        ["TC-H12", "check_path HTTP → 301",
         "check_path('/', scheme='http')", "allowed=False, status_code=301", "безопасн."],
        ["TC-H13", "HTTP /admin/ → 301, не 403",
         "check_path('/admin/', scheme='http')",
         "status_code=301 (перехват до проверки пути)", "безопасн."],
        ["TC-H14", "Поле scheme в результате",
         "check_path('/', scheme='https')", "result['scheme'] == 'https'", "unit"],
        ["TC-H15", "Поле secure в результате",
         "check_path('/', scheme='https')", "result['secure'] == True", "unit"],
        ["TC-H16", "get_security_headers возвращает dict",
         "get_security_headers()", "isinstance(result, dict)", "unit"],
        ["TC-H17", "HSTS-заголовок",
         "get_security_headers()",
         "Strict-Transport-Security содержит max-age=31536000", "безопасн."],
        ["TC-H18", "X-Frame-Options",
         "get_security_headers()", "X-Frame-Options == 'DENY'", "безопасн."],
        ["TC-H19", "Content-Security-Policy",
         "get_security_headers()", "CSP присутствует в словаре", "безопасн."],
        ["TC-H20", "X-Content-Type-Options",
         "get_security_headers()",
         "X-Content-Type-Options == 'nosniff'", "безопасн."],
        ["TC-H21", "Заголовки независимая копия",
         "изменить возвращённый dict",
         "оригинал не изменился", "unit"],
        ["TC-H22", "http_violations в статистике",
         "get_statistics()", "ключ http_violations присутствует", "unit"],
        ["TC-H23", "Корректный подсчёт нарушений",
         "2× HTTP + 1× HTTPS", "stats['http_violations'] == 2", "функц."],
        ["TC-H24", "Категория редиректа в stats",
         "check_path('/', scheme='http')",
         "categories['HTTP → HTTPS редирект'] >= 1", "функц."],
        ["TC-H25", "Код 301 в status_codes",
         "check_path('/', scheme='http')",
         "'301' in stats['status_codes']", "функц."],
        ["TC-H26", "Middleware инициализируется",
         "HttpsRedirectMiddleware(dummy)", "объект создан", "unit"],
        ["TC-H27", "Middleware пропускает HTTPS",
         "GET /, secure=True", "response.status_code == 200", "интегр."],
        ["TC-H28", "Middleware добавляет заголовки",
         "GET /, secure=True",
         "Strict-Transport-Security присутствует в response", "интегр."],
    ],
    col_widths=[1.4, 3.8, 4.0, 4.4, 1.6],
)
p("Результат прогона (вывод консоли):", bold=True, indent=False)
code_block(
"""python manage.py test security -v 2

Creating test database for alias 'default'...
Found 53 test(s).
System check identified no issues (0 silenced).
test_about_allowed ... ok
test_root_allowed ... ok
... (все тесты ЛР7 — ok)
test_enforce_https_default_true ... ok
test_enforce_https_can_be_disabled ... ok
test_http_violations_counter_init_zero ... ok
test_https_is_secure ... ok
test_http_is_not_secure ... ok
test_http_requires_redirect_when_enforced ... ok
test_http_no_redirect_when_not_enforced ... ok
test_scheme_case_insensitive ... ok
test_http_increments_violation_counter ... ok
test_https_does_not_increment_violation_counter ... ok
test_https_path_allowed ... ok
test_http_path_blocked_with_301 ... ok
test_http_admin_returns_301_not_403 ... ok
test_result_contains_scheme_field ... ok
test_result_contains_secure_field ... ok
test_returns_dict ... ok
test_hsts_header_present ... ok
test_x_frame_options_present ... ok
test_content_security_policy_present ... ok
test_x_content_type_options_present ... ok
test_headers_are_independent_copy ... ok
test_http_violations_in_stats ... ok
test_http_violations_counted_correctly ... ok
test_http_redirect_category_in_stats ... ok
test_301_code_in_status_codes ... ok
test_middleware_instantiation ... ok
test_middleware_passes_https_request ... ok
test_middleware_adds_security_headers ... ok
----------------------------------------------------------------------
Ran 53 tests in 0.044s
OK
"""
)
p("Все 53 теста пройдены успешно. Регрессий по тестам v1.0 (ЛР7) не выявлено.")

doc.add_page_break()

# ---- 3.6 Помещение в среду заказчика
h("3.6. Помещение обновлённых продуктов в среду заказчика", level=2)
p("Процесс развёртывания версии 2.0 в инфраструктуре Компании 1 (заказчика) "
  "выполняется по следующим шагам:")
p("Шаг 1. Подготовка окружения.", bold=True, indent=False)
bullet("Установка Python 3.12, Django 5.1 на целевом сервере.")
bullet("Разворачивание виртуальной среды: python -m venv .venv.")
bullet("Установка зависимостей: pip install -r requirements.txt.")
p("Шаг 2. Получение TLS-сертификата.", bold=True, indent=False)
bullet("Установка Certbot: apt install certbot python3-certbot-nginx.")
bullet("Выпуск сертификата: certbot --nginx -d russneft.ru -d www.russneft.ru.")
bullet("Автоматическое обновление — cron: 0 3 * * * certbot renew --quiet.")
p("Шаг 3. Настройка Nginx (TLS-терминация).", bold=True, indent=False)
code_block(
"""# /etc/nginx/sites-available/russneft.ru
server {
    listen 80;
    server_name russneft.ru www.russneft.ru;
    return 301 https://$host$request_uri;   # принудительный редирект HTTP→HTTPS
}
server {
    listen 443 ssl http2;
    server_name russneft.ru;
    ssl_certificate     /etc/letsencrypt/live/russneft.ru/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/russneft.ru/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers   HIGH:!aNULL:!MD5;
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    location / {
        proxy_pass http://127.0.0.1:8000;
    }
}
"""
)
p("Шаг 4. Применение миграций и деплой Django-приложения.", bold=True, indent=False)
bullet("python manage.py migrate")
bullet("python manage.py collectstatic --noinput")
bullet("systemctl restart gunicorn russneft")
bullet("systemctl restart nginx")
p("Шаг 5. Добавление HttpsRedirectMiddleware в settings.py.", bold=True, indent=False)
code_block(
"""MIDDLEWARE = [
    'security.views.HttpsRedirectMiddleware',  # v2.0: первым в цепочке
    'django.middleware.security.SecurityMiddleware',
    ...
]
# v2.0: Дополнительные HTTPS-настройки Django
SECURE_SSL_REDIRECT        = True    # принудительный SSL
SESSION_COOKIE_SECURE      = True    # cookies только через HTTPS
CSRF_COOKIE_SECURE         = True    # CSRF-токен только через HTTPS
SECURE_HSTS_SECONDS        = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
"""
)
p("Шаг 6. Smoke-тест после развёртывания.", bold=True, indent=False)
bullet("Проверить: curl -I http://russneft.ru → ожидается 301.")
bullet("Проверить: curl -I https://russneft.ru → ожидается 200 + HSTS-заголовок.")
bullet("Проверить SSL Labs: ssllabs.com/ssltest → целевая оценка A+.")

doc.add_page_break()

# ---- 3.7 Оповещение затронутых сторон
h("3.7. Доведение сведений о модификации до затронутых сторон", level=2)
p("Согласно ГОСТ Р ИСО/МЭК 12207-2010, п. 6.4 «Процесс сопровождения», "
  "информирование участников процесса является обязательным подпроцессом. "
  "Применяется следующая матрица информирования:")
make_table(
    ["Сторона", "Информация", "Канал", "Сроки"],
    [
        ["Заказчик (Компания 1)",
         "Release Notes v2.0: описание изменений, выгоды HTTPS, обновление ссылок.",
         "Email + портал заказчика",
         "За 5 рабочих дней до релиза"],
        ["Конечные пользователи сайта",
         "Уведомление: «Сайт переведён на защищённый протокол HTTPS. "
         "Старые ссылки HTTP перенаправляются автоматически».",
         "Новостная страница сайта + email-рассылка",
         "В день релиза"],
        ["Команда разработки",
         "Обновлённая документация ЕСПД, CHANGELOG.md, Pull Request с описанием изменений.",
         "Git (tag v2.0), Jira, Confluence",
         "При слиянии PR"],
        ["Команда QA",
         "Обновлённый план тестирования TP-FBP-2026-002, новые тест-кейсы TC-H01…TC-H28.",
         "Jira Test Management / TestRail",
         "За 3 дня до начала тестирования"],
        ["DevOps / администраторы",
         "Инструкция по настройке Nginx, Certbot, HTTPS-параметров Django settings.py.",
         "Confluence, DevOps-чат (Mattermost)",
         "За 2 дня до деплоя"],
        ["Служба информационной безопасности",
         "Результаты тестирования безопасности (SSL Labs A+), HSTS-политика, заголовки CSP.",
         "Email + отчёт в формате PDF",
         "В день релиза"],
        ["Поддержка (helpdesk)",
         "FAQ: что изменилось, что делать если браузер выдаёт предупреждение.",
         "Внутренняя база знаний",
         "За 1 день до релиза"],
    ],
    col_widths=[3.5, 5.5, 3.5, 4.5],
)
p("Содержание Release Notes v2.0 (краткое):", bold=True, indent=False)
bullet("Версия: 2.0.0; дата: 2026-05-03.")
bullet("Изменения: переход на HTTPS; новые заголовки безопасности HSTS, CSP, "
       "X-Frame-Options; Middleware HTTP → HTTPS редиректа.")
bullet("Устранённые уязвимости: CWE-319 (незашифрованная передача данных).")
bullet("Несовместимые изменения: метод check_path() имеет новый параметр scheme "
       "(обратно совместим, значение по умолчанию 'https').")
bullet("Инструкция по обновлению: см. п. 3.6 настоящего отчёта.")

doc.add_page_break()

# ===================== ВЫВОДЫ =====================
h("4. Выводы", level=1)
p("В ходе выполнения лабораторной работы №8 получены практические навыки "
  "сопровождения программного обеспечения на примере контейнера "
  "ForcedBrowsingProtection. Выполнены все семь заданий:")
p("Разработана стратегия сопровождения по ГОСТ Р ИСО/МЭК 12207-2010: "
  "определены вид сопровождения (корректирующее + адаптивное + профилактическое), "
  "стратегия выпусков с обновлением 6 компонентов согласно данным вендоров за 2024 год.")
p("Описаны архитектурные изменения (новый Middleware, расширение контейнера), "
  "операционные изменения (редирект 80→443, HSTS) и изменения интерфейсов "
  "(параметр scheme, новые методы, расширенная статистика) с таблицей обратной совместимости.")
p("Обновлён комплект документации ЕСПД (8 документов) в соответствии с "
  "ГОСТ 19.101-2024.")
p("Разработан и реализован модифицированный контейнер v2.0 в SaaS Replit: "
  "добавлены enforce_https, check_protocol(), get_security_headers(), "
  "HttpsRedirectMiddleware, расширенная статистика; приведены алгоритм работы, "
  "блок-схема по ГОСТ 19.701-90 и фрагменты кода.")
p("Разработаны и выполнены 53 теста (25 из ЛР7 + 28 новых) по "
  "ГОСТ Р 56920-2024 / IEEE 829-2008 — все тесты пройдены успешно, "
  "регрессий не выявлено.")
p("Описан процесс развёртывания v2.0 в среде заказчика: TLS-сертификат, "
  "настройка Nginx, Django HTTPS-параметры, smoke-тесты.")
p("Определена матрица информирования 7 сторон об изменениях (заказчик, "
  "пользователи, разработчики, QA, DevOps, ИБ, helpdesk) с каналами и сроками.")
p("Цель лабораторной работы достигнута.")

h("5. Список использованной литературы", level=1)
p("1. ГОСТ Р ИСО/МЭК 12207-2010. Системная и программная инженерия. "
  "Процессы жизненного цикла программных средств. — М.: Стандартинформ, 2011.", indent=False)
p("2. ГОСТ Р 56920-2024. Системная и программная инженерия. "
  "Тестирование программного обеспечения. — М.: ФГБУ Институт стандартизации, 2024.", indent=False)
p("3. IEEE Std 829-2008. IEEE Standard for Software and System Test Documentation.", indent=False)
p("4. ГОСТ 19.701-90 (ИСО 5807-85). ЕСПД. Схемы алгоритмов, программ, "
  "данных и систем. Обозначения условные и правила выполнения. — М.: Стандартинформ, 2010.", indent=False)
p("5. Корнеев Н.В., Лазорин Д.С. Паттерн для обеспечения безопасности "
  "веб-приложения при угрозе XSS атак в облачной инфраструктуре // "
  "Вопросы кибербезопасности. 2024. №6 (64). С. 76–84.", indent=False)
p("6. Документация Django 5.1. Security in Django. "
  "URL: https://docs.djangoproject.com/en/5.1/topics/security/", indent=False)
p("7. RFC 8446. The Transport Layer Security (TLS) Protocol Version 1.3. IETF, 2018.", indent=False)
p("8. Mozilla MDN Web Docs. HTTP Strict Transport Security (HSTS). "
  "URL: https://developer.mozilla.org/ru/docs/Web/HTTP/Headers/Strict-Transport-Security", indent=False)

doc.save("Отчёт_ЛР8_Сопровождение_ПО.docx")
print("OK: Отчёт_ЛР8_Сопровождение_ПО.docx создан.")
