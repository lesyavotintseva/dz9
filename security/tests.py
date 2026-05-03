"""
Модульные (unit) и интеграционные тесты контейнера защиты.

Версия 2.0 — расширены для ЛР8 (сопровождение ПО):
  * добавлены тесты проверки протокола HTTPS/HTTP;
  * добавлены тесты принудительного редиректа HTTP → HTTPS;
  * добавлены тесты заголовков безопасности;
  * добавлены тесты расширенной статистики (http_violations);
  * добавлены тесты HttpsRedirectMiddleware;
  * сохранены все 25 оригинальных тестов из ЛР7.

Запуск: python manage.py test security -v 2
"""

from django.test import TestCase, Client, RequestFactory
from django.http import HttpResponse

from security.views import (
    ForcedBrowsingProtection,
    HttpsRedirectMiddleware,
    SECURITY_HEADERS,
    run_security_checks,
)


# ===========================================================================
# БЛОК 1: Оригинальные тесты ЛР7 (сохранены без изменений)
# ===========================================================================

class ForcedBrowsingProtectionInitTests(TestCase):
    """Тесты инициализации контейнера."""

    def test_default_target_url(self):
        # По умолчанию контейнер настроен на сайт ПАО «Русснефть»
        protector = ForcedBrowsingProtection()
        self.assertEqual(protector.target_url, "https://russneft.ru")

    def test_custom_target_url(self):
        # Конструктор должен принимать произвольный URL
        protector = ForcedBrowsingProtection(target_url="https://example.com")
        self.assertEqual(protector.target_url, "https://example.com")

    def test_initial_results_empty(self):
        # До первой проверки журнал результатов должен быть пуст
        protector = ForcedBrowsingProtection()
        self.assertEqual(protector.results, [])

    def test_forbidden_paths_loaded(self):
        # Проверяем, что список запрещённых путей загружен и содержит ключевые записи
        protector = ForcedBrowsingProtection()
        self.assertIn("/admin/", protector.forbidden_paths)
        self.assertIn("/.env", protector.forbidden_paths)


class ForbiddenPathDetectionTests(TestCase):
    """Тесты блокировки запрещённых путей по категориям."""

    def setUp(self):
        # Общий контейнер для всех тестов класса (HTTPS, чтобы не мешал редирект)
        self.protector = ForcedBrowsingProtection(enforce_https=False)

    def test_admin_panel_blocked(self):
        # Категория «Адм. панели» — стандартная админка
        result = self.protector.check_path("/admin/")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["status_code"], 403)
        self.assertEqual(result["category"], "Адм. панели")

    def test_wp_admin_blocked(self):
        # Категория «Адм. панели» — панель WordPress
        result = self.protector.check_path("/wp-admin/")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["category"], "Адм. панели")

    def test_env_file_blocked(self):
        # Категория «Системные файлы» — файл переменных окружения
        result = self.protector.check_path("/.env")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["category"], "Системные файлы")

    def test_git_dir_blocked(self):
        # Категория «Системные файлы» — служебные файлы git
        result = self.protector.check_path("/.git/config")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["category"], "Системные файлы")

    def test_backup_blocked(self):
        # Категория «Бэкапы/Временные» — каталог резервных копий
        result = self.protector.check_path("/backup/")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["category"], "Бэкапы/Временные")

    def test_passwd_blocked(self):
        # Категория «Чувств. данные» — системный файл паролей
        result = self.protector.check_path("/passwd")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["category"], "Чувств. данные")

    def test_htaccess_blocked(self):
        # Категория «Скрытые файлы» — конфигурация Apache
        result = self.protector.check_path("/.htaccess")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["category"], "Скрытые файлы")


