import json
import os

FAVORITES_FILE = "favorites.json"


def load_favorites() -> list:
    """
    Загружает список избранных пользователей из файла favorites.json.

    Returns:
        list: Список записей. Пустой список при отсутствии файла или ошибке.
    """
    if not os.path.exists(FAVORITES_FILE):
        return []
    try:
        with open(FAVORITES_FILE, "r", encoding="utf-8") as fh:
            data = json.load(fh)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_favorites(favorites: list) -> None:
    """
    Сохраняет список избранных пользователей в файл favorites.json.

    Args:
        favorites: Список записей для сохранения.
    """
    with open(FAVORITES_FILE, "w", encoding="utf-8") as fh:
        json.dump(favorites, fh, ensure_ascii=False, indent=2)
