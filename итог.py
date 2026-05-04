import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os

FILENAME = "quotes_history.json"

class QuoteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Quote Generator")
        self.root.geometry("650x750")

        self.quotes = [
            {"text": "Жизнь — это то, что случается с тобой, пока ты строишь другие планы.", "author": "Джон Леннон", "topic": "Жизнь"},
            {"text": "Единственный способ делать великую работу — любить то, что вы делаете.", "author": "Стив Джобс", "topic": "Работа"},
            {"text": "Успех — это способность идти от одной неудачи к другой, не теряя энтузиазма.", "author": "Уинстон Черчилль", "topic": "Успех"},
            {"text": "Будь собой; прочие роли уже заняты.", "author": "Оскар Уайльд", "topic": "Личность"},
            {"text": "Не бойтесь отказаться от хорошего, чтобы стремиться к великому.", "author": "Джон Рокфеллер", "topic": "Мотивация"}
        ]

        self.history = []
        self.setup_ui()
        self.load_history() 

    def setup_ui(self):
        self.quote_label = ttk.Label(self.root, text="Нажмите «Сгенерировать», чтобы получить цитату", 
                                     wraplength=600, font=("Arial", 12, "bold"), justify="center")
        self.quote_label.pack(pady=15)

        self.gen_btn = ttk.Button(self.root, text="🎲 Сгенерировать цитату", command=self.generate_quote)
        self.gen_btn.pack(pady=5)

        ttk.Label(self.root, text="Добавить новую цитату (Текст | Автор | Тема):").pack(pady=(15, 5))
        add_frame = ttk.Frame(self.root)
        add_frame.pack(fill="x", padx=20)

        self.entry_text = ttk.Entry(add_frame, width=30)
        self.entry_text.pack(side="left", padx=2, expand=True, fill="x")
        self.entry_author = ttk.Entry(add_frame, width=15)
        self.entry_author.pack(side="left", padx=2)
        self.entry_topic = ttk.Entry(add_frame, width=12)
        self.entry_topic.pack(side="left", padx=2)
        ttk.Button(add_frame, text="➕", width=3, command=self.add_quote).pack(side="left", padx=2)

        ttk.Label(self.root, text="Фильтр истории (Автор | Тема):").pack(pady=(15, 5))
        filter_frame = ttk.Frame(self.root)
        filter_frame.pack(fill="x", padx=20)

        self.filter_author = ttk.Entry(filter_frame, width=20)
        self.filter_author.pack(side="left", padx=3, expand=True, fill="x")
        self.filter_topic = ttk.Entry(filter_frame, width=20)
        self.filter_topic.pack(side="left", padx=3, expand=True, fill="x")
        ttk.Button(filter_frame, text="🔍", width=3, command=self.apply_filter).pack(side="left", padx=2)
        ttk.Button(filter_frame, text="✖", width=3, command=self.clear_filter).pack(side="left", padx=2)

        ttk.Label(self.root, text="История генераций:").pack(pady=(15, 5))
        list_container = ttk.Frame(self.root)
        list_container.pack(fill="both", expand=True, padx=20, pady=5)

        self.listbox = tk.Listbox(list_container, font=("Consolas", 10))
        self.listbox.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=self.listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.listbox.config(yscrollcommand=scrollbar.set)

        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill="x", padx=20, pady=10)
        ttk.Button(btn_frame, text="💾 Сохранить", command=self.save_history).pack(side="left", padx=5, expand=True, fill="x")
        ttk.Button(btn_frame, text="📂 Загрузить", command=self.load_history_from_file).pack(side="left", padx=5, expand=True, fill="x")

    def generate_quote(self):
        if not self.quotes:
            messagebox.showwarning("Внимание", "Список цитат пуст!")
            return
        
        quote = random.choice(self.quotes)
        self.quote_label.config(text=f"«{quote['text']}»\n— {quote['author']} [{quote['topic']}]")
        self.history.append(quote.copy())
        self.update_history_display()

    def add_quote(self):
        text = self.entry_text.get().strip()
        author = self.entry_author.get().strip()
        topic = self.entry_topic.get().strip()

        if not text or not author or not topic:
            messagebox.showerror("Ошибка", "Все поля должны быть заполнены!")
            return

        self.quotes.append({"text": text, "author": author, "topic": topic})
        messagebox.showinfo("Успех", "Цитата добавлена в базу!")
        self.entry_text.delete(0, tk.END)
        self.entry_author.delete(0, tk.END)
        self.entry_topic.delete(0, tk.END)

    def update_history_display(self, data=None):
        self.listbox.delete(0, tk.END)
        display_data = data if data is not None else self.history
        # Отображаем в обратном порядке (последние сверху)
        for q in reversed(display_data):
            short_text = (q['text'][:45] + "...") if len(q['text']) > 45 else q['text']
            self.listbox.insert(tk.END, f"[{q['topic']}] {q['author']}: {short_text}")

    def apply_filter(self):
        auth = self.filter_author.get().strip().lower()
        top = self.filter_topic.get().strip().lower()
        filtered = [q for q in self.history if 
                    (auth in q["author"].lower()) and (top in q["topic"].lower())]
        self.update_history_display(filtered)

    def clear_filter(self):
        self.filter_author.delete(0, tk.END)
        self.filter_topic.delete(0, tk.END)
        self.update_history_display()

    def save_history(self):
        try:
            with open(FILENAME, "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")

    def load_history(self):
        if os.path.exists(FILENAME):
            try:
                with open(FILENAME, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
                self.update_history_display()
            except Exception:
                self.history = []

    def load_history_from_file(self):
        self.load_history()
        messagebox.showinfo("Загрузка", "История обновлена из файла.")

if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteApp(root)
    
    def on_close():
        app.save_history() 
        root.destroy()
        
    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()
