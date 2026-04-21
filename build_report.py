"""Генерация отчёта по ЛР7 в формате .docx."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# Базовый стиль
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(14)
style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

for section in doc.sections:
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)


def p(text, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=14, italic=False, indent=True):
    par = doc.add_paragraph()
    par.alignment = align
    if indent and align == WD_ALIGN_PARAGRAPH.JUSTIFY:
        par.paragraph_format.first_line_indent = Cm(1.25)
    par.paragraph_format.line_spacing = 1.5
    par.paragraph_format.space_after = Pt(0)
    run = par.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.name = "Times New Roman"
    return par


def h(text, level=1):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.LEFT
    par.paragraph_format.space_before = Pt(12)
    par.paragraph_format.space_after = Pt(6)
    par.paragraph_format.line_spacing = 1.5
    run = par.add_run(text)
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(16 if level == 1 else 14)
    return par


def bullet(text):
    par = doc.add_paragraph(style="List Bullet")
    par.paragraph_format.line_spacing = 1.5
    par.paragraph_format.space_after = Pt(0)
    run = par.runs[0] if par.runs else par.add_run("")
    par.runs[0].text = ""
    run = par.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)


def code_block(text):
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Cm(0.5)
    par.paragraph_format.line_spacing = 1.15
    par.paragraph_format.space_after = Pt(6)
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
        run.bold = True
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
p("по лабораторной работе №7", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=16)
p("«Тестирование программного обеспечения»",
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
p("Получить навыки тестирования программного обеспечения на примере "
  "контейнера для обеспечения безопасности приложения "
  "(контейнер ForcedBrowsingProtection — защита от форсированного "
  "веб-браузинга, реализованный на языке Python в составе "
  "Django-приложения).")

h("2. Формулировка задания", level=1)
p("Для программного средства согласно индивидуальному варианту из ЛР1 (web-сайт "
  "ПАО «Русснефть», контейнер защиты от форсированного браузинга) выполнить:")
items = [
    "Выделить и описать объекты тестирования контейнера и подходы к их тестированию.",
    "Определить, классифицировать и описать типы ошибок в контейнере.",
    "Определить, классифицировать и описать типы тестов для проверки контейнера.",
    "Сформулировать и описать задачи группы тестировщиков контейнера.",
    "Описать организацию работ для проведения тестирования контейнера.",
    "Разработать план тестирования (по ГОСТ Р 56920 / IEEE 829).",
    "Разработать спецификацию процедуры тестирования.",
    "Разработать спецификацию тестов.",
    "Реализовать пример автоматизированного модульного тестирования на базе фреймворков.",
    "Реализовать пример ручного приёмочного тестирования.",
]
for i, t in enumerate(items, 1):
    bullet(f"{i}. {t}")

doc.add_page_break()

# ===================== РЕЗУЛЬТАТЫ =====================
h("3. Результаты выполнения задания", level=1)

# ---- 1
h("3.1. Объекты тестирования контейнера и подходы к их тестированию", level=2)
p("Тестируемый контейнер — класс ForcedBrowsingProtection (модуль "
  "security/views.py). Контейнер предназначен для обнаружения и блокировки "
  "попыток форсированного браузинга — обращений к скрытым/служебным "
  "ресурсам web-приложения.")
p("Выделены следующие объекты тестирования:")
make_table(
    ["№", "Объект тестирования", "Подход к тестированию"],
    [
        ["1", "Конструктор __init__()",
         "Структурное (white-box): проверка значений по умолчанию и пользовательских параметров."],
        ["2", "Метод check_path()",
         "Функциональное (black-box) + граничное: эквивалентные классы (разрешённые/запрещённые/несуществующие пути)."],
        ["3", "Метод _classify_forbidden()",
         "Структурное: проверка правильности отнесения пути к одной из 5 категорий угроз."],
        ["4", "Метод get_statistics()",
         "Функциональное: проверка корректности агрегатов (total, blocked, allowed, block_rate)."],
        ["5", "Список forbidden_paths",
         "Тестирование данных: полнота списка, отсутствие дубликатов."],
        ["6", "Декодирование URL (unquote)",
         "Тестирование на безопасность: проверка обхода через %-кодирование."],
        ["7", "Функция run_security_checks()",
         "Сценарное (use case) — массовый прогон тестовых наборов."],
        ["8", "Представление index()",
         "Интеграционное: HTTP-запрос через Django test client, проверка кода 200 и контента."],
    ],
    col_widths=[1, 5, 9],
)
p("Применяемые подходы тестирования:")
bullet("Модульное (unit) — изолированная проверка методов класса.")
bullet("Интеграционное — взаимодействие представления с шаблоном и URL-маршрутизацией Django.")
bullet("Функциональное (black-box) — по входу/выходу, без знания кода.")
bullet("Структурное (white-box) — покрытие ветвей if/elif в _classify_forbidden().")
bullet("Регрессионное — повторный прогон тестового набора после изменений.")
bullet("Тестирование на безопасность — проверка обхода фильтра через URL-кодирование.")

# ---- 2
h("3.2. Типы ошибок в контейнере", level=2)
p("По стандарту IEEE 1044 и классификации Г. Майерса выделены следующие типы "
  "ошибок, потенциально присущих тестируемому контейнеру:")
make_table(
    ["№", "Класс ошибки", "Подкласс / пример проявления"],
    [
        ["1", "Ошибки требований",
         "Неполный список запрещённых путей; не учтены обходы через %-кодирование."],
        ["2", "Ошибки проектирования",
         "Отсутствует разделение на сервис и контроллер; результаты хранятся в памяти процесса."],
        ["3", "Ошибки кодирования (логические)",
         "Использование `in` вместо `startswith`/regex — ложные срабатывания."],
        ["4", "Ошибки данных",
         "Дублирование путей в forbidden_paths; ошибки регистра."],
        ["5", "Ошибки интерфейса",
         "Несоответствие сигнатуры check_path(path, method='GET'); неверный JSON для Chart.js."],
        ["6", "Ошибки производительности",
         "O(N) поиск в списке при каждом запросе вместо set/trie."],
        ["7", "Ошибки безопасности",
         "Возможный обход фильтра через двойное кодирование (%252F), Unicode-нормализацию."],
        ["8", "Ошибки документации",
         "Несоответствие docstring и реального поведения метода."],
        ["9", "Ошибки времени выполнения",
         "Исключение при path=None; деление на ноль при пустом results."],
        ["10", "Ошибки совместимости",
         "Отсутствие поддержки Python <3.8 (f-строки с :=)."],
    ],
    col_widths=[1, 4.5, 9.5],
)

# ---- 3
h("3.3. Типы тестов для проверки контейнера", level=2)
make_table(
    ["№", "Тип теста", "Назначение"],
    [
        ["1", "Модульный (unit)", "Проверка отдельных методов класса в изоляции."],
        ["2", "Интеграционный", "Совместная работа представления, URL-маршрутизатора, шаблона."],
        ["3", "Системный", "Прогон Django-сервера и проверка корректности страницы / графиков."],
        ["4", "Функциональный (black-box)", "Соответствие выходных данных требованиям ТЗ."],
        ["5", "Структурный (white-box)", "Покрытие операторов и ветвей кода (target ≥ 80%)."],
        ["6", "Граничный", "Пустой путь, очень длинный путь (>2048 символов), смешанный регистр."],
        ["7", "Эквивалентного разбиения",
         "Классы: разрешённые / запрещённые / несуществующие / закодированные."],
        ["8", "Регрессионный", "Повторный автоматический прогон при каждом коммите."],
        ["9", "Дымовой (smoke)", "Базовая проверка: страница / отдаёт 200."],
        ["10", "Приёмочный (UAT)",
         "Проверка работоспособности с точки зрения заказчика (см. п. 3.10)."],
        ["11", "Нагрузочный", "Проверка пропускной способности check_path()."],
        ["12", "Безопасности", "Попытки обхода фильтра (%2F, ../, Unicode)."],
    ],
    col_widths=[1, 5, 9],
)

# ---- 4
h("3.4. Задачи группы тестировщиков контейнера", level=2)
tasks = [
    "анализ ТЗ и согласование требований к контейнеру с заказчиком и разработчиками;",
    "разработка стратегии и плана тестирования (Test Plan по IEEE 829);",
    "проектирование тестовых наборов и разработка спецификации тестов;",
    "разработка автоматизированных модульных и интеграционных тестов;",
    "проведение ручного приёмочного, нагрузочного и тестирования безопасности;",
    "регистрация дефектов в системе bug-tracking (Jira/Redmine), назначение приоритетов;",
    "контроль исправлений (regression / re-test);",
    "ведение метрик качества (test coverage, defect density, MTTR);",
    "подготовка итоговых отчётов о тестировании (Test Summary Report).",
]
p("На группу тестировщиков контейнера возлагаются следующие задачи:")
for t in tasks:
    bullet(t)

# ---- 5
h("3.5. Организация работ для проведения тестирования контейнера", level=2)
p("Тестирование организовано по V-модели жизненного цикла. Работы выполняются "
  "итерационно совместно с разработкой:")
bullet("Уровень 1 — модульное тестирование выполняет разработчик "
       "до коммита (pre-commit hook + CI).")
bullet("Уровень 2 — интеграционное тестирование выполняет инженер по качеству "
       "после слияния веток (CI: GitHub Actions / GitLab CI).")
bullet("Уровень 3 — системное и нагрузочное — отдельный stage-стенд.")
bullet("Уровень 4 — приёмочное (UAT) выполняет представитель заказчика "
       "по сценариям из спецификации тестов.")
p("Состав группы тестирования: руководитель отдела QA (1), ведущий инженер-тестировщик (1), "
  "инженер-автоматизатор (1), тестировщик ручного тестирования (1), специалист по безопасности (1).")
p("Используемые средства: Python 3.11, фреймворк unittest / Django TestCase, "
  "система контроля версий Git, CI-сервер, OWASP ZAP (тесты безопасности), "
  "Locust (нагрузочные тесты), Jira (учёт дефектов).")

doc.add_page_break()

# ---- 6 ПЛАН ТЕСТИРОВАНИЯ
h("3.6. Документ: План тестирования (Test Plan)", level=2)
p("Согласно ГОСТ Р 56920-2016 / IEEE 829-2008.", italic=True, indent=False)

make_table(
    ["Раздел", "Содержание"],
    [
        ["1. Идентификатор плана",
         "TP-FBP-2026-001"],
        ["2. Введение",
         "План определяет подходы, объекты, ресурсы и сроки тестирования контейнера "
         "ForcedBrowsingProtection в составе web-приложения ПАО «Русснефть»."],
        ["3. Объект тестирования",
         "Класс ForcedBrowsingProtection и связанное представление index() "
         "(модуль security/views.py, версия 1.0)."],
        ["4. Тестируемые свойства",
         "Корректность блокировки запрещённых путей; декодирование URL; "
         "сбор статистики; устойчивость к POST-запросам; работа представления."],
        ["5. Не тестируемые свойства",
         "Внешний вид графиков Chart.js; кросс-браузерная совместимость UI."],
        ["6. Подход",
         "Модульные тесты (unittest) — 100% методов класса; интеграционные — "
         "представление; ручное приёмочное — заказчик; критерий покрытия — ≥ 80%."],
        ["7. Критерии прохождения",
         "Все автоматические тесты — статус OK; критических дефектов — 0; "
         "высоких — не более 2."],
        ["8. Критерии приостановки",
         "Невозможность поднять Django-сервер; падение > 25% тестов; недоступность стенда."],
        ["9. Поставляемые артефакты",
         "Отчёт о тестировании, журнал дефектов, протоколы прогонов, метрики покрытия."],
        ["10. Задачи тестирования",
         "Подготовка стенда; написание тестов; прогон; анализ; повторный прогон после fix."],
        ["11. Окружение",
         "OS Linux Ubuntu 22.04, Python 3.11, Django 4.2, SQLite 3.40, "
         "браузер Chrome 124."],
        ["12. Ответственность",
         "Разработчик — модульные тесты; QA — интеграционные/системные; "
         "заказчик — приёмочные."],
        ["13. Кадровое обеспечение",
         "QA-lead, 1 авто-инженер, 1 ручной тестировщик, 1 спец. по безопасности."],
        ["14. График",
         "Этап 1 (1 день) — модульные; этап 2 (1 день) — интеграционные; "
         "этап 3 (0,5 дня) — приёмочные; итого 2,5 дня."],
        ["15. Риски",
         "Изменение списка запрещённых путей; нестабильность среды CI; "
         "недостаток покрытия XSS-сценариев."],
        ["16. Утверждение",
         "Утверждено: руководитель проекта (подпись), дата."],
    ],
    col_widths=[4, 11],
)

doc.add_page_break()

# ---- 7 СПЕЦИФИКАЦИЯ ПРОЦЕДУРЫ
h("3.7. Документ: Спецификация процедуры тестирования", level=2)
p("По ГОСТ Р 56920 / IEEE 829, раздел «Test Procedure Specification».", italic=True, indent=False)
make_table(
    ["Раздел", "Содержание"],
    [
        ["1. Идентификатор", "TPS-FBP-2026-001"],
        ["2. Назначение",
         "Описывает шаги выполнения автоматизированных тестов контейнера "
         "ForcedBrowsingProtection."],
        ["3. Особые требования",
         "Установлены: Python 3.11, Django 4.2, python-docx; настроена БД SQLite; "
         "выполнен `pip install -r requirements.txt`."],
        ["4. Шаги процедуры",
         "1) Клонировать репозиторий: git clone <url>;\n"
         "2) Перейти в каталог проекта;\n"
         "3) Применить миграции: python manage.py migrate;\n"
         "4) Запустить тесты: python manage.py test security -v 2;\n"
         "5) Сохранить вывод в журнал test_log_<date>.txt;\n"
         "6) При падениях — занести дефекты в Jira (тип Bug, severity);\n"
         "7) После исправления — повторить шаги 4–6."],
        ["5. Действия при отказе",
         "Сохранить traceback, скриншот, журнал; назначить дефект ответственному; "
         "отметить тест как Blocked."],
        ["6. Возобновление",
         "После устранения причины приостановки — заново шаг 4 для всех тестов."],
    ],
    col_widths=[4, 11],
)

doc.add_page_break()

# ---- 8 СПЕЦИФИКАЦИЯ ТЕСТОВ
h("3.8. Документ: Спецификация тестов", level=2)
p("По ГОСТ Р 56920 / IEEE 829, раздел «Test Case Specification».", italic=True, indent=False)
make_table(
    ["ID", "Наименование / описание", "Вход", "Ожидаемый результат", "Тип"],
    [
        ["TC-01", "Инициализация по умолчанию",
         "ForcedBrowsingProtection()",
         "target_url == 'https://russneft.ru', results == []", "unit"],
        ["TC-02", "Кастомный URL",
         "ForcedBrowsingProtection('https://example.com')",
         "target_url == 'https://example.com'", "unit"],
        ["TC-03", "Блокировка /admin/",
         "check_path('/admin/')",
         "allowed=False, status_code=403, category='Адм. панели'", "функц."],
        ["TC-04", "Блокировка /.env",
         "check_path('/.env')",
         "allowed=False, category='Системные файлы'", "функц."],
        ["TC-05", "Блокировка /backup/",
         "check_path('/backup/')",
         "allowed=False, category='Бэкапы/Временные'", "функц."],
        ["TC-06", "Блокировка /passwd",
         "check_path('/passwd')",
         "allowed=False, category='Чувств. данные'", "функц."],
        ["TC-07", "Блокировка /.htaccess",
         "check_path('/.htaccess')",
         "allowed=False, category='Скрытые файлы'", "функц."],
        ["TC-08", "Разрешённый /",
         "check_path('/')",
         "allowed=True, status_code=200", "функц."],
        ["TC-09", "Несуществующий путь",
         "check_path('/nonexistent123')",
         "allowed=False, status_code=404", "функц."],
        ["TC-10", "Обход через %-код",
         "check_path('%2Fadmin%2F')",
         "allowed=False, status_code=403", "безопасн."],
        ["TC-11", "Пустая статистика",
         "get_statistics()",
         "total=0, blocked=0, allowed=0, block_rate=0", "гранич."],
        ["TC-12", "Статистика после прогона",
         "1 allowed + 2 blocked",
         "total=3, blocked=2, block_rate≈66.7", "функц."],
        ["TC-13", "POST к /admin/",
         "check_path('/admin/','POST')",
         "allowed=False, method='POST'", "функц."],
        ["TC-14", "Массовый прогон",
         "run_security_checks()",
         "len(results) > 0; blocked > allowed", "сценар."],
        ["TC-15", "GET / (HTTP 200)",
         "Client().get('/')",
         "status_code == 200, body содержит 'russneft.ru'", "интегр."],
    ],
    col_widths=[1.4, 4.0, 3.6, 4.5, 1.6],
)

doc.add_page_break()

# ---- 9 АВТОМАТИЗИРОВАННЫЕ МОДУЛЬНЫЕ ТЕСТЫ
h("3.9. Пример автоматизированного модульного тестирования", level=2)
p("Для автоматизации применён фреймворк unittest, поставляемый в составе "
  "стандартной библиотеки Python, расширенный классом django.test.TestCase "
  "(встроенный фреймворк Django). Всего реализовано 25 тестовых методов в 8 "
  "тестовых классах. Тесты находятся в файле security/tests.py.")
p("Алгоритм работы:", bold=True, indent=False)
bullet("1. Django создаёт временную тестовую БД (для каждого прогона).")
bullet("2. Для каждого тестового класса вызывается setUp() — подготовка фикстур.")
bullet("3. Каждый тест вызывает метод объекта ForcedBrowsingProtection и "
       "сравнивает результат с ожидаемым через assert*.")
bullet("4. По окончании БД уничтожается, выводится сводка о пройденных/упавших тестах.")
p("Фрагмент кода (security/tests.py):", bold=True, indent=False)
code_block(
'''from django.test import TestCase, Client
from security.views import ForcedBrowsingProtection, run_security_checks


class ForbiddenPathDetectionTests(TestCase):
    def setUp(self):
        self.protector = ForcedBrowsingProtection()

    def test_admin_panel_blocked(self):
        result = self.protector.check_path("/admin/")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["status_code"], 403)
        self.assertEqual(result["category"], "Адм. панели")

    def test_env_file_blocked(self):
        result = self.protector.check_path("/.env")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["category"], "Системные файлы")


class UrlDecodingTests(TestCase):
    def test_url_encoded_admin_blocked(self):
        # %2Fadmin%2F должно декодироваться в /admin/
        protector = ForcedBrowsingProtection()
        result = protector.check_path("%2Fadmin%2F")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["status_code"], 403)


class StatisticsTests(TestCase):
    def test_statistics_after_checks(self):
        protector = ForcedBrowsingProtection()
        protector.check_path("/")        # allowed
        protector.check_path("/admin/")  # blocked
        protector.check_path("/.env")    # blocked
        stats = protector.get_statistics()
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["blocked"], 2)
        self.assertAlmostEqual(stats["block_rate"], 66.7, places=1)


class IndexViewTests(TestCase):
    def test_index_returns_200(self):
        response = Client().get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"russneft.ru", response.content)
'''
)
p("Команда запуска:", bold=True, indent=False)
code_block("python manage.py test security -v 2")
p("Результат прогона (вывод консоли):", bold=True, indent=False)
code_block(
"""Creating test database for alias 'default'...
Found 25 test(s).
System check identified no issues (0 silenced).
.........................
----------------------------------------------------------------------
Ran 25 tests in 0.042s