class AllowedPathTests(TestCase):
    """Тесты пропуска разрешённых путей."""

    def setUp(self):
        # enforce_https=False, чтобы изолировать проверку путей от проверки протокола
        self.protector = ForcedBrowsingProtection(enforce_https=False)

    def test_root_allowed(self):
        # Главная страница должна возвращать HTTP 200 и быть разрешена
        result = self.protector.check_path("/")
        self.assertTrue(result["allowed"])
        self.assertEqual(result["status_code"], 200)
        self.assertEqual(result["category"], "Разрешённый")

    def test_about_allowed(self):
        # Публичная страница «О компании» — также разрешённый ресурс
        result = self.protector.check_path("/about/")
        self.assertTrue(result["allowed"])
        self.assertEqual(result["status_code"], 200)

    def test_unknown_path_returns_404(self):
        # Незнакомый путь должен помечаться как «Не найден» (HTTP 404)
        result = self.protector.check_path("/nonexistent123")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["status_code"], 404)
        self.assertEqual(result["category"], "Не найден")


class UrlDecodingTests(TestCase):
    """Тесты декодирования URL-кодированных путей (защита от обхода)."""

    def setUp(self):
        self.protector = ForcedBrowsingProtection(enforce_https=False)

    def test_url_encoded_admin_blocked(self):
        # Попытка обхода: %2Fadmin%2F == /admin/, должно блокироваться
        result = self.protector.check_path("%2Fadmin%2F")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["status_code"], 403)

    def test_url_encoded_env_blocked(self):
        # Попытка обхода: %2F.env == /.env, фильтр обязан сработать
        result = self.protector.check_path("%2F.env")
        self.assertFalse(result["allowed"])


class StatisticsTests(TestCase):
    """Тесты подсчёта статистики."""

    def test_empty_statistics(self):
        # Без проверок все агрегаты — нулевые
        protector = ForcedBrowsingProtection()
        stats = protector.get_statistics()
        self.assertEqual(stats["total"], 0)
        self.assertEqual(stats["blocked"], 0)
        self.assertEqual(stats["allowed"], 0)
        self.assertEqual(stats["block_rate"], 0)

    def test_statistics_after_checks(self):
        # Имитируем смешанный сценарий: 1 разрешён + 2 заблокированы
        protector = ForcedBrowsingProtection(enforce_https=False)
        protector.check_path("/")            # allowed
        protector.check_path("/admin/")      # blocked
        protector.check_path("/.env")        # blocked
        stats = protector.get_statistics()
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["blocked"], 2)
        self.assertEqual(stats["allowed"], 1)
        # Доля блокировок: 2/3 ≈ 66,7%
        self.assertAlmostEqual(stats["block_rate"], 66.7, places=1)

    def test_categories_counted(self):
        # Проверяем корректность подсчёта по категориям угроз
        protector = ForcedBrowsingProtection(enforce_https=False)
        protector.check_path("/admin/")
        protector.check_path("/wp-admin/")
        protector.check_path("/.env")
        stats = protector.get_statistics()
        self.assertEqual(stats["categories"]["Адм. панели"], 2)
        self.assertEqual(stats["categories"]["Системные файлы"], 1)


class HttpMethodTests(TestCase):
    """Тесты учёта HTTP-методов."""

    def test_post_to_admin_blocked(self):
        # Блокировка должна работать независимо от HTTP-метода
        protector = ForcedBrowsingProtection(enforce_https=False)
        result = protector.check_path("/admin/", method="POST")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["method"], "POST")

    def test_method_in_statistics(self):
        # В статистике должны быть учтены оба метода
        protector = ForcedBrowsingProtection(enforce_https=False)
        protector.check_path("/", method="GET")
        protector.check_path("/admin/", method="POST")
        stats = protector.get_statistics()
        self.assertEqual(stats["methods"]["GET"], 1)
        self.assertEqual(stats["methods"]["POST"], 1)


class RunSecurityChecksTests(TestCase):
    """Тесты сценария массового запуска проверок."""

    def test_run_returns_protector_with_results(self):
        # Сценарий должен сформировать непустой журнал проверок
        protector = run_security_checks()
        self.assertGreater(len(protector.results), 0)

    def test_run_blocks_more_than_allows(self):
        # В тестовом наборе доля заблокированных запросов превышает разрешённые
        protector = run_security_checks()
        stats = protector.get_statistics()
        self.assertGreater(stats["blocked"], stats["allowed"])


