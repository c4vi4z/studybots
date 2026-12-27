"""First-run tutorial: red frame and arrow on each control. It cannot be skipped."""
import os
import tkinter as tk
from tkinter import ttk

DONE = os.path.join(os.path.expanduser("~"), ".studybots_tutorial_done")
RED = "#e11d2e"

# (tab index, button or box to highlight, Dutch, English)
STEPS = [
    (0, None, "Welkom! Kies eerst je taal.", "Welcome! First choose your language."),
    (0, "1. Open Chrome", "MemoryLab: open hier Chrome en log in.", "MemoryLab: open Chrome here and log in."),
    (0, "Voeg toe >>", "Kies links een lijst en voeg die toe. De volgorde rechts is de volgorde van de kaarten.",
     "Pick a list on the left and add it. The order on the right is the order of the cards."),
    (0, "Lijst maken van pagina", "Nog geen lijst? Open een les in Chrome en klik hier. Controleer daarna het bestand.",
     "No list yet? Open a lesson in Chrome and click here. Check the file afterwards."),
    (0, "3. Start", "Ga in Chrome naar de lessen en start de bot.", "Go to the lessons in Chrome and start the bot."),
    (1, "1. Open Chrome", "Zeeguu: open Chrome en log in.", "Zeeguu: open Chrome and log in."),
    (1, "2. Hoe lezen", "Stel hier in hoe er gelezen wordt.", "Set how articles are read here."),
    (1, "3. Start", "Daarna start je hier.", "Then start here."),
    (2, "1. Open Chrome", "FluentU: open Chrome, log in en open een video.", "FluentU: open Chrome, log in and open a video."),
    (2, "2. Start", "Start de bot.", "Start the bot."),
    (3, "Koppelen", "KWT: vul je school en een nieuwe koppelcode in (Zermelo > Instellingen > Koppel externe applicatie).",
     "KWT: enter your school and a new link code (Zermelo > Instellingen > Koppel externe applicatie)."),
    (3, "Opties ophalen", "Haal de opties op en kies per dag een les.", "Get the options and pick a lesson per day."),
    (3, "Inloggen voor inschrijven", "Log hier één keer in op Zermelo. Dat is nodig om in te schrijven.",
     "Log in to Zermelo here once. Enrolling needs this."),
    (3, "3. Inschrijven", "Hiermee schrijf je je meteen in.", "This enrols you right away."),
    (3, "Bewaar als favorieten", "Wil je dit elke week? Bewaar je keuzes als favorieten.",
     "Want this every week? Save your picks as favourites."),
    (3, "Automatisch inschrijven (op de achtergrond)",
     "Zet dit aan om automatisch ingeschreven te worden. Je computer moet wel aan staan. Je bent klaar!",
     "Tick this to be enrolled automatically. Your computer must be on. You are done!"),
]


def find(widget, texts):
    for child in widget.winfo_children():
        try:
            if str(child.cget("text")) in texts:
                return child
        except tk.TclError:
            pass
        found = find(child, texts)
        if found:
            return found


class Tutorial:
    def __init__(self, root, book, pages, names, set_language):
        self.root, self.book, self.pages = root, book, pages
        self.names, self.set_language = names, set_language
        self.step, self.lang, self.marks = 0, 0, []
        # a panel inside the main window: no popup, and the app stays clickable
        self.card = tk.Frame(root, highlightthickness=4, highlightbackground=RED, highlightcolor=RED,
                             bg=ttk.Style().lookup(".", "background") or None)
        self.text = ttk.Label(self.card, wraplength=340, font=("TkDefaultFont", 14, "bold"))
        self.text.pack(padx=18, pady=14)
        self.row = ttk.Frame(self.card)
        self.row.pack(pady=(0, 14))
        self.show()

    def choose(self, lang):
        self.lang = lang
        self.set_language(lang)
        self.next()

    def next(self):
        self.step += 1
        if self.step < len(STEPS):
            self.show()
            return
        self.clear()
        self.card.destroy()
        self.book.select(0)
        with open(DONE, "w") as f:
            f.write("done")

    def clear(self):
        for mark in self.marks:
            mark.destroy()
        self.marks = []

    def show(self):
        tab, key, nl, en = STEPS[self.step]
        self.clear()
        for child in self.row.winfo_children():
            child.destroy()
        self.book.select(tab)
        self.text.configure(text=f"{self.step + 1}/{len(STEPS)}  " + (nl, en)[self.lang])
        if key is None:
            ttk.Button(self.row, text="Nederlands", command=lambda: self.choose(0)).pack(side="left", padx=6)
            ttk.Button(self.row, text="English", command=lambda: self.choose(1)).pack(side="left", padx=6)
        else:
            button = ttk.Button(self.row, text=("Volgende", "Next")[self.lang], command=self.next, state="disabled")
            button.pack()
            # short wait so people cannot click straight through
            self.card.after(2000, lambda: button.winfo_exists() and button.configure(state="normal"))
        self.root.after(150, self.point, key)

    def point(self, key):
        self.root.update_idletasks()
        rx, ry = self.root.winfo_rootx(), self.root.winfo_rooty()
        top = 0.35
        target = key and find(self.pages[self.step_tab()], self.names(key))
        if target:
            x, y = target.winfo_rootx() - rx, target.winfo_rooty() - ry
            w, h = target.winfo_width(), target.winfo_height()
            for px, py, pw, ph in ((x - 5, y - 5, w + 10, 5), (x - 5, y + h, w + 10, 5),
                                   (x - 5, y, 5, h), (x + w, y, 5, h)):
                mark = tk.Frame(self.root, bg=RED)
                mark.place(x=px, y=py, width=pw, height=ph)
                self.marks.append(mark)
            below = y < self.root.winfo_height() / 2
            arrow = tk.Label(self.root, text="▲" if below else "▼", fg=RED, font=("TkDefaultFont", 32))
            arrow.place(x=x + w // 2, y=y + h + 6 if below else y - 6, anchor="n" if below else "s")
            self.marks.append(arrow)
            top = 0.6 if below else 0.1
        self.card.place(relx=0.5, rely=top, anchor="n")
        self.card.lift()

    def step_tab(self):
        return STEPS[min(self.step, len(STEPS) - 1)][0]
