"""
Представление для приложения защиты от форсированного веб-браузинга.

Версия 2.0 — модификация в рамках сопровождения ПО (ЛР8):
  * добавлена проверка и принудительное использование протокола HTTPS;
  * добавлено формирование заголовков безопасности (HSTS, CSP, X-Frame-Options);
  * расширена статистика: учёт незащищённых HTTP-запросов;
  * метод check_path() принимает параметр scheme ('http' / 'https').

Реализует контейнер проверки запрещённых путей (ForcedBrowsingProtection)
и передаёт статистику в HTML-шаблон для визуализации графиков.
"""

import json
from datetime import datetime
from urllib.parse import unquote

from django.shortcuts import render, redirect
from django.http import HttpResponse


# ---------------------------------------------------------------------------
# Константа: заголовки безопасности, обязательные при HTTPS
# ---------------------------------------------------------------------------
SECURITY_HEADERS = {
    # Принудительное использование HTTPS в течение 1 года (HSTS)
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains; preload",
    # Запрет встраивания страницы в iframe сторонних сайтов
    "X-Frame-Options": "DENY",
    # Запрет определения типа контента браузером
    "X-Content-Type-Options": "nosniff",
    # Политика безопасности контента: только собственные ресурсы
    "Content-Security-Policy": "default-src 'self'; script-src 'self' 'unsafe-inline' cdn.jsdelivr.net; style-src 'self' 'unsafe-inline'",
    # Политика реферера — не передавать при переходе на HTTP
    "Referrer-Policy": "strict-origin-when-cross-origin",
}


