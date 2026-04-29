import urllib.request
import urllib.parse
import json


def search_users(query: str) -> list:
    """
    Выполняет поиск пользователей GitHub по запросу через публичный API.

    Args:
        query: Строка поиска (имя пользователя или часть).

    Returns:
        list: Список словарей с полями login, avatar_url, html_url.

    Raises:
        RuntimeError: При ошибке сети или некорректном ответе API.
    """
    encoded = urllib.parse.quote(query)
    url = f"https://api.github.com/search/users?q={encoded}&per_page=20"

    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "github-user-finder-app/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("items", [])
    except Exception as exc:
        raise RuntimeError(f"Ошибка запроса к GitHub API: {exc}") from exc
