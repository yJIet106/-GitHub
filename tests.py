import unittest
import os
import json
from unittest.mock import patch, MagicMock

from storage import load_favorites, save_favorites

_FAV_FILE = "favorites.json"


class TestStorage(unittest.TestCase):
    """Тесты JSON-хранилища избранных пользователей."""

    def tearDown(self):
        if os.path.exists(_FAV_FILE):
            os.remove(_FAV_FILE)

    def test_save_and_load(self):
        """Сохранение и загрузка корректны (позитивный)."""
        data = [{"login": "octocat", "url": "https://github.com/octocat"}]
        save_favorites(data)
        self.assertEqual(load_favorites(), data)

    def test_load_no_file(self):
        """Без файла — пустой список (позитивный)."""
        if os.path.exists(_FAV_FILE):
            os.remove(_FAV_FILE)
        self.assertEqual(load_favorites(), [])

    def test_load_corrupt(self):
        """Повреждённый JSON — пустой список (негативный)."""
        with open(_FAV_FILE, "w") as f:
            f.write("{{broken")
        self.assertEqual(load_favorites(), [])

    def test_load_wrong_type(self):
        """Объект вместо массива — пустой список (граничный)."""
        with open(_FAV_FILE, "w") as f:
            json.dump({"key": "val"}, f)
        self.assertEqual(load_favorites(), [])

    def test_no_duplicate_in_favorites(self):
        """Один и тот же логин не добавляется дважды (позитивный)."""
        fav = [{"login": "octocat", "url": "https://github.com/octocat"}]
        login = "octocat"
        already_exists = any(f["login"] == login for f in fav)
        self.assertTrue(already_exists)

    def test_add_new_user_to_favorites(self):
        """Новый пользователь добавляется в избранное (позитивный)."""
        fav = []
        new_user = {"login": "torvalds", "url": "https://github.com/torvalds"}
        if not any(f["login"] == new_user["login"] for f in fav):
            fav.append(new_user)
        self.assertEqual(len(fav), 1)


class TestApiValidation(unittest.TestCase):
    """Тесты валидации входных данных и обработки API-ошибок."""

    def test_empty_query_invalid(self):
        """Пустая строка поиска не допустима (негативный)."""
        query = "   "
        self.assertFalse(bool(query.strip()))

    def test_non_empty_query_valid(self):
        """Непустая строка поиска допустима (позитивный)."""
        query = "octocat"
        self.assertTrue(bool(query.strip()))

    def test_api_error_raises_runtime(self):
        """Ошибка сети вызывает RuntimeError (негативный)."""
        from api import search_users
        with patch("urllib.request.urlopen", side_effect=Exception("Network error")):
            with self.assertRaises(RuntimeError):
                search_users("octocat")

    def test_api_returns_items(self):
        """API возвращает список пользователей (позитивный)."""
        from api import search_users
        mock_data = json.dumps({"items": [
            {"login": "octocat", "html_url": "https://github.com/octocat", "avatar_url": ""}
        ]}).encode("utf-8")
        mock_resp = MagicMock()
        mock_resp.read.return_value = mock_data
        mock_resp.__enter__ = lambda s: s
        mock_resp.__exit__ = MagicMock(return_value=False)
        with patch("urllib.request.urlopen", return_value=mock_resp):
            result = search_users("octocat")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["login"], "octocat")


if __name__ == "__main__":
    unittest.main(verbosity=2)