class ForcedBrowsingProtection:
    """
    Контейнер защиты от форсированного веб-браузинга (версия 2.0).

    Изменения v2.0 (сопровождение ПО — переход с HTTP на HTTPS):
      - параметр enforce_https: при True незащищённые запросы блокируются;
      - метод check_protocol(): проверяет схему запроса (http/https);
      - метод get_security_headers(): возвращает словарь заголовков HTTPS-безопасности;
      - расширена статистика: поле http_violations — счётчик HTTP-нарушений.
    """

    def __init__(self, target_url="https://russneft.ru", enforce_https=True):
        self.target_url = target_url
        # Флаг принудительного использования HTTPS (v2.0)
        self.enforce_https = enforce_https
        self.results = []          # Журнал всех проверенных запросов
        self.http_violations = 0   # Счётчик незащищённых HTTP-запросов (v2.0)

        # Список запрещённых путей (скрытые директории, системные файлы)
        self.forbidden_paths = [
            # Административные панели
            "/admin/", "/administrator/", "/wp-admin/", "/console/", "/dashboard/",
            # Системные и конфигурационные файлы
            "/.git/", "/.env", "/config/", "/settings/", "/conf/", "/etc/", ".npmrc",
            # Бэкапы и временные файлы
            "/backup/", "/temp/", "/tmp/", "/cache/", "/logs/", "/back.sql",
            # Чувствительные данные
            "/private/", "/secret/", "/credentials/", "/passwd", "/shadow",
            # Скрытые файлы и директории
            "/.htaccess", "/.htpasswd", "/.svn/", "/.idea/", "/.vscode/",
        ]

        # Симулированные коды ответа сервера для известных путей
        self._simulated_responses = {
            "/": 200,
            "/about/": 200,
            "/contacts/": 200,
            "/news/": 200,
            "/services/": 200,
            "/nonexistent123": 404,
            "/config.php": 403,
            "/old-page/": 404,
        }

    # ------------------------------------------------------------------
    # v2.0: Проверка протокола
    # ------------------------------------------------------------------
    def check_protocol(self, scheme):
        """
        Проверяет, использует ли запрос защищённый протокол HTTPS.

        Параметры:
            scheme (str): схема запроса — 'http' или 'https'.

        Возвращает:
            dict: {'secure': bool, 'scheme': str, 'redirect_required': bool}
        """
        scheme = (scheme or "http").lower().strip()
        is_secure = scheme == "https"

        # Увеличиваем счётчик нарушений при незащищённом соединении
        if not is_secure and self.enforce_https:
            self.http_violations += 1

        return {
            "secure": is_secure,
            "scheme": scheme,
            # Редирект необходим, если включён enforce_https и соединение незащищённо
            "redirect_required": self.enforce_https and not is_secure,
        }

    # ------------------------------------------------------------------
    # v2.0: Заголовки безопасности
    # ------------------------------------------------------------------
    def get_security_headers(self):
        """
        Возвращает словарь HTTP-заголовков безопасности для HTTPS-ответов.
        Включает HSTS, CSP, X-Frame-Options и другие защитные директивы.
        """
        return dict(SECURITY_HEADERS)

    # ------------------------------------------------------------------
    # Основная проверка пути (расширена параметром scheme в v2.0)
    # ------------------------------------------------------------------
    def check_path(self, path, method="GET", scheme="https"):
        """
        Проверка пути на наличие запрещённых паттернов.
        В v2.0 добавлен параметр scheme для контроля протокола.

        Возвращает словарь с результатом проверки.
        """
        decoded_path = unquote(path)
        timestamp = datetime.now().strftime("%H:%M:%S")

        # Проверка протокола (v2.0)
        proto_check = self.check_protocol(scheme)

        # Базовая информация о запросе
        result = {
            "timestamp": timestamp,
            "method": method,
            "path": path,
            "scheme": scheme,                        # v2.0
            "secure": proto_check["secure"],         # v2.0
            "allowed": True,
            "reason": "",
            "status_code": None,
            "category": "Разрешённый",
        }

        # v2.0: Блокировка незащищённых HTTP-запросов (если enforce_https=True)
        if proto_check["redirect_required"]:
            result["allowed"] = False
            result["reason"] = "Незащищённый протокол HTTP: требуется HTTPS"
            result["status_code"] = 301
            result["category"] = "HTTP → HTTPS редирект"
            self.results.append(result)
            return result

        # Проверка запрещённых путей (локальная, без HTTP-запроса)
        path_lower = decoded_path.lower()
        for forbidden in self.forbidden_paths:
            if forbidden in path_lower:
                result["allowed"] = False
                result["reason"] = f"Запрещённый путь: {forbidden}"
                result["status_code"] = 403
                result["category"] = self._classify_forbidden(forbidden)
                self.results.append(result)
                return result

        # Симуляция ответа сервера для разрешённых путей
        simulated_code = self._simulated_responses.get(decoded_path, 404)
        result["status_code"] = simulated_code

        if simulated_code == 200:
            result["allowed"] = True
            result["reason"] = "Страница существует"
            result["category"] = "Разрешённый"
        elif simulated_code == 403:
            result["allowed"] = False
            result["reason"] = "Доступ запрещён сервером"
            result["category"] = "Заблокированный сервером"
        else:
            result["allowed"] = False
            result["reason"] = f"HTTP {simulated_code} — не найдено"
            result["category"] = "Не найден"

        self.results.append(result)
        return result

    def _classify_forbidden(self, forbidden_path):
        """Классификация запрещённого пути по категории угрозы."""
        admin_paths   = ["/admin/", "/administrator/", "/wp-admin/", "/console/", "/dashboard/"]
        system_paths  = ["/.git/", "/.env", "/config/", "/settings/", "/conf/", "/etc/", ".npmrc"]
        backup_paths  = ["/backup/", "/temp/", "/tmp/", "/cache/", "/logs/", "/back.sql"]
        sensitive_paths = ["/private/", "/secret/", "/credentials/", "/passwd", "/shadow"]
        hidden_paths  = ["/.htaccess", "/.htpasswd", "/.svn/", "/.idea/", "/.vscode/"]

        if forbidden_path in admin_paths:
            return "Адм. панели"
        elif forbidden_path in system_paths:
            return "Системные файлы"
        elif forbidden_path in backup_paths:
            return "Бэкапы/Временные"
        elif forbidden_path in sensitive_paths:
            return "Чувств. данные"
        elif forbidden_path in hidden_paths:
            return "Скрытые файлы"
        return "Запрещённый"

    def get_statistics(self):
        """
        Получение статистики по проверенным запросам.
        v2.0: добавлено поле http_violations в возвращаемый словарь.
        """
        total   = len(self.results)
        blocked = sum(1 for r in self.results if not r["allowed"])
        allowed = total - blocked

        # Подсчёт по категориям угроз
        categories = {}
        for r in self.results:
            cat = r["category"]
            categories[cat] = categories.get(cat, 0) + 1

        # Подсчёт по HTTP-методам
        methods = {}
        for r in self.results:
            m = r["method"]
            methods[m] = methods.get(m, 0) + 1

        # Подсчёт по кодам ответа
        status_codes = {}
        for r in self.results:
            code = str(r["status_code"]) if r["status_code"] else "N/A"
            status_codes[code] = status_codes.get(code, 0) + 1

        return {
            "total": total,
            "blocked": blocked,
            "allowed": allowed,
            "block_rate": round((blocked / total * 100), 1) if total > 0 else 0,
            "categories": categories,
            "methods": methods,
            "status_codes": status_codes,
            "http_violations": self.http_violations,    # v2.0
        }


