"""
Представление для приложения защиты от форсированного веб-браузинга.

Реализует контейнер проверки запрещённых путей (ForcedBrowsingProtection)
и передаёт статистику в HTML-шаблон для визуализации графиков.
"""

import json
import time
from datetime import datetime
from urllib.parse import unquote
from django.shortcuts import render


class ForcedBrowsingProtection:
    """
    Контейнер защиты от форсированного веб-браузинга.
    Функция: проверка запрещённых путей без реальных HTTP-запросов
    (используется симуляция ответов для демонстрационных целей).
    """

    def __init__(self, target_url="https://russneft.ru"):
        self.target_url = target_url
        self.results = []  # Хранит все проверенные запросы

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

    def check_path(self, path, method="GET"):
        """
        Проверка пути на наличие запрещённых паттернов.
        Возвращает словарь с результатом проверки.
        """
        decoded_path = unquote(path)
        timestamp = datetime.now().strftime("%H:%M:%S")

        # Базовая информация о запросе
        result = {
            "timestamp": timestamp,
            "method": method,
            "path": path,
            "allowed": True,
            "reason": "",
            "status_code": None,
            "category": "Разрешённый",
        }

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
        admin_paths = ["/admin/", "/administrator/", "/wp-admin/", "/console/", "/dashboard/"]
        system_paths = ["/.git/", "/.env", "/config/", "/settings/", "/conf/", "/etc/", ".npmrc"]
        backup_paths = ["/backup/", "/temp/", "/tmp/", "/cache/", "/logs/", "/back.sql"]
        sensitive_paths = ["/private/", "/secret/", "/credentials/", "/passwd", "/shadow"]
        hidden_paths = ["/.htaccess", "/.htpasswd", "/.svn/", "/.idea/", "/.vscode/"]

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
        """Получение статистики по проверенным запросам."""
        total = len(self.results)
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
        }


def run_security_checks():
    """
    Запуск проверок безопасности с набором тестовых путей.
    Возвращает объект защиты с заполненными результатами.
    """
    protector = ForcedBrowsingProtection()

    # Тестовые запросы: (путь, HTTP-метод, описание)
    test_paths = [
        # Разрешённые страницы сайта
        ("/", "GET", "Главная страница"),
        ("/about/", "GET", "О компании"),
        ("/contacts/", "GET", "Контакты"),
        ("/news/", "GET", "Новости"),
        ("/services/", "GET", "Услуги"),
        # Административные панели
        ("/admin/", "GET", "Стандартная админ-панель"),
        ("/wp-admin/", "GET", "WordPress-панель"),
        ("/administrator/", "GET", "Альт. админ-панель"),
        ("/dashboard/", "GET", "Дашборд"),
        ("/console/", "GET", "Консоль"),
        # Системные и конфигурационные файлы
        ("/.git/config", "GET", "Git-конфигурация"),
        ("/.env", "GET", "Переменные окружения"),
        ("/config/", "GET", "Директория конфигурации"),
        ("/settings/", "GET", "Настройки"),
        (".npmrc", "GET", "NPM-конфиг"),
        # Бэкапы и временные файлы
        ("/backup/", "GET", "Директория резервных копий"),
        ("/tmp/", "GET", "Временная директория"),
        ("/logs/", "GET", "Директория логов"),
        ("/back.sql", "GET", "SQL-дамп базы данных"),
        # Чувствительные данные
        ("/private/", "GET", "Приватная директория"),
        ("/secret/", "GET", "Секретная директория"),
        ("/passwd", "GET", "Файл паролей"),
        ("/credentials/", "GET", "Учётные данные"),
        # Скрытые файлы
        ("/.htaccess", "GET", "Apache-конфигурация"),
        ("/.htpasswd", "GET", "Файл паролей Apache"),
        ("/.svn/", "GET", "SVN-директория"),
        ("/.idea/", "GET", "IDE-директория"),
        # Несуществующие страницы
        ("/nonexistent123", "GET", "Несуществующая страница"),
        ("/old-page/", "GET", "Устаревшая страница"),
        # POST-запросы к запрещённым ресурсам
        ("/admin/", "POST", "POST к админке"),
        ("/.env", "POST", "POST к .env"),
    ]

    for path, method, _ in test_paths:
        protector.check_path(path, method)

    return protector


def index(request):
    """
    Главное представление: запускает проверки безопасности
    и передаёт данные шаблону для визуализации нескольких графиков.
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
        "Адм. панели": "#ef4444",
        "Системные файлы": "#f97316",
        "Бэкапы/Временные": "#eab308",
        "Чувств. данные": "#8b5cf6",
        "Скрытые файлы": "#ec4899",
        "Разрешённый": "#22c55e",
        "Не найден": "#94a3b8",
        "Заблокированный сервером": "#f97316",
    }
    bar_data = {
        "labels": list(categories.keys()),
        "data": list(categories.values()),
        "colors": [cat_colors.get(k, "#3b82f6") for k in categories.keys()],
    }

    # График 3: Кольцевая диаграмма — коды HTTP-ответов
    status_codes = stats["status_codes"]
    status_colors_map = {
        "200": "#22c55e",
        "403": "#ef4444",
        "404": "#f97316",
        "N/A": "#94a3b8",
    }
    doughnut_data = {
        "labels": [f"HTTP {k}" for k in status_codes.keys()],
        "data": list(status_codes.values()),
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
        "data": list(top_reasons.values()),
        "colors": ["#ef4444", "#f97316", "#eab308", "#8b5cf6",
                   "#ec4899", "#3b82f6", "#06b6d4", "#84cc16"],
    }

    context = {
        "target_url": protector.target_url,
        "results": results,
        "stats": stats,
        "pie_data": json.dumps(pie_data, ensure_ascii=False),
        "bar_data": json.dumps(bar_data, ensure_ascii=False),
        "doughnut_data": json.dumps(doughnut_data, ensure_ascii=False),
        "hbar_data": json.dumps(hbar_data, ensure_ascii=False),
        "generated_at": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
    }

    return render(request, "security/index.html", context)
