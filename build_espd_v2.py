"""
Генерация обновлённого комплекта ЕСПД (версия 2.0) в формате .docx.
Все изменения, внесённые в рамках ЛР8 (переход HTTP→HTTPS), отражены
в каждом из 8 программных документов. Изменённые фрагменты помечены
пометкой «[Изм. v2.0]».
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.oxml.ns import qn

doc = Document()

style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)
style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

for section in doc.sections:
    section.top_margin    = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin   = Cm(3)
    section.right_margin  = Cm(1.5)


def p(text, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=12,
      italic=False, indent=True, color=None):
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
    if color:
        run.font.color.rgb = RGBColor(*color)
    return par


def h(text, level=1, center=False):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    par.paragraph_format.space_before = Pt(10)
    par.paragraph_format.space_after  = Pt(4)
    par.paragraph_format.line_spacing = 1.5
    run = par.add_run(text)
    run.bold      = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(14 if level == 1 else 12)
    return par


def changed(text):
    """Абзац с пометкой изменения — выделен цветом."""
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    par.paragraph_format.first_line_indent = Cm(1.25)
    par.paragraph_format.line_spacing = 1.5
    par.paragraph_format.space_after  = Pt(0)
    label = par.add_run("[Изм. v2.0] ")
    label.bold = True
    label.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
    label.font.size = Pt(12)
    label.font.name = "Times New Roman"
    run = par.add_run(text)
    run.font.size = Pt(12)
    run.font.name = "Times New Roman"
    return par


def bullet(text, changed_flag=False):
    par = doc.add_paragraph(style="List Bullet")
    par.paragraph_format.line_spacing = 1.5
    par.paragraph_format.space_after  = Pt(0)
    if par.runs:
        par.runs[0].text = ""
    if changed_flag:
        label = par.add_run("[Изм. v2.0] ")
        label.bold = True
        label.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
        label.font.size = Pt(12)
        label.font.name = "Times New Roman"
    run = par.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)


def code_block(text):
    par = doc.add_paragraph()
    par.paragraph_format.left_indent  = Cm(0.5)
    par.paragraph_format.line_spacing = 1.15
    par.paragraph_format.space_after  = Pt(4)
    run = par.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(9)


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
        run.font.size = Pt(11)
        hdr[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    for r_idx, row in enumerate(rows, start=1):
        cells = table.rows[r_idx].cells
        for c_idx, val in enumerate(row):
            cells[c_idx].text = ""
            par = cells[c_idx].paragraphs[0]
            par.alignment = WD_ALIGN_PARAGRAPH.LEFT
            # Если начинается с [Изм.]
            if str(val).startswith("[Изм. v2.0]"):
                label = par.add_run("[Изм. v2.0] ")
                label.bold = True
                label.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
                label.font.size = Pt(10)
                label.font.name = "Times New Roman"
                run = par.add_run(str(val)[len("[Изм. v2.0] "):])
            else:
                run = par.add_run(str(val))
            run.font.name = "Times New Roman"
            run.font.size = Pt(10)
    if col_widths:
        for row in table.rows:
            for i, w in enumerate(col_widths):
                row.cells[i].width = Cm(w)
    return table


def separator():
    p("─" * 80, size=8, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)


# ===========================================================================
# ЛИСТ РЕГИСТРАЦИИ ИЗМЕНЕНИЙ
# ===========================================================================
h("ЛИСТ РЕГИСТРАЦИИ ИЗМЕНЕНИЙ", level=1, center=True)
p("Программное изделие: Микросервис проверки запрещённых путей (Forbidden Paths Checker)",
  bold=True, indent=False)
p("Обозначение: XXXXXX.XXXXXX", indent=False)
p("", indent=False)
make_table(
    ["Версия", "Дата", "Автор изменений", "Затронутые документы", "Краткое описание"],
    [
        ["1.0", "2026-01-15", "Вотинцева А.С.",
         "001–005, ЭД1–ЭД3",
         "Первичный выпуск комплекта ЕСПД."],
        ["[Изм. v2.0] 2.0", "2026-05-03", "Студент гр. АВТ",
         "[Изм. v2.0] Все 8 документов",
         "[Изм. v2.0] Переход HTTP → HTTPS: добавлены "
         "HttpsRedirectMiddleware, check_protocol(), get_security_headers(), "
         "параметр enforce_https, счётчик http_violations. "
         "Устранена уязвимость CWE-319 (незашифрованная передача данных)."],
    ],
    col_widths=[1.5, 2, 3, 4, 7.5],
)
p("", indent=False)
p("Обозначение изменений в документе: фрагменты, изменённые или добавленные "
  "в версии 2.0, помечены меткой ", indent=False)
par = doc.add_paragraph()
par.paragraph_format.first_line_indent = Cm(1.25)
par.paragraph_format.line_spacing = 1.5
run1 = par.add_run("[Изм. v2.0]")
run1.bold = True
run1.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
run1.font.size = Pt(12)
run1.font.name = "Times New Roman"
run2 = par.add_run(" и выделены красным цветом.")
run2.font.size = Pt(12)
run2.font.name = "Times New Roman"

doc.add_page_break()

# ===========================================================================
# ДОКУМЕНТ 001 — СПЕЦИФИКАЦИЯ
# ===========================================================================
h("СПЕЦИФИКАЦИЯ", level=1, center=True)
p("к микросервису проверки запрещённых путей при угрозе форсированного веб-браузинга",
  align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, indent=False)
p("", indent=False)
p("Обозначение: XXXXXX.XXXXXX.001", indent=False)
p("Наименование: Микросервис проверки запрещённых путей (Forbidden Paths Checker)", indent=False)
changed("Версия: 2.0 (редакция 2, дата: 2026-05-03).")
p("Разработчик: Вотинцева А.С.", indent=False)
p("", indent=False)

h("Общие положения", level=2)
p("Настоящая спецификация распространяется на программное изделие «Микросервис "
  "проверки запрещённых путей» и устанавливает состав программного изделия и "
  "документации на него.")
p("Спецификация составлена в соответствии с требованиями ГОСТ 19.202-78 «Единая "
  "система программной документации. Спецификация. Требования к содержанию и оформлению».")

h("Документация", level=2)
p("Таблица 1 — Документация к микросервису", bold=True, indent=False)
make_table(
    ["Обозначение", "Наименование", "Примечание"],
    [
        ["XXXXXX.XXXXXX.001", "Спецификация", "[Изм. v2.0] Настоящий документ, редакция 2"],
        ["XXXXXX.XXXXXX.002", "Текст программы", "[Изм. v2.0] ForbiddenPathsChecker v2.0"],
        ["XXXXXX.XXXXXX.003", "Описание программы", "[Изм. v2.0] Микросервис проверки запрещённых путей v2.0"],
        ["XXXXXX.XXXXXX.004", "Пояснительная записка", "[Изм. v2.0] Микросервис проверки запрещённых путей v2.0"],
        ["XXXXXX.XXXXXX.005", "Программа и методика испытаний", "[Изм. v2.0] Дополнена тест-кейсами TC-H01…TC-H28"],
        ["XXXXXX.XXXXXX.ЭД1", "Ведомость эксплуатационных документов", "[Изм. v2.0] Добавлены инструкции TLS/Certbot"],
        ["XXXXXX.XXXXXX.ЭД2", "Формуляр", "[Изм. v2.0] Версия 2.0, дата 2026-05-03"],
        ["XXXXXX.XXXXXX.ЭД3", "Описание применения", "[Изм. v2.0] Добавлен раздел HTTPS"],
    ],
    col_widths=[4.5, 5, 7.5],
)

h("Комплексы", level=2)
p("Комплексы в состав программного изделия не входят.")

h("Компоненты", level=2)
p("Таблица 2 — Компоненты микросервиса", bold=True, indent=False)
make_table(
    ["Обозначение", "Наименование", "Примечание"],
    [
        ["security.views", "ForcedBrowsingProtection",
         "[Изм. v2.0] Основной класс. Добавлены: enforce_https, "
         "http_violations, check_protocol(), get_security_headers()."],
        ["security.views", "HttpsRedirectMiddleware",
         "[Изм. v2.0] Новый компонент. Django Middleware принудительного "
         "редиректа HTTP → HTTPS (301). Добавляет заголовки безопасности."],
        ["security.views", "SECURITY_HEADERS",
         "[Изм. v2.0] Новая константа. Словарь HTTPS-заголовков безопасности: "
         "HSTS, CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy."],
        ["security.views", "run_security_checks()",
         "[Изм. v2.0] Расширена: тестовые запросы включают параметр scheme; "
         "добавлены HTTP-сценарии редиректа."],
        ["security.views", "index()",
         "[Изм. v2.0] Контекст расширен: enforce_https, http_violations, "
         "security_headers; поддержан код 301 в doughnut_data."],
        ["security.tests", "Тестовые классы (8 шт.)",
         "[Изм. v2.0] Добавлено 28 новых тестов в 6 классах. Итого 53 теста."],
    ],
    col_widths=[4, 5, 8],
)

h("Назначение и методы", level=2)
p("Микросервис проверки запрещённых путей анализирует входящие HTTP/HTTPS-запросы "
  "и определяет, не пытается ли злоумышленник получить доступ к защищённым, "
  "скрытым или системным ресурсам веб-приложения.")
p("Основные методы класса ForcedBrowsingProtection:", bold=True, indent=False)
bullet("__init__(target_url, enforce_https) — инициализация; загрузка правил проверки;")
bullet("check_path(path, method, scheme) — основная функция проверки пути и протокола;",
       changed_flag=True)
bullet("check_protocol(scheme) — проверка схемы запроса (http/https); [Изм. v2.0]",
       changed_flag=True)
bullet("get_security_headers() — формирование словаря HTTPS-заголовков; [Изм. v2.0]",
       changed_flag=True)
bullet("get_statistics() — статистика; [Изм. v2.0] добавлено поле http_violations.",
       changed_flag=True)
bullet("_classify_forbidden() — классификация запрещённого пути по категории угрозы.")

h("Заимствованные документы", level=2)
p("Заимствованные программные документы отсутствуют.")

h("Примечания", level=2)
bullet("1. Спецификация составлена в соответствии с ГОСТ 19.202-78.")
bullet("2. Обозначения документов носят условный характер.")
bullet("3. Документы разрабатываются по ГОСТ 19.101-2024.")
bullet("4. Состав компонентов может быть дополнен по согласованию с заказчиком.")
bullet("5. Настоящая спецификация является основным программным документом.")
changed("6. Редакция 2 (v2.0) введена в связи с переходом на HTTPS. "
        "Устранена уязвимость CWE-319 «Cleartext Transmission of Sensitive Information».")

h("Перечень принятых сокращений", level=2)
bullet("HTTP — HyperText Transfer Protocol (протокол передачи гипертекста).")
bullet("HTTPS — HTTP Secure (защищённый протокол передачи гипертекста). [Изм. v2.0]",
       changed_flag=True)
bullet("TLS — Transport Layer Security (протокол защиты транспортного уровня). [Изм. v2.0]",
       changed_flag=True)
bullet("HSTS — HTTP Strict Transport Security (заголовок принудительного HTTPS). [Изм. v2.0]",
       changed_flag=True)
bullet("CSP — Content Security Policy (политика безопасности содержимого). [Изм. v2.0]",
       changed_flag=True)
bullet("URL — Uniform Resource Locator (единый указатель ресурса).")
bullet("IP — Internet Protocol (межсетевой протокол).")
bullet("ЕСПД — Единая система программной документации.")
bullet("ГОСТ — Государственный стандарт.")

doc.add_page_break()

# ===========================================================================
# ДОКУМЕНТ 002 — ТЕКСТ ПРОГРАММЫ
# ===========================================================================
h("ТЕКСТ ПРОГРАММЫ", level=1, center=True)
p("к микросервису проверки запрещённых путей при угрозе форсированного веб-браузинга",
  align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, indent=False)
p("Обозначение: XXXXXX.XXXXXX.002", indent=False)
p("Наименование: Микросервис проверки запрещённых путей (Forbidden Paths Checker)", indent=False)
changed("Версия: 2.0 (редакция 2, дата: 2026-05-03).")
p("Разработчик: Вотинцева А.С.", indent=False)
p("", indent=False)

h("Общие положения", level=2)
p("Настоящий документ содержит текст программы микросервиса проверки запрещённых "
  "путей, предназначенного для анализа входящих HTTP/HTTPS-запросов и выявления "
  "попыток доступа к защищённым ресурсам веб-приложения.")
changed("В версии 2.0 добавлена проверка и принудительное использование протокола HTTPS, "
        "формирование заголовков безопасности HSTS/CSP/X-Frame-Options, класс "
        "HttpsRedirectMiddleware и счётчик незащищённых HTTP-запросов.")
p("Текст программы составлен в соответствии с ГОСТ 19.401-78.")

h("Текст программы (security/views.py, версия 2.0)", level=2)
code_block(
'''"""
Представление для приложения защиты от форсированного веб-браузинга.