class IndexViewTests(TestCase):
    """Интеграционные тесты представления index."""

    def test_index_returns_200(self):
        # Главная страница приложения должна успешно открываться
        client = Client()
        response = client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_index_contains_target_url(self):
        # На странице должен присутствовать целевой домен из ТЗ
        client = Client()
        response = client.get("/")
        self.assertIn(b"russneft.ru", response.content)


# ===========================================================================
# БЛОК 2: Новые тесты ЛР8 — проверка HTTPS-модификации
# ===========================================================================

class EnforceHttpsInitTests(TestCase):
    """Тесты параметра enforce_https (v2.0)."""

    def test_enforce_https_default_true(self):
        # По умолчанию принудительный HTTPS включён
        protector = ForcedBrowsingProtection()
        self.assertTrue(protector.enforce_https)

    def test_enforce_https_can_be_disabled(self):
        # Режим можно отключить для совместимости
        protector = ForcedBrowsingProtection(enforce_https=False)
        self.assertFalse(protector.enforce_https)

    def test_http_violations_counter_init_zero(self):
        # Счётчик HTTP-нарушений при инициализации — ноль
        protector = ForcedBrowsingProtection()
        self.assertEqual(protector.http_violations, 0)


class CheckProtocolTests(TestCase):
    """Тесты метода check_protocol() (v2.0)."""

    def setUp(self):
        self.protector = ForcedBrowsingProtection(enforce_https=True)

    def test_https_is_secure(self):
        # HTTPS-запрос считается безопасным
        result = self.protector.check_protocol("https")
        self.assertTrue(result["secure"])
        self.assertFalse(result["redirect_required"])

    def test_http_is_not_secure(self):
        # HTTP-запрос признаётся небезопасным
        result = self.protector.check_protocol("http")
        self.assertFalse(result["secure"])

    def test_http_requires_redirect_when_enforced(self):
        # При включённом enforce_https HTTP должен инициировать редирект
        result = self.protector.check_protocol("http")
        self.assertTrue(result["redirect_required"])

    def test_http_no_redirect_when_not_enforced(self):
        # Без enforce_https редирект не требуется даже для HTTP
        protector = ForcedBrowsingProtection(enforce_https=False)
        result = protector.check_protocol("http")
        self.assertFalse(result["redirect_required"])

    def test_scheme_case_insensitive(self):
        # Схема нечувствительна к регистру
        result = self.protector.check_protocol("HTTPS")
        self.assertTrue(result["secure"])

    def test_http_increments_violation_counter(self):
        # Каждый HTTP-запрос при enforce_https увеличивает счётчик
        self.protector.check_protocol("http")
        self.protector.check_protocol("http")
        self.assertEqual(self.protector.http_violations, 2)

    def test_https_does_not_increment_violation_counter(self):
        # HTTPS-запросы не увеличивают счётчик нарушений
        self.protector.check_protocol("https")
        self.assertEqual(self.protector.http_violations, 0)


class CheckPathHttpsTests(TestCase):
    """Тесты интеграции check_path() с проверкой протокола (v2.0)."""

    def setUp(self):
        self.protector = ForcedBrowsingProtection(enforce_https=True)

    def test_https_path_allowed(self):
        # Разрешённый путь через HTTPS — должен пройти
        result = self.protector.check_path("/", method="GET", scheme="https")
        self.assertTrue(result["allowed"])
        self.assertEqual(result["status_code"], 200)

    def test_http_path_blocked_with_301(self):
        # Любой путь через HTTP при enforce_https блокируется редиректом 301
        result = self.protector.check_path("/", method="GET", scheme="http")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["status_code"], 301)
        self.assertEqual(result["category"], "HTTP → HTTPS редирект")

    def test_http_admin_returns_301_not_403(self):
        # HTTP-запрос перехватывается раньше проверки пути — возвращает 301
        result = self.protector.check_path("/admin/", method="GET", scheme="http")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["status_code"], 301)

    def test_result_contains_scheme_field(self):
        # Результат проверки должен содержать поле scheme (v2.0)
        result = self.protector.check_path("/", scheme="https")
        self.assertIn("scheme", result)
        self.assertEqual(result["scheme"], "https")

    def test_result_contains_secure_field(self):
        # Результат содержит флаг secure (v2.0)
        result = self.protector.check_path("/", scheme="https")
        self.assertIn("secure", result)
        self.assertTrue(result["secure"])