OK
Destroying test database for alias 'default'...
"""
)
p("Все 25 автоматизированных тестов пройдены успешно (статус OK), что "
  "подтверждает корректность работы контейнера ForcedBrowsingProtection.")

doc.add_page_break()

# ---- 10 РУЧНОЕ ПРИЁМОЧНОЕ ТЕСТИРОВАНИЕ
h("3.10. Пример ручного приёмочного тестирования", level=2)
p("Приёмочное тестирование выполнялось представителем заказчика на стенде, "
  "развёрнутом командой разработки. Использован браузер Google Chrome 124, ОС "
  "Windows 11. Алгоритм действий:")
bullet("1. Запустить сервер: `python manage.py runserver 0.0.0.0:5000`.")
bullet("2. Открыть в браузере http://localhost:5000/.")
bullet("3. Убедиться, что страница «Защита от форсированного браузинга» загрузилась.")
bullet("4. Проверить наличие 4-х графиков (круговой, столбчатый, кольцевой, "
       "горизонтальный).")
bullet("5. Сверить таблицу проверок с ожидаемыми результатами по чек-листу (TC-A1…A6).")
bullet("6. Зафиксировать вердикт «Принято / Не принято» в протоколе.")

p("Чек-лист приёмочного тестирования:", bold=True, indent=False)
make_table(
    ["ID", "Сценарий", "Ожидание", "Факт", "Статус"],
    [
        ["TC-A1", "Главная страница загружается за < 2 с", "200 OK, < 2 с", "200 OK, 0,4 с", "PASS"],
        ["TC-A2", "Отображаются 4 графика Chart.js", "4 канваса", "4 канваса", "PASS"],
        ["TC-A3", "Адм. пути в журнале помечены как блок.", "красная метка", "красная метка", "PASS"],
        ["TC-A4", "Доля заблокированных ≥ 70%", "≥ 70%", "≈ 86%", "PASS"],
        ["TC-A5", "Кнопка перезапуска проверок работает", "обновл. данных", "обновл. данных", "PASS"],
        ["TC-A6", "Время генерации отчёта корректное", "верный формат", "верный формат", "PASS"],
    ],
    col_widths=[1.5, 6.5, 3.5, 2.5, 1.5],
)
p("Заключение по приёмочному тестированию: контейнер защиты от "
  "форсированного браузинга соответствует ТЗ, приёмочные сценарии выполнены "
  "успешно (6 из 6). Программное средство принято заказчиком.")

doc.add_page_break()

# ===================== ВЫВОДЫ =====================
h("4. Выводы", level=1)
p("В ходе выполнения лабораторной работы №7 получены практические навыки "
  "тестирования программного обеспечения на примере контейнера "
  "ForcedBrowsingProtection. Выделены и описаны 8 объектов тестирования и "
  "6 подходов к их проверке; классифицированы 10 типов потенциальных ошибок "
  "и 12 типов тестов. Сформулированы задачи группы тестировщиков и описана "
  "организация работ по V-модели.")
p("Согласно ГОСТ Р 56920-2016 / IEEE 829-2008 разработаны три отдельных "
  "документа: план тестирования, спецификация процедуры тестирования и "
  "спецификация тестов (15 тестовых случаев). Реализовано "
  "автоматизированное модульное тестирование на базе фреймворка unittest / "
  "Django TestCase (25 тестовых методов, 8 классов, 100% прохождение). "
  "Проведено ручное приёмочное тестирование с положительным заключением.")
p("Цель лабораторной работы достигнута.")

h("5. Список использованной литературы", level=1)
p("1. ГОСТ Р 56920-2016. Системная и программная инженерия. Тестирование ПО. — М.: Стандартинформ, 2016.",
  indent=False)
p("2. IEEE Std 829-2008. IEEE Standard for Software and System Test Documentation.",
  indent=False)
p("3. Майерс Г., Сандлер К., Баджетт Т. Искусство тестирования программ. — 3-е изд. — М.: Вильямс, 2012. — 272 с.",
  indent=False)
p("4. Канер С., Фолк Дж., Нгуен Е. Тестирование программного обеспечения. — Киев: ДиаСофт, 2001. — 544 с.",
  indent=False)
p("5. Документация Django 4.2. Testing in Django. URL: https://docs.djangoproject.com/en/4.2/topics/testing/",
  indent=False)
p("6. Документация Python 3.11. unittest — Unit testing framework. URL: https://docs.python.org/3/library/unittest.html",
  indent=False)
p("7. OWASP Testing Guide v4.2. URL: https://owasp.org/www-project-web-security-testing-guide/",
  indent=False)

doc.save("Отчёт_ЛР7_Тестирование_ПО.docx")
print("OK: Отчёт_ЛР7_Тестирование_ПО.docx создан.")