# ---------------------------------------------------------------------------
# Функция массового прогона проверок (расширена HTTPS/HTTP сценариями)
# ---------------------------------------------------------------------------
def run_security_checks():
    """
    Запуск проверок безопасности с расширенным набором тестовых путей.
    v2.0: добавлены сценарии проверки HTTP (незащищённого) протокола.
    Возвращает объект защиты с заполненными результатами.
    """
    protector = ForcedBrowsingProtection(enforce_https=True)

    # Тестовые запросы: (путь, HTTP-метод, схема, описание)
    test_paths = [
        # Разрешённые страницы через HTTPS (корректный сценарий)
        ("/", "GET", "https", "Главная страница (HTTPS)"),
        ("/about/", "GET", "https", "О компании (HTTPS)"),
        ("/contacts/", "GET", "https", "Контакты (HTTPS)"),
        ("/news/", "GET", "https", "Новости (HTTPS)"),
        ("/services/", "GET", "https", "Услуги (HTTPS)"),
        # v2.0: Те же страницы через незащищённый HTTP — ожидается редирект
        ("/", "GET", "http", "Главная (HTTP — редирект)"),
        ("/about/", "GET", "http", "О компании (HTTP — редирект)"),
        # Административные панели (HTTPS)
        ("/admin/", "GET", "https", "Стандартная админ-панель"),
        ("/wp-admin/", "GET", "https", "WordPress-панель"),
        ("/administrator/", "GET", "https", "Альт. админ-панель"),
        ("/dashboard/", "GET", "https", "Дашборд"),
        ("/console/", "GET", "https", "Консоль"),
        # Системные и конфигурационные файлы
        ("/.git/config", "GET", "https", "Git-конфигурация"),
        ("/.env", "GET", "https", "Переменные окружения"),
        ("/config/", "GET", "https", "Директория конфигурации"),
        ("/settings/", "GET", "https", "Настройки"),
        (".npmrc", "GET", "https", "NPM-конфиг"),
        # Бэкапы и временные файлы
        ("/backup/", "GET", "https", "Директория резервных копий"),
        ("/tmp/", "GET", "https", "Временная директория"),
        ("/logs/", "GET", "https", "Директория логов"),
        ("/back.sql", "GET", "https", "SQL-дамп базы данных"),
        # Чувствительные данные
        ("/private/", "GET", "https", "Приватная директория"),
        ("/secret/", "GET", "https", "Секретная директория"),
        ("/passwd", "GET", "https", "Файл паролей"),
        ("/credentials/", "GET", "https", "Учётные данные"),
        # Скрытые файлы
        ("/.htaccess", "GET", "https", "Apache-конфигурация"),
        ("/.htpasswd", "GET", "https", "Файл паролей Apache"),
        ("/.svn/", "GET", "https", "SVN-директория"),
        ("/.idea/", "GET", "https", "IDE-директория"),
        # Несуществующие страницы
        ("/nonexistent123", "GET", "https", "Несуществующая страница"),
        ("/old-page/", "GET", "https", "Устаревшая страница"),
        # POST-запросы к запрещённым ресурсам
        ("/admin/", "POST", "https", "POST к админке"),
        ("/.env", "POST", "https", "POST к .env"),
    ]

    for path, method, scheme, _ in test_paths:
        protector.check_path(path, method, scheme)

    return protector