class SecurityHeadersTests(TestCase):
    """Тесты метода get_security_headers() (v2.0)."""

    def setUp(self):
        self.protector = ForcedBrowsingProtection()

    def test_returns_dict(self):
        # Метод возвращает словарь заголовков
        headers = self.protector.get_security_headers()
        self.assertIsInstance(headers, dict)

    def test_hsts_header_present(self):
        # HSTS-заголовок обязателен для HTTPS
        headers = self.protector.get_security_headers()
        self.assertIn("Strict-Transport-Security", headers)
        self.assertIn("max-age=31536000", headers["Strict-Transport-Security"])

    def test_x_frame_options_present(self):
        # Защита от кликджекинга
        headers = self.protector.get_security_headers()
        self.assertIn("X-Frame-Options", headers)
        self.assertEqual(headers["X-Frame-Options"], "DENY")

    def test_content_security_policy_present(self):
        # CSP-заголовок должен присутствовать
        headers = self.protector.get_security_headers()
        self.assertIn("Content-Security-Policy", headers)

    def test_x_content_type_options_present(self):
        # Запрет MIME-sniffing
        headers = self.protector.get_security_headers()
        self.assertIn("X-Content-Type-Options", headers)
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")

    def test_headers_are_independent_copy(self):
        # Изменение возвращённого словаря не влияет на оригинал
        headers = self.protector.get_security_headers()
        headers["X-Frame-Options"] = "SAMEORIGIN"
        headers2 = self.protector.get_security_headers()
        self.assertEqual(headers2["X-Frame-Options"], "DENY")


class HttpsStatisticsTests(TestCase):
    """Тесты расширенной статистики с HTTP-нарушениями (v2.0)."""

    def test_http_violations_in_stats(self):
        # Поле http_violations должно присутствовать в словаре статистики
        protector = ForcedBrowsingProtection()
        stats = protector.get_statistics()
        self.assertIn("http_violations", stats)

    def test_http_violations_counted_correctly(self):
        # Счётчик должен совпадать с количеством HTTP-запросов
        protector = ForcedBrowsingProtection(enforce_https=True)
        protector.check_path("/", scheme="http")
        protector.check_path("/about/", scheme="http")
        protector.check_path("/", scheme="https")  # не считается
        stats = protector.get_statistics()
        self.assertEqual(stats["http_violations"], 2)

    def test_http_redirect_category_in_stats(self):
        # Категория редиректа должна попасть в статистику
        protector = ForcedBrowsingProtection(enforce_https=True)
        protector.check_path("/", scheme="http")
        stats = protector.get_statistics()
        self.assertIn("HTTP → HTTPS редирект", stats["categories"])

    def test_301_code_in_status_codes(self):
        # Код 301 должен появиться в статистике после HTTP-запроса
        protector = ForcedBrowsingProtection(enforce_https=True)
        protector.check_path("/", scheme="http")
        stats = protector.get_statistics()
        self.assertIn("301", stats["status_codes"])


class HttpsRedirectMiddlewareTests(TestCase):
    """Тесты Django Middleware для редиректа HTTP → HTTPS (v2.0)."""

    def _make_middleware(self):
        # Вспомогательный метод — создаёт middleware с заглушкой
        def dummy_view(request):
            return HttpResponse("OK")
        return HttpsRedirectMiddleware(dummy_view)

    def test_middleware_instantiation(self):
        # Middleware должен успешно инициализироваться
        mw = self._make_middleware()
        self.assertIsNotNone(mw)

    def test_middleware_passes_https_request(self):
        # В режиме DEBUG HTTPS-запрос должен вернуть 200
        factory = RequestFactory()
        request = factory.get("/", secure=True)
        mw = self._make_middleware()
        response = mw(request)
        self.assertEqual(response.status_code, 200)

    def test_middleware_adds_security_headers(self):
        # После обработки ответ должен содержать HSTS-заголовок
        factory = RequestFactory()
        request = factory.get("/", secure=True)
        mw = self._make_middleware()
        response = mw(request)
        self.assertIn("Strict-Transport-Security", response)