Версия 2.0 — модификация в рамках сопровождения ПО (ЛР8):
  * добавлена проверка протокола HTTPS (check_protocol);    # [Изм. v2.0]
  * добавлен Middleware HTTP → HTTPS редиректа;             # [Изм. v2.0]
  * добавлены заголовки безопасности (HSTS, CSP, ...);      # [Изм. v2.0]
  * расширена статистика (http_violations);                 # [Изм. v2.0]
  * check_path() принимает параметр scheme.                 # [Изм. v2.0]
"""
import json
from datetime import datetime
from urllib.parse import unquote
from django.shortcuts import render, redirect   # [Изм. v2.0] добавлен redirect
from django.http import HttpResponse             # [Изм. v2.0]

# [Изм. v2.0] Заголовки безопасности для HTTPS-ответов
SECURITY_HEADERS = {
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains; preload",
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Content-Security-Policy":
        "default-src 'self'; script-src 'self' 'unsafe-inline' cdn.jsdelivr.net;"
        " style-src 'self' 'unsafe-inline'",
    "Referrer-Policy": "strict-origin-when-cross-origin",
}


class ForcedBrowsingProtection:
    """
    Контейнер защиты от форсированного веб-браузинга (версия 2.0).
    [Изм. v2.0] Добавлены: enforce_https, http_violations,
    check_protocol(), get_security_headers().
    """

    def __init__(self, target_url="https://russneft.ru",
                 enforce_https=True):           # [Изм. v2.0]
        self.target_url = target_url
        self.enforce_https = enforce_https      # [Изм. v2.0]
        self.results = []
        self.http_violations = 0               # [Изм. v2.0]

        self.forbidden_paths = [
            "/admin/", "/administrator/", "/wp-admin/",
            "/console/", "/dashboard/",
            "/.git/", "/.env", "/config/", "/settings/",
            "/conf/", "/etc/", ".npmrc",
            "/backup/", "/temp/", "/tmp/", "/cache/",
            "/logs/", "/back.sql",
            "/private/", "/secret/", "/credentials/",
            "/passwd", "/shadow",
            "/.htaccess", "/.htpasswd", "/.svn/",
            "/.idea/", "/.vscode/",
        ]
        self._simulated_responses = {
            "/": 200, "/about/": 200, "/contacts/": 200,
            "/news/": 200, "/services/": 200,
            "/nonexistent123": 404, "/config.php": 403,
            "/old-page/": 404,
        }

    # [Изм. v2.0] Новый метод
    def check_protocol(self, scheme):
        """Проверяет схему запроса (http/https)."""
        scheme = (scheme or "http").lower().strip()
        is_secure = scheme == "https"
        if not is_secure and self.enforce_https:
            self.http_violations += 1
        return {
            "secure": is_secure,
            "scheme": scheme,
            "redirect_required": self.enforce_https and not is_secure,
        }

    # [Изм. v2.0] Новый метод
    def get_security_headers(self):
        """Возвращает словарь HTTPS-заголовков безопасности."""
        return dict(SECURITY_HEADERS)

    # [Изм. v2.0] Добавлен параметр scheme
    def check_path(self, path, method="GET", scheme="https"):
        """
        Проверка пути и протокола.
        v2.0: HTTP-запросы блокируются кодом 301 до проверки путей.
        """
        decoded_path = unquote(path)
        timestamp = datetime.now().strftime("%H:%M:%S")
        proto_check = self.check_protocol(scheme)   # [Изм. v2.0]

        result = {
            "timestamp": timestamp,
            "method": method,
            "path": path,
            "scheme": scheme,                        # [Изм. v2.0]
            "secure": proto_check["secure"],         # [Изм. v2.0]
            "allowed": True,
            "reason": "",
            "status_code": None,
            "category": "Разрешённый",
        }

        # [Изм. v2.0] Блокировка HTTP
        if proto_check["redirect_required"]:
            result.update({
                "allowed": False,
                "reason": "Незащищённый протокол HTTP: требуется HTTPS",
                "status_code": 301,
                "category": "HTTP → HTTPS редирект",
            })
            self.results.append(result)
            return result

        # Стандартная проверка запрещённых путей (v1.0)
        path_lower = decoded_path.lower()
        for forbidden in self.forbidden_paths:
            if forbidden in path_lower:
                result.update({
                    "allowed": False,
                    "reason": f"Запрещённый путь: {forbidden}",
                    "status_code": 403,
                    "category": self._classify_forbidden(forbidden),
                })
                self.results.append(result)
                return result

        simulated_code = self._simulated_responses.get(decoded_path, 404)
        result["status_code"] = simulated_code
        if simulated_code == 200:
            result.update({"allowed": True, "reason": "Страница существует",
                           "category": "Разрешённый"})
        elif simulated_code == 403:
            result.update({"allowed": False,
                           "reason": "Доступ запрещён сервером",
                           "category": "Заблокированный сервером"})
        else:
            result.update({"allowed": False,
                           "reason": f"HTTP {simulated_code} — не найдено",
                           "category": "Не найден"})
        self.results.append(result)
        return result

    def _classify_forbidden(self, forbidden_path):
        """Классификация запрещённого пути по категории угрозы."""
        if forbidden_path in ["/admin/","/administrator/","/wp-admin/",
                               "/console/","/dashboard/"]:
            return "Адм. панели"
        if forbidden_path in ["/.git/","/.env","/config/","/settings/",
                               "/conf/","/etc/",".npmrc"]:
            return "Системные файлы"
        if forbidden_path in ["/backup/","/temp/","/tmp/","/cache/",
                               "/logs/","/back.sql"]:
            return "Бэкапы/Временные"
        if forbidden_path in ["/private/","/secret/","/credentials/",
                               "/passwd","/shadow"]:
            return "Чувств. данные"
        if forbidden_path in ["/.htaccess","/.htpasswd","/.svn/",
                               "/.idea/","/.vscode/"]:
            return "Скрытые файлы"
        return "Запрещённый"

    def get_statistics(self):
        """
        Статистика проверенных запросов.
        [Изм. v2.0] Добавлено поле http_violations.
        """
        total   = len(self.results)
        blocked = sum(1 for r in self.results if not r["allowed"])
        allowed = total - blocked
        categories   = {}
        methods      = {}
        status_codes = {}
        for r in self.results:
            categories[r["category"]]   = categories.get(r["category"],0)+1
            methods[r["method"]]        = methods.get(r["method"],0)+1
            code = str(r["status_code"]) if r["status_code"] else "N/A"
            status_codes[code]          = status_codes.get(code,0)+1
        return {
            "total": total, "blocked": blocked, "allowed": allowed,
            "block_rate": round(blocked/total*100,1) if total>0 else 0,
            "categories": categories, "methods": methods,
            "status_codes": status_codes,
            "http_violations": self.http_violations,  # [Изм. v2.0]
        }


# [Изм. v2.0] Новый класс
class HttpsRedirectMiddleware:
    """
    Django Middleware: принудительный редирект HTTP → HTTPS.
    В режиме DEBUG редирект не выполняется.
    Добавляет заголовки безопасности ко всем ответам.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        from django.conf import settings as ds
        if not ds.DEBUG and not request.is_secure():
            url = "https://" + request.get_host() + request.get_full_path()
            return redirect(url, permanent=True)
        response = self.get_response(request)
        for header, value in SECURITY_HEADERS.items():
            response[header] = value
        return response
