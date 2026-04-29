import tkinter as tk
from tkinter import ttk, messagebox
import threading

from api import search_users
from storage import load_favorites, save_favorites


def on_search():
    """Запускает поиск пользователей GitHub в отдельном потоке."""
    query = search_entry.get().strip()
    if not query:
        messagebox.showerror("Ошибка", "Поле поиска не должно быть пустым.")
        return

    search_btn.config(state=tk.DISABLED, text="Поиск…")
    status_var.set("Выполняется поиск…")

    def worker():
        try:
            results = search_users(query)
            root.after(0, lambda: show_results(results))
        except RuntimeError as exc:
            root.after(0, lambda: messagebox.showerror("Ошибка API", str(exc)))
        finally:
            root.after(0, lambda: search_btn.config(state=tk.NORMAL, text="🔍  Найти"))

    threading.Thread(target=worker, daemon=True).start()


def show_results(users: list):
    """Отображает результаты поиска в списке."""
    search_listbox.delete(0, tk.END)
    search_results.clear()
    search_results.extend(users)

    if not users:
        status_var.set("Ничего не найдено.")
        return

    for user in users:
        search_listbox.insert(tk.END, f'@{user["login"]}  —  {user["html_url"]}')
    status_var.set(f"Найдено: {len(users)} пользователей.")


def on_add_favorite():
    """Добавляет выбранного пользователя в избранное."""
    selection = search_listbox.curselection()
    if not selection:
        messagebox.showinfo("Нет выбора", "Выберите пользователя из списка результатов.")
        return

    idx = selection[0]
    if idx >= len(search_results):
        return

    user = search_results[idx]
    login = user["login"]

    if any(f["login"] == login for f in favorites):
        messagebox.showinfo("Уже в избранном", f"@{login} уже добавлен в избранное.")
        return

    favorites.append({"login": login, "url": user["html_url"]})
    save_favorites(favorites)
    refresh_favorites()
    status_var.set(f"@{login} добавлен в избранное.")


def refresh_favorites():
    """Обновляет список избранных пользователей."""
    fav_listbox.delete(0, tk.END)
    for fav in favorites:
        fav_listbox.insert(tk.END, f'@{fav["login"]}  —  {fav["url"]}')


# ── Главное окно ──────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("GitHub User Finder — Поиск пользователей")
root.geometry("760x620")
root.resizable(False, False)

# ── Поиск ─────────────────────────────────────────────────────────────────────
search_frm = tk.LabelFrame(root, text="Поиск пользователей GitHub", padx=10, pady=8)
search_frm.pack(fill=tk.X, padx=12, pady=8)

tk.Label(search_frm, text="Имя пользователя:").pack(side=tk.LEFT)
search_entry = tk.Entry(search_frm, width=36)
search_entry.pack(side=tk.LEFT, padx=8)
search_entry.bind("<Return>", lambda _: on_search())

search_btn = tk.Button(
    search_frm, text="🔍  Найти", command=on_search,
    bg="#24292E", fg="white", padx=12, pady=4,
)
search_btn.pack(side=tk.LEFT)

# ── Результаты поиска ─────────────────────────────────────────────────────────
res_frm = tk.LabelFrame(root, text="Результаты поиска", padx=8, pady=6)
res_frm.pack(fill=tk.BOTH, padx=12, pady=4, expand=False)

search_listbox = tk.Listbox(res_frm, height=8, font=("Consolas", 9))
sb1 = ttk.Scrollbar(res_frm, orient=tk.VERTICAL, command=search_listbox.yview)
search_listbox.configure(yscrollcommand=sb1.set)
search_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
sb1.pack(side=tk.RIGHT, fill=tk.Y)

tk.Button(
    root, text="⭐  Добавить в избранное", command=on_add_favorite,
    bg="#F9A825", fg="black", padx=12, pady=4,
).pack(anchor=tk.W, padx=14, pady=4)

# ── Избранные ─────────────────────────────────────────────────────────────────
fav_frm = tk.LabelFrame(root, text="Избранные пользователи", padx=8, pady=6)
fav_frm.pack(fill=tk.BOTH, expand=True, padx=12, pady=4)

fav_listbox = tk.Listbox(fav_frm, height=8, font=("Consolas", 9))
sb2 = ttk.Scrollbar(fav_frm, orient=tk.VERTICAL, command=fav_listbox.yview)
fav_listbox.configure(yscrollcommand=sb2.set)
fav_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
sb2.pack(side=tk.RIGHT, fill=tk.Y)

# ── Статус ────────────────────────────────────────────────────────────────────
status_var = tk.StringVar(value="Готово.")
tk.Label(root, textvariable=status_var, anchor=tk.W, fg="gray").pack(
    fill=tk.X, padx=14, pady=2)

# ── Загрузка избранных ────────────────────────────────────────────────────────
search_results = []
favorites = load_favorites()
refresh_favorites()

root.mainloop()