# ---------------------------------------------------------------------------
# Middleware: принудительный редирект HTTP → HTTPS (v2.0)
# ---------------------------------------------------------------------------
class HttpsRedirectMiddleware:
    """
    Django Middleware для принудительного перенаправления HTTP → HTTPS.
    Подключается в settings.py в список MIDDLEWARE.
    В режиме DEBUG редирект не выполняется (для удобства разработки).
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # В режиме отладки редирект не применяется
        from django.conf import settings as django_settings
        if not django_settings.DEBUG and not request.is_secure():
            # Формируем HTTPS-URL из текущего HTTP-запроса
            https_url = "https://" + request.get_host() + request.get_full_path()
            return redirect(https_url, permanent=True)

        response = self.get_response(request)

        # Добавляем заголовки безопасности ко всем HTTPS-ответам
        if request.is_secure() or django_settings.DEBUG:
            for header, value in SECURITY_HEADERS.items():
                response[header] = value

        return response


# ---------------------------------------------------------------------------
# Главное представление
# ---------------------------------------------------------------------------
def index(request):
    """
    Главное представление: запускает проверки безопасности
    и передаёт данные шаблону для визуализации нескольких графиков.
    v2.0: в контекст добавлены данные о HTTP-нарушениях.
    """
    # Запуск системы защиты и сбор результатов
    protector = run_security_checks()
    stats = protector.get_statistics()
    results = protector.results

    # --- Данные для графиков (JSON для Chart.js) ---

    # График 1: Круговая диаграмма — разрешено vs заблокировано
    pie_data = {
        "labels": ["Заблокировано", "Разрешено"],
        "data": [stats["blocked"], stats["allowed"]],
        "colors": ["#ef4444", "#22c55e"],
    }

    # График 2: Столбчатая диаграмма — количество по категориям угроз
    categories = stats["categories"]
    cat_colors = {
        "Адм. панели":              "#ef4444",
        "Системные файлы":          "#f97316",
        "Бэкапы/Временные":         "#eab308",
        "Чувств. данные":           "#8b5cf6",
        "Скрытые файлы":            "#ec4899",
        "Разрешённый":              "#22c55e",
        "Не найден":                "#94a3b8",
        "Заблокированный сервером": "#f97316",
        "HTTP → HTTPS редирект":    "#3b82f6",  # v2.0
    }
    bar_data = {
        "labels": list(categories.keys()),
        "data":   list(categories.values()),
        "colors": [cat_colors.get(k, "#3b82f6") for k in categories.keys()],
    }

    # График 3: Кольцевая диаграмма — коды HTTP-ответов
    status_codes = stats["status_codes"]
    status_colors_map = {
        "200": "#22c55e",
        "301": "#3b82f6",   # v2.0: HTTPS-редирект
        "403": "#ef4444",
        "404": "#f97316",
        "N/A": "#94a3b8",
    }
    doughnut_data = {
        "labels": [f"HTTP {k}" for k in status_codes.keys()],
        "data":   list(status_codes.values()),
        "colors": [status_colors_map.get(k, "#94a3b8") for k in status_codes.keys()],
    }

    # График 4: Горизонтальная столбчатая — ТОП причин блокировки
    blocked_results = [r for r in results if not r["allowed"]]
    reasons = {}
    for r in blocked_results:
        reason = r["reason"][:45]
        reasons[reason] = reasons.get(reason, 0) + 1
    top_reasons = dict(sorted(reasons.items(), key=lambda x: x[1], reverse=True)[:8])
    hbar_data = {
        "labels": list(top_reasons.keys()),
        "data":   list(top_reasons.values()),
        "colors": ["#ef4444", "#f97316", "#eab308", "#8b5cf6",
                   "#ec4899", "#3b82f6", "#06b6d4", "#84cc16"],
    }

    context = {
        "target_url":     protector.target_url,
        "results":        results,
        "stats":          stats,
        "pie_data":       json.dumps(pie_data,     ensure_ascii=False),
        "bar_data":       json.dumps(bar_data,     ensure_ascii=False),
        "doughnut_data":  json.dumps(doughnut_data, ensure_ascii=False),
        "hbar_data":      json.dumps(hbar_data,    ensure_ascii=False),
        "generated_at":   datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
        "enforce_https":  protector.enforce_https,          # v2.0
        "http_violations": stats["http_violations"],        # v2.0
        "security_headers": protector.get_security_headers(),  # v2.0
    }

    return render(request, "security/index.html", context)


def flowchart(request):
    return render(request, "security/flowchart.html", {})