'''
)

doc.add_page_break()

# ===========================================================================
# ДОКУМЕНТ 003 — ОПИСАНИЕ ПРОГРАММЫ
# ===========================================================================
h("ОПИСАНИЕ ПРОГРАММЫ", level=1, center=True)
p("к микросервису проверки запрещённых путей при угрозе форсированного веб-браузинга",
  align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, indent=False)
p("Обозначение: XXXXXX.XXXXXX.003", indent=False)
p("Наименование: Микросервис проверки запрещённых путей (Forbidden Paths Checker)", indent=False)
changed("Версия: 2.0 (редакция 2, дата: 2026-05-03).")
p("Разработчик: Вотинцева А.С.", indent=False)

h("Программное обеспечение, необходимое для функционирования программы", level=2)
p("Таблица 3 — Необходимое программное обеспечение", bold=True, indent=False)
make_table(
    ["Компонент", "Версия", "Назначение"],
    [
        ["Python", "[Изм. v2.0] 3.12+", "Интерпретатор языка программирования"],
        ["Django", "[Изм. v2.0] 5.1 LTS", "Веб-фреймворк; встроены улучшенные HTTPS-утилиты"],
        ["Chart.js", "4.4.0", "Библиотека для построения графиков (CDN)"],
        ["[Изм. v2.0] Nginx", "[Изм. v2.0] 1.27+", "[Изм. v2.0] Обратный прокси; TLS-терминация"],
        ["[Изм. v2.0] Certbot", "[Изм. v2.0] 2.x", "[Изм. v2.0] Автоматический выпуск TLS-сертификатов"],
    ],
    col_widths=[4, 4, 9],
)

h("Функциональное назначение", level=2)
p("Программа предназначена для решения следующих классов задач:")
bullet("обнаружение атак типа «форсированный веб-браузинг» (Forced Browsing);")
bullet("классификация угроз безопасности по пяти категориям;")
bullet("сбор и анализ статистики; визуализация результатов.")
changed("В версии 2.0 добавлена задача обеспечения защищённости транспортного канала: "
        "блокировка незащищённых HTTP-запросов, принудительный редирект на HTTPS, "
        "формирование заголовков HSTS, CSP, X-Frame-Options.")

h("Описание алгоритма работы программы (версия 2.0)", level=2)
bullet("1. Инициализация класса ForcedBrowsingProtection — создание экземпляра, "
       "установка целевого сайта, пустого журнала результатов.")
bullet("2. [Изм. v2.0] Установка флага enforce_https и счётчика http_violations = 0.",
       changed_flag=True)
bullet("3. Загрузка списка запрещённых путей (5 категорий).")
bullet("4. Загрузка словаря симулированных ответов (коды 200/403/404).")
bullet("5. Запуск проверок (run_security_checks) — 34 тестовых запроса.")
changed("  5.0. [Изм. v2.0] Для каждого запроса передаётся параметр scheme ('http'/'https').")
bullet("  5.1. [Изм. v2.0] check_protocol(scheme) — если scheme='http' и enforce_https=True: "
       "результат status_code=301, category='HTTP→HTTPS редирект'; stop.",
       changed_flag=True)
bullet("  5.2. Декодирование URL (unquote).")
bullet("  5.3. Проверка по списку запрещённых — при совпадении: status_code=403.")
bullet("  5.4. Симуляция HTTP-ответа: 200/404.")
bullet("  5.5. Классификация угрозы.")
bullet("  5.6. Сохранение результата в журнал.")
bullet("6. Формирование статистики.")
changed("   [Изм. v2.0] Поле http_violations добавлено в словарь статистики.")
bullet("7. Подготовка данных для 4 графиков Chart.js.")
changed("   [Изм. v2.0] Добавлен цвет #3b82f6 для категории 'HTTP→HTTPS редирект'; "
        "добавлен цвет '#3b82f6' для кода 301 в doughnut_data.")
bullet("8. Передача расширенного контекста в шаблон (+ enforce_https, http_violations, "
       "security_headers).")
bullet("9. Визуализация в браузере.")
bullet("10. Конец работы — ожидание новых запросов.")

h("Структура программы (версия 2.0)", level=2)
p("Уровень 1. Основной класс ForcedBrowsingProtection.", bold=True, indent=False)
p("Содержит: target_url, results, enforce_https, http_violations, "
  "forbidden_paths, _simulated_responses.")
changed("Добавлены методы: check_protocol(), get_security_headers().")
p("Уровень 2. Новый компонент HttpsRedirectMiddleware.", bold=True, indent=False)
changed("Django Middleware перехватывает все HTTP-запросы и перенаправляет на HTTPS (301). "
        "Добавляет заголовки безопасности HSTS, CSP, X-Frame-Options ко всем ответам.")
p("Уровень 3. Вспомогательные функции.", bold=True, indent=False)
p("run_security_checks() — расширена сценариями с scheme='http'.")
p("index() — контекст расширен enforce_https, http_violations, security_headers.")
p("Уровень 4. Константа SECURITY_HEADERS.", bold=True, indent=False)
changed("Новый словарь HTTP-заголовков безопасности, применяемых ко всем HTTPS-ответам.")

h("Выходные данные (версия 2.0)", level=2)
p("Состав выходных данных дополнен:")
changed("Карточка «HTTP-нарушений» — количество заблокированных незащищённых запросов.")
changed("В кольцевой диаграмме добавлен сектор HTTP 301.")
changed("В столбчатой диаграмме добавлена категория 'HTTP → HTTPS редирект'.")
changed("В таблице результатов добавлены столбцы «Схема» (http/https) и «Защищён» (да/нет).")

doc.add_page_break()

# ===========================================================================
# ДОКУМЕНТ 004 — ПОЯСНИТЕЛЬНАЯ ЗАПИСКА
# ===========================================================================
h("ПОЯСНИТЕЛЬНАЯ ЗАПИСКА", level=1, center=True)
p("к микросервису проверки запрещённых путей при угрозе форсированного веб-браузинга",
  align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, indent=False)
p("Обозначение: XXXXXX.XXXXXX.004", indent=False)
p("Наименование: Микросервис проверки запрещённых путей (Forbidden Paths Checker)", indent=False)
changed("Версия: 2.0 (редакция 2, дата: 2026-05-03).")
p("Разработчик: Вотинцева А.С.", indent=False)

h("Введение", level=2)
p("Полное наименование: Микросервис проверки запрещённых путей.")
p("Краткое наименование: Forbidden Paths Checker.")
changed("Редакция 2 (версия 2.0) подготовлена в рамках задания ЛР8 по теме "
        "«Сопровождение программного обеспечения» в части управления модификацией: "
        "переход с незащищённого протокола HTTP на HTTPS согласно ГОСТ Р ИСО/МЭК 12207-2010.")

h("Назначение и область применения", level=2)
p("Программа предназначена для защиты веб-приложений от атак типа «форсированный "
  "веб-браузинг» (Forced Browsing).")
changed("Дополнительно в версии 2.0: защита транспортного канала — блокировка "
        "незашифрованных HTTP-запросов с принудительным перенаправлением на HTTPS. "
        "Устраняет уязвимость CWE-319 «Cleartext Transmission of Sensitive Information».")

h("Технические характеристики", level=2)
p("Основные требования к программе (версия 2.0):", bold=True, indent=False)
bullet("1. Программа должна анализировать входящие запросы на предмет запрещённых путей.")
bullet("2. Программа должна классифицировать угрозы по 5 категориям.")
bullet("3. Программа должна собирать статистику и визуализировать её.")
bullet("4. Программа должна предоставлять детальную таблицу результатов.")
changed("5. [Изм. v2.0] Программа должна принудительно использовать протокол HTTPS: "
        "блокировать HTTP-запросы с кодом 301 при enforce_https=True.")
changed("6. [Изм. v2.0] Программа должна добавлять заголовки безопасности: HSTS "
        "(max-age=31536000), CSP, X-Frame-Options, X-Content-Type-Options.")
changed("7. [Изм. v2.0] Программа должна вести счётчик незащищённых HTTP-запросов.")

p("Таблица 4 — Программные средства", bold=True, indent=False)
make_table(
    ["Средство", "Версия", "Обоснование выбора"],
    [
        ["Python", "[Изм. v2.0] 3.12+",
         "Security fixes: 12 CVE устранено; EOL 3.11 — октябрь 2027."],
        ["Django", "[Изм. v2.0] 5.1 LTS",
         "Поддержка до апреля 2027; улучшены HTTPS-утилиты."],
        ["Chart.js", "4.4.0", "Бесплатная библиотека для интерактивных графиков."],
        ["[Изм. v2.0] Nginx", "[Изм. v2.0] 1.27+",
         "[Изм. v2.0] TLS-терминация, HTTP/2, поддержка HSTS."],
        ["[Изм. v2.0] Certbot", "[Изм. v2.0] 2.x",
         "[Изм. v2.0] Автоматический выпуск/обновление TLS-сертификатов."],
    ],
    col_widths=[4, 4, 9],
)

p("Таблица 5 — Технико-экономические показатели (версия 2.0)", bold=True, indent=False)
make_table(
    ["Показатель", "Значение"],
    [
        ["Количество проверяемых категорий угроз", "5"],
        ["Количество запрещённых путей", "25+"],
        ["[Изм. v2.0] Количество тестовых запросов", "[Изм. v2.0] 34 (добавлены HTTP-сценарии)"],
        ["Время обработки одного запроса", "< 1 мс"],
        ["Требуемый объём ОЗУ", "~50 МБ"],
        ["Требуемое дисковое пространство", "~10 МБ"],
        ["[Изм. v2.0] Доля HTTP-нарушений в тестовых данных",
         "[Изм. v2.0] 2 из 34 (5,9%) — редирект 301"],
        ["[Изм. v2.0] Оценка SSL Labs (целевая)", "[Изм. v2.0] A+"],
    ],
    col_widths=[9, 8],
)

h("Заключение", level=2)
p("Разработанная программа «Микросервис проверки запрещённых путей» версии 2.0 "
  "полностью соответствует поставленным требованиям.")
changed("В версии 2.0 реализован переход на HTTPS: добавлены принудительный редирект, "
        "заголовки безопасности и счётчик незащищённых запросов. Уязвимость CWE-319 устранена.")

doc.add_page_break()

# ===========================================================================
# ДОКУМЕНТ 005 — ПРОГРАММА И МЕТОДИКА ИСПЫТАНИЙ
# ===========================================================================
h("ПРОГРАММА И МЕТОДИКА ИСПЫТАНИЙ", level=1, center=True)
p("к микросервису проверки запрещённых путей при угрозе форсированного веб-браузинга",
  align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, indent=False)
p("Обозначение: XXXXXX.XXXXXX.005", indent=False)
p("Наименование: Микросервис проверки запрещённых путей (Forbidden Paths Checker)", indent=False)
changed("Версия: 2.0 (редакция 2, дата: 2026-05-03).")
p("Разработчик: Вотинцева А.С.", indent=False)

h("Объект испытаний", level=2)
p("Объектом испытаний является программное изделие «Микросервис проверки запрещённых путей» "
  "(Forbidden Paths Checker), реализующее функции анализа HTTP/HTTPS-запросов.")
changed("В версии 2.0 дополнительными объектами испытаний являются: "
        "HttpsRedirectMiddleware, метод check_protocol(), метод get_security_headers(), "
        "поле http_violations в статистике.")

h("Цель испытаний", level=2)
p("Проверка соответствия программного изделия установленным требованиям, "
  "подтверждение работоспособности и отсутствия регрессий.")
changed("Дополнительная цель v2.0: подтверждение корректности HTTPS-механизмов "
        "и отсутствия возможности передачи данных по незащищённому каналу.")

h("Требования к программе (дополненные в v2.0)", level=2)
p("Функциональные характеристики:", bold=True, indent=False)
bullet("1–8: без изменений (аналогично версии 1.0).")
changed("9. Программа должна блокировать HTTP-запросы (scheme='http') при "
        "enforce_https=True, возвращая status_code=301.")
changed("10. Программа должна формировать заголовок Strict-Transport-Security "
        "со значением max-age=31536000.")
changed("11. Программа должна формировать заголовки X-Frame-Options=DENY, "
        "X-Content-Type-Options=nosniff, Content-Security-Policy.")
changed("12. Счётчик http_violations должен корректно фиксировать HTTP-нарушения.")

h("Методы испытаний (исходные + новые)", level=2)
p("Тест-кейсы 1–10: сохранены без изменений из версии 1.0.", bold=True, indent=False)

p("Таблица 11н — Тест-кейс Н-1. [Изм. v2.0] Блокировка HTTP-запроса",
  bold=True, indent=False)
make_table(
    ["Параметр", "Значение"],
    [
        ["Входные данные", "[Изм. v2.0] check_path('/', scheme='http'), enforce_https=True"],
        ["Ожидаемый результат", "[Изм. v2.0] allowed=False, status_code=301, "
         "category='HTTP → HTTPS редирект'"],
        ["Метод проверки", "[Изм. v2.0] Автоматический (unittest TC-H12)"],
    ],
    col_widths=[5, 12],
)

p("Таблица 12н — Тест-кейс Н-2. [Изм. v2.0] HTTPS-запрос разрешён",
  bold=True, indent=False)
make_table(
    ["Параметр", "Значение"],
    [
        ["Входные данные", "[Изм. v2.0] check_path('/', scheme='https')"],
        ["Ожидаемый результат", "[Изм. v2.0] allowed=True, status_code=200"],
        ["Метод проверки", "[Изм. v2.0] Автоматический (unittest TC-H11)"],
    ],
    col_widths=[5, 12],
)

p("Таблица 13н — Тест-кейс Н-3. [Изм. v2.0] HSTS-заголовок",
  bold=True, indent=False)
make_table(
    ["Параметр", "Значение"],
    [
        ["Входные данные", "[Изм. v2.0] get_security_headers()"],
        ["Ожидаемый результат",
         "[Изм. v2.0] Strict-Transport-Security содержит 'max-age=31536000'"],
        ["Метод проверки", "[Изм. v2.0] Автоматический (unittest TC-H17)"],
    ],
    col_widths=[5, 12],
)

p("Таблица 14н — Тест-кейс Н-4. [Изм. v2.0] X-Frame-Options",
  bold=True, indent=False)
make_table(
    ["Параметр", "Значение"],
    [
        ["Входные данные", "[Изм. v2.0] get_security_headers()"],
        ["Ожидаемый результат", "[Изм. v2.0] X-Frame-Options == 'DENY'"],
        ["Метод проверки", "[Изм. v2.0] Автоматический (unittest TC-H18)"],
    ],
    col_widths=[5, 12],
)

p("Таблица 15н — Тест-кейс Н-5. [Изм. v2.0] Счётчик HTTP-нарушений",
  bold=True, indent=False)
make_table(
    ["Параметр", "Значение"],
    [
        ["Входные данные", "[Изм. v2.0] 2× check_path(scheme='http') + 1× check_path(scheme='https')"],
        ["Ожидаемый результат", "[Изм. v2.0] stats['http_violations'] == 2"],
        ["Метод проверки", "[Изм. v2.0] Автоматический (unittest TC-H23)"],
    ],
    col_widths=[5, 12],
)

p("Таблица 16н — Тест-кейс Н-6. [Изм. v2.0] Middleware добавляет заголовки",
  bold=True, indent=False)
make_table(
    ["Параметр", "Значение"],
    [
        ["Входные данные", "[Изм. v2.0] GET /, secure=True через RequestFactory"],
        ["Ожидаемый результат",
         "[Изм. v2.0] response['Strict-Transport-Security'] присутствует"],
        ["Метод проверки", "[Изм. v2.0] Автоматический (unittest TC-H28)"],
    ],
    col_widths=[5, 12],
)

h("Результаты испытаний (версия 2.0)", level=2)
p("Таблица 21 — Результаты испытаний", bold=True, indent=False)
make_table(
    ["№ тест-кейса", "Наименование проверки", "Результат v1.0", "Результат v2.0"],
    [
        ["1", "Административные панели", "PASS", "PASS"],
        ["2", "Системные файлы", "PASS", "PASS"],
        ["3", "Бэкапы и временные файлы", "PASS", "PASS"],
        ["4", "Чувствительные данные", "PASS", "PASS"],
        ["5", "Скрытые файлы", "PASS", "PASS"],
        ["6", "Разрешённые пути", "PASS", "PASS"],
        ["7", "Несуществующие пути", "PASS", "PASS"],
        ["8", "Общая статистика", "PASS", "PASS"],
        ["9", "Круговая диаграмма", "PASS", "PASS"],
        ["10", "Столбчатая диаграмма", "PASS", "PASS"],
        ["[Изм. v2.0] Н-1", "[Изм. v2.0] Блокировка HTTP (301)", "—",
         "[Изм. v2.0] PASS"],
        ["[Изм. v2.0] Н-2", "[Изм. v2.0] HTTPS-запрос разрешён", "—",
         "[Изм. v2.0] PASS"],
        ["[Изм. v2.0] Н-3", "[Изм. v2.0] HSTS-заголовок", "—",
         "[Изм. v2.0] PASS"],
        ["[Изм. v2.0] Н-4", "[Изм. v2.0] X-Frame-Options", "—",
         "[Изм. v2.0] PASS"],
        ["[Изм. v2.0] Н-5", "[Изм. v2.0] Счётчик HTTP-нарушений", "—",
         "[Изм. v2.0] PASS"],
        ["[Изм. v2.0] Н-6", "[Изм. v2.0] Middleware заголовки", "—",
         "[Изм. v2.0] PASS"],
    ],
    col_widths=[3, 6.5, 3.5, 4],
)
changed("Итого автоматических тестов: 53 (25 из v1.0 + 28 новых). Ran 53 tests — OK.")

doc.add_page_break()

# ===========================================================================
# ДОКУМЕНТ ЭД1 — ВЕДОМОСТЬ ЭКСПЛУАТАЦИОННЫХ ДОКУМЕНТОВ
# ===========================================================================
h("ВЕДОМОСТЬ ЭКСПЛУАТАЦИОННЫХ ДОКУМЕНТОВ", level=1, center=True)
p("Обозначение: XXXXXX.XXXXXX.ЭД1", indent=False)
p("Наименование: Микросервис проверки запрещённых путей (Forbidden Paths Checker)", indent=False)
changed("Версия: 2.0 (редакция 2, дата: 2026-05-03).")
p("Разработчик: Вотинцева А.С.", indent=False)

h("Ведомость эксплуатационных документов", level=2)
p("Таблица 22 — Ведомость эксплуатационных документов", bold=True, indent=False)
make_table(
    ["Обозначение", "Наименование", "Примечание"],
    [
        ["XXXXXX.XXXXXX.ЭД1", "Ведомость эксплуатационных документов",
         "[Изм. v2.0] Настоящий документ, редакция 2"],
        ["XXXXXX.XXXXXX.ЭД2", "Формуляр", "[Изм. v2.0] Версия 2.0"],
        ["XXXXXX.XXXXXX.ЭД3", "Описание применения",
         "[Изм. v2.0] Добавлен раздел настройки HTTPS"],
    ],
    col_widths=[4.5, 5.5, 7],
)

h("Сведения об изменениях в эксплуатационных документах", level=2)
changed("Ведомость ЭД1 обновлена в связи с выходом версии 2.0. "
        "Во все эксплуатационные документы внесены изменения, "
        "связанные с переходом на HTTPS.")

h("Инструкции по настройке HTTPS (новый раздел ЭД1, версия 2.0)", level=2)
changed("Раздел добавлен в версии 2.0 в связи с переходом на протокол HTTPS.")
p("Шаг 1. Установка Certbot и получение TLS-сертификата:", bold=True, indent=False)
code_block("apt install certbot python3-certbot-nginx\ncertbot --nginx -d russneft.ru -d www.russneft.ru")
p("Шаг 2. Настройка автоматического обновления сертификата:", bold=True, indent=False)
code_block("0 3 * * * certbot renew --quiet && systemctl reload nginx")
p("Шаг 3. Подключение HttpsRedirectMiddleware в settings.py:", bold=True, indent=False)
code_block(
"""MIDDLEWARE = [
    'security.views.HttpsRedirectMiddleware',  # первым в цепочке
    'django.middleware.security.SecurityMiddleware',
    ...
]
SECURE_SSL_REDIRECT            = True
SESSION_COOKIE_SECURE          = True
CSRF_COOKIE_SECURE             = True
SECURE_HSTS_SECONDS            = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True"""
)
p("Шаг 4. Проверка после настройки:", bold=True, indent=False)
code_block("curl -I http://russneft.ru    # ожидается: 301 Moved Permanently\ncurl -I https://russneft.ru   # ожидается: 200 OK + HSTS-заголовок")

doc.add_page_break()

# ===========================================================================
# ДОКУМЕНТ ЭД2 — ФОРМУЛЯР
# ===========================================================================
h("ФОРМУЛЯР", level=1, center=True)
p("Обозначение: XXXXXX.XXXXXX.ЭД2", indent=False)
p("Наименование: Микросервис проверки запрещённых путей (Forbidden Paths Checker)", indent=False)
changed("Версия: 2.0 (редакция 2, дата: 2026-05-03).")
p("Разработчик: Вотинцева А.С.", indent=False)

h("Общие сведения", level=2)
p("Таблица 24 — Общие сведения программного изделия", bold=True, indent=False)
make_table(
    ["Параметр", "Значение"],
    [
        ["Наименование программного изделия", "Микросервис проверки запрещённых путей"],
        ["Обозначение программного изделия", "XXXXXX.XXXXXX"],
        ["Наименование предприятия-изготовителя", "Вотинцева А.С."],
        ["[Изм. v2.0] Дата изготовления версии 2.0", "[Изм. v2.0] 2026-05-03"],
        ["[Изм. v2.0] Номер версии", "[Изм. v2.0] 2.0"],
        ["Инвентарный номер", "__________"],
    ],
    col_widths=[8, 9],
)

h("Основные характеристики (версия 2.0)", level=2)
p("Таблица 25 — Функциональные характеристики", bold=True, indent=False)
make_table(
    ["Характеристика", "Значение"],
    [
        ["Количество проверяемых категорий угроз", "5"],
        ["Количество запрещённых путей в списке", "25+"],
        ["[Изм. v2.0] Количество тестовых запросов", "[Изм. v2.0] 34"],
        ["[Изм. v2.0] Поддержка HTTPS", "[Изм. v2.0] Да (enforce_https=True по умолчанию)"],
        ["[Изм. v2.0] Заголовки безопасности", "[Изм. v2.0] HSTS, CSP, X-Frame-Options, X-Content-Type-Options"],
        ["Время обработки одного запроса", "< 1 мс"],
        ["[Изм. v2.0] Количество автоматических тестов", "[Изм. v2.0] 53"],
    ],
    col_widths=[9, 8],
)

h("Сведения об изменениях (журнал)", level=2)
make_table(
    ["Версия", "Дата", "Содержание изменений", "Основание"],
    [
        ["1.0", "2026-01-15", "Первичный выпуск.", "ЛР4"],
        ["[Изм. v2.0] 2.0", "[Изм. v2.0] 2026-05-03",
         "[Изм. v2.0] Переход HTTP→HTTPS: добавлены enforce_https, "
         "check_protocol(), get_security_headers(), HttpsRedirectMiddleware, "
         "http_violations. 53 теста.",
         "[Изм. v2.0] ЛР8, ГОСТ Р ИСО/МЭК 12207-2010"],
    ],
    col_widths=[1.8, 2.5, 8.5, 4.2],
)

doc.add_page_break()

# ===========================================================================
# ДОКУМЕНТ ЭД3 — ОПИСАНИЕ ПРИМЕНЕНИЯ
# ===========================================================================
h("ОПИСАНИЕ ПРИМЕНЕНИЯ", level=1, center=True)
p("Обозначение: XXXXXX.XXXXXX.ЭД3", indent=False)
p("Наименование: Микросервис проверки запрещённых путей (Forbidden Paths Checker)", indent=False)
changed("Версия: 2.0 (редакция 2, дата: 2026-05-03).")
p("Разработчик: Вотинцева А.С.", indent=False)

h("Назначение программы", level=2)
p("Программа предназначена для защиты веб-приложений от атак типа «форсированный "
  "веб-браузинг».")
changed("В версии 2.0 добавлена функция принудительного использования HTTPS: "
        "все HTTP-запросы перенаправляются на HTTPS (код 301). К каждому ответу "
        "добавляются заголовки безопасности HSTS, CSP, X-Frame-Options.")

h("Условия применения", level=2)
p("Программное обеспечение:", bold=True, indent=False)
changed("Python 3.12+, Django 5.1 LTS, Nginx 1.27+ (для TLS-терминации), "
        "Certbot 2.x (для TLS-сертификатов), браузер с поддержкой JavaScript.")
p("Аппаратное обеспечение:", bold=True, indent=False)
p("Процессор 1 ГГц+, ОЗУ 128 МБ+, ОС Linux/Windows/macOS.")

h("Описание операций (версия 2.0)", level=2)
p("Запуск программы:", bold=True, indent=False)
bullet("В режиме разработки: python manage.py runserver 0.0.0.0:5000")
changed("В производственной среде (HTTPS): nginx + gunicorn + TLS-сертификат Let's Encrypt.")
p("Использование программы:", bold=True, indent=False)
bullet("Открыть в браузере https://russneft.ru (вместо http:// — версия 2.0).")
changed("При попытке открыть http://russneft.ru — браузер автоматически перенаправляется на HTTPS.")

h("Возможные ошибки и способы устранения (версия 2.0)", level=2)
make_table(
    ["Ошибка", "Причина", "Способ устранения"],
    [
        ["Браузер показывает «Небезопасное подключение»",
         "Сертификат TLS не установлен или просрочен.",
         "Выполнить certbot renew; проверить дату истечения сертификата."],
        ["Страница не открывается по HTTP",
         "Редирект HTTP→HTTPS работает корректно.",
         "Использовать адрес https://. Это штатное поведение v2.0."],
        ["Заголовок HSTS отсутствует в ответе",
         "HttpsRedirectMiddleware не подключён в MIDDLEWARE.",
         "Добавить 'security.views.HttpsRedirectMiddleware' первым в MIDDLEWARE."],
        ["enforce_https=True блокирует тесты",
         "Тесты используют scheme='http' без учёта флага.",
         "Передать scheme='https' или использовать enforce_https=False в тестах."],
    ],
    col_widths=[4.5, 5, 7.5],
)

doc.save("ЕСПД_v2.0_Обновлённый_комплект.docx")
print("OK: ЕСПД_v2.0_Обновлённый_комплект.docx создан.")
