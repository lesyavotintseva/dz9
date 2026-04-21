"""
Модульные (unit) тесты контейнера защиты от форсированного веб-браузинга.

Реализация автоматизированного тестирования на базе встроенного фреймворка
unittest (через django.test.TestCase). Покрывают:
  * корректную инициализацию контейнера;
  * блокировку запрещённых путей разных категорий;
  * пропуск разрешённых путей;
  * корректность возвращаемых HTTP-кодов;
  * декодирование URL-кодированных путей;
  * сбор статистики;
  * классификацию угроз;
  * работу HTTP-метода POST;
  * работу представления index (интеграционная проверка).
"""

from django.test import TestCase, Client
from django.urls import reverse

from security.views import ForcedBrowsingProtection, run_security_checks


class ForcedBrowsingProtectionInitTests(TestCase):
    """Тесты инициализации контейнера."""

    def test_default_target_url(self):
        protector = ForcedBrowsingProtection()
        self.assertEqual(protector.target_url, "https://russneft.ru")

    def test_custom_target_url(self):
        protector = ForcedBrowsingProtection(target_url="https://example.com")
        self.assertEqual(protector.target_url, "https://example.com")

    def test_initial_results_empty(self):
        protector = ForcedBrowsingProtection()
        self.assertEqual(protector.results, [])

    def test_forbidden_paths_loaded(self):
        protector = ForcedBrowsingProtection()
        self.assertIn("/admin/", protector.forbidden_paths)
        self.assertIn("/.env", protector.forbidden_paths)


class ForbiddenPathDetectionTests(TestCase):
    """Тесты блокировки запрещённых путей по категориям."""

    def setUp(self):
        self.protector = ForcedBrowsingProtection()

    def test_admin_panel_blocked(self):
        result = self.protector.check_path("/admin/")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["status_code"], 403)
        self.assertEqual(result["category"], "Адм. панели")

    def test_wp_admin_blocked(self):
        result = self.protector.check_path("/wp-admin/")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["category"], "Адм. панели")

    def test_env_file_blocked(self):
        result = self.protector.check_path("/.env")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["category"], "Системные файлы")

    def test_git_dir_blocked(self):
        result = self.protector.check_path("/.git/config")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["category"], "Системные файлы")

    def test_backup_blocked(self):
        result = self.protector.check_path("/backup/")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["category"], "Бэкапы/Временные")

    def test_passwd_blocked(self):
        result = self.protector.check_path("/passwd")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["category"], "Чувств. данные")

    def test_htaccess_blocked(self):
        result = self.protector.check_path("/.htaccess")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["category"], "Скрытые файлы")


class AllowedPathTests(TestCase):
    """Тесты пропуска разрешённых путей."""

    def setUp(self):
        self.protector = ForcedBrowsingProtection()

    def test_root_allowed(self):
        result = self.protector.check_path("/")
        self.assertTrue(result["allowed"])
        self.assertEqual(result["status_code"], 200)
        self.assertEqual(result["category"], "Разрешённый")

    def test_about_allowed(self):
        result = self.protector.check_path("/about/")
        self.assertTrue(result["allowed"])
        self.assertEqual(result["status_code"], 200)

    def test_unknown_path_returns_404(self):
        result = self.protector.check_path("/nonexistent123")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["status_code"], 404)
        self.assertEqual(result["category"], "Не найден")


class UrlDecodingTests(TestCase):
    """Тесты декодирования URL-кодированных путей (защита от обхода)."""

    def setUp(self):
        self.protector = ForcedBrowsingProtection()

    def test_url_encoded_admin_blocked(self):
        # %2Fadmin%2F = /admin/
        result = self.protector.check_path("%2Fadmin%2F")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["status_code"], 403)

    def test_url_encoded_env_blocked(self):
        result = self.protector.check_path("%2F.env")
        self.assertFalse(result["allowed"])


class StatisticsTests(TestCase):
    """Тесты подсчёта статистики."""

    def test_empty_statistics(self):
        protector = ForcedBrowsingProtection()
        stats = protector.get_statistics()
        self.assertEqual(stats["total"], 0)
        self.assertEqual(stats["blocked"], 0)
        self.assertEqual(stats["allowed"], 0)
        self.assertEqual(stats["block_rate"], 0)

    def test_statistics_after_checks(self):
        protector = ForcedBrowsingProtection()
        protector.check_path("/")            # allowed
        protector.check_path("/admin/")      # blocked
        protector.check_path("/.env")        # blocked
        stats = protector.get_statistics()
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["blocked"], 2)
        self.assertEqual(stats["allowed"], 1)
        self.assertAlmostEqual(stats["block_rate"], 66.7, places=1)

    def test_categories_counted(self):
        protector = ForcedBrowsingProtection()
        protector.check_path("/admin/")
        protector.check_path("/wp-admin/")
        protector.check_path("/.env")
        stats = protector.get_statistics()
        self.assertEqual(stats["categories"]["Адм. панели"], 2)
        self.assertEqual(stats["categories"]["Системные файлы"], 1)


class HttpMethodTests(TestCase):
    """Тесты учёта HTTP-методов."""

    def test_post_to_admin_blocked(self):
        protector = ForcedBrowsingProtection()
        result = protector.check_path("/admin/", method="POST")
        self.assertFalse(result["allowed"])
        self.assertEqual(result["method"], "POST")

    def test_method_in_statistics(self):
        protector = ForcedBrowsingProtection()
        protector.check_path("/", method="GET")
        protector.check_path("/admin/", method="POST")
        stats = protector.get_statistics()
        self.assertEqual(stats["methods"]["GET"], 1)
        self.assertEqual(stats["methods"]["POST"], 1)


class RunSecurityChecksTests(TestCase):
    """Тесты сценария массового запуска проверок."""

    def test_run_returns_protector_with_results(self):
        protector = run_security_checks()
        self.assertGreater(len(protector.results), 0)

    def test_run_blocks_more_than_allows(self):
        protector = run_security_checks()
        stats = protector.get_statistics()
        self.assertGreater(stats["blocked"], stats["allowed"])


class IndexViewTests(TestCase):
    """Интеграционные тесты представления index."""

    def test_index_returns_200(self):
        client = Client()
        response = client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_index_contains_target_url(self):
        client = Client()
        response = client.get("/")
        self.assertIn(b"russneft.ru", response.content)
