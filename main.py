"""Study bots: three apps in one window, Dutch or English. Run: python main.py"""
import importlib, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VENV = os.path.join(HERE, ".venv")
PY = os.path.join(VENV, "Scripts" if os.name == "nt" else "bin", "python.exe" if os.name == "nt" else "python")

try:
    import selenium, wordfreq  # noqa: F401
except ImportError:
    if os.path.abspath(sys.prefix) == VENV:
        raise
    import venv
    if not os.path.exists(PY):
        venv.create(VENV, with_pip=True)
    subprocess.check_call([PY, "-m", "pip", "install", "--quiet", "selenium", "wordfreq"])
    sys.exit(subprocess.call([PY, os.path.abspath(__file__)] + sys.argv[1:]))

import tkinter as tk
from tkinter import messagebox, ttk

import hubupdate
import tutorial

# original text: (correct Dutch, English)
T = {}
for line in """\
1. Open Chrome|1. Chrome openen|1. Open Chrome
2. Hoe lezen|2. Leesinstellingen|2. Reading settings
2. Kies lijsten. volgorde = kaarten van boven naar beneden|2. Kies lijsten. Volgorde = kaarten van boven naar beneden|2. Choose lists. Order = cards from top to bottom
3. Start|3. Starten|3. Start
Aantal moeilijke woorden per 100 woorden (0 = uit)|Aantal moeilijke woorden per 100 woorden (0 = uit)|Difficult words per 100 words (0 = off)
Alles >>|Alles >>|All >>
Begin bij kaart nr (1 = bovenste):|Begin bij kaartnummer (1 = bovenste):|Start at card number (1 = top):
Beschikbaar|Beschikbaar|Available
Bewust fout per kaart (willekeurig aantal, 0 = uit)|Bewuste fouten per kaart (willekeurig aantal, 0 = uit)|Deliberate mistakes per card (random, 0 = off)
Donkere modus|Donkere modus|Dark mode
Instellingen|Instellingen|Settings
Kaart overslaan|Kaart overslaan|Skip card
Korte woorden negeren: minimaal zoveel letters|Korte woorden negeren: minimaal aantal letters|Ignore short words: minimum letters
Leessnelheid (woorden per minuut):|Leessnelheid (woorden per minuut):|Reading speed (words per minute):
Lijstenmap openen|Lijstenmap openen|Open lists folder
Logmap openen|Logmap openen|Open log folder
Moeilijke woorden vanaf niveau:|Moeilijke woorden vanaf niveau:|Difficult words from level:
Nu updaten|Nu bijwerken|Update now
Omhoog|Omhoog|Up
Omlaag|Omlaag|Down
Pauze aan het einde van een artikel|Pauze aan het einde van een artikel|Pause at the end of an article
Site:|Website:|Website:
Sluiten|Sluiten|Close
Stop bot|Bot stoppen|Stop bot
Stop na (minuten, 0 = alle artikelen 1x):|Stoppen na (minuten, 0 = alle artikelen één keer):|Stop after (minutes, 0 = every article once):
Stop|Stoppen|Stop
Taal:|Taal:|Language:
Vernieuw|Vernieuwen|Refresh
Voeg toe >>|Toevoegen >>|Add >>
Volgorde (bovenste = eerste kaart)|Volgorde (bovenste = eerste kaart)|Order (top = first card)
Wachttijd bij 'ik ken het' kaarten|Wachttijd bij ‘ik ken het’-kaarten|Delay on ‘I know it’ cards
Wachttijd per antwoord (willekeurig tussen min en max)|Wachttijd per antwoord (willekeurig tussen min. en max.)|Delay per answer (random between min and max)
Weg|Verwijderen|Remove
Willekeurige volgorde|Willekeurige volgorde|Random order
Zelf doen|Zelf doen|Do it myself
alles klaar|Alles is klaar|All done
bezig...|Bezig…|Working…
chrome openen...|Chrome wordt geopend…|Opening Chrome…
chrome starten mislukt|Chrome starten is mislukt|Could not start Chrome
fout, zie log|Fout, zie het logboek|Error, see the log
gestopt|Gestopt|Stopped
klaar|Klaar|Ready
klaar voor gebruik|Klaar voor gebruik|Ready to use
stoppen...|Bezig met stoppen…|Stopping…
wacht op jou: log in en kies lijsten|Wacht op jou: log in en kies lijsten|Waiting for you: log in and choose lists
wacht op jou: log in|Wacht op jou: log in|Waiting for you: log in
kies eerst lijsten (dubbelklik links om toe te voegen).|Kies eerst lijsten (dubbelklik links om ze toe te voegen).|Choose lists first (double-click on the left to add).
klik eerst 'Open Chrome' en log in.|Klik eerst op ‘Chrome openen’ en log in.|Click ‘Open Chrome’ first and log in.
klik eerst 'Open Chrome', log in en ga naar de lessen.|Klik eerst op ‘Chrome openen’, log in en ga naar de lessen.|Click ‘Open Chrome’ first, log in and go to the lessons.
er staan alleen overgeslagen kaarten in de volgorde.|Er staan alleen overgeslagen kaarten in de volgorde.|The order only contains skipped cards.
geen lijsten: zet .txt bestanden in de lijstenmap|Geen lijsten: zet .txt-bestanden in de lijstenmap|No lists: put .txt files in the lists folder
Opties|Opties|Options
Rondes (0 = blijven herhalen):|Rondes (0 = blijven herhalen):|Rounds (0 = keep repeating):
Onbekende vraag: vraag mij (anders klikt de bot 'Don't know' en leert het antwoord)|Onbekende vraag: vraag het mij (anders klikt de bot op ‘Don’t know’ en leert het antwoord)|Unknown question: ask me (otherwise the bot clicks ‘Don’t know’ and learns the answer)
Activiteit simuleren (muis/toets), tegen 'inactief' gedrag van de site|Activiteit simuleren (muis/toetsenbord), zodat de site je niet als inactief ziet|Simulate activity (mouse/keyboard) so the site does not mark you inactive
Kennisbank wissen|Kennisbank wissen|Clear knowledge base
Logmap|Logmap openen|Open log folder
Debugmap|Debugmap openen|Open debug folder
Wachttijd op leerschermen (nieuwe woorden)|Wachttijd op leerschermen (nieuwe woorden)|Delay on learning screens (new words)
Zoek updates|Zoeken naar updates|Check for updates
2. Start|2. Starten|2. Start
log in bij fluentu en open een video (of de quiz zelf). klik daarna Start: de bot klikt zelf op Quiz en doet de rest.|Log in bij FluentU en open een video (of de quiz zelf). Klik daarna op Starten: de bot klikt zelf op Quiz en doet de rest.|Log in to FluentU and open a video (or the quiz itself). Then click Start: the bot clicks Quiz and does the rest.
wacht op jou: log in en open een video|Wacht op jou: log in en open een video|Waiting for you: log in and open a video
klik eerst 'Open Chrome', log in en open een video.|Klik eerst op ‘Chrome openen’, log in en open een video.|Click ‘Open Chrome’ first, log in and open a video.
stop eerst de bot.|Stop eerst de bot.|Stop the bot first.
Alle geleerde woorden en antwoorden wissen?|Alle geleerde woorden en antwoorden wissen?|Erase all learned words and answers?
Lijst maken van pagina|Lijst maken van pagina|Make list from page
1. Koppel Zermelo|1. Koppel Zermelo|1. Link Zermelo
School (de naam vóór .zportal.nl)|School (de naam vóór .zportal.nl)|School (the name before .zportal.nl)
Koppelcode|Koppelcode|Link code
Koppelen|Koppelen|Link
2. Kies je dagen (3e uur)|2. Kies je dagen (3e uur)|2. Pick your days (3rd period)
Weken vooruit|Weken vooruit|Weeks ahead
Opties ophalen|Opties ophalen|Get options
3. Inschrijven|3. Inschrijven|3. Enrol
Maandag|Maandag|Monday
Dinsdag|Dinsdag|Tuesday
Woensdag|Woensdag|Wednesday
Donderdag|Donderdag|Thursday
Vrijdag|Vrijdag|Friday
Gekoppeld|Gekoppeld|Linked
Geen keuzes gevonden|Geen keuzes gevonden|No choices found
Automatisch|Automatisch|Automatic
Bewaar als favorieten|Bewaar als favorieten|Save as favourites
Automatisch inschrijven (op de achtergrond)|Automatisch inschrijven (op de achtergrond)|Enrol automatically (in the background)
Inloggen voor inschrijven|Inloggen voor inschrijven|Log in to enrol
Ingelogd|Ingelogd|Logged in
met liefde gemaakt door cava|met liefde gemaakt door cava|made with love by cava
Alles van pagina ophalen|Alles van pagina ophalen|Fetch everything on page
Ophalen|Ophalen|Fetch""".splitlines():
    old, nl, en = line.split("|")
    T[old] = T[nl] = T[en] = (nl, en)

lang = 0  # 0 = Dutch, 1 = English


def tr(s):
    return T[s][lang] if s in T else s


def walk(w):
    """Translate every widget and status line under w."""
    for c in w.winfo_children():
        try:
            var = str(c.cget("textvariable"))
            if var and c.winfo_class() == "TLabel":
                value = c.getvar(var)
                if tr(value) != value:
                    c.setvar(var, tr(value))
            else:
                text = str(c.cget("text"))
                if tr(text) != text:
                    c.configure(text=tr(text))
        except tk.TclError:
            pass
        walk(c)


def translated(show):
    return lambda title, message, **kw: show(title, tr(message), **kw)


for _name in ("showinfo", "showerror", "askyesno"):
    setattr(messagebox, _name, translated(getattr(messagebox, _name)))


class Page(tk.Frame):
    """Stands in for the root window each app expects."""
    def title(self, *a): pass
    def geometry(self, *a): pass
    def minsize(self, *a): pass
    def protocol(self, *a): pass
    def iconphoto(self, *a): pass


def load(folder):
    for name in ("app", "bot", "updater"):
        sys.modules.pop(name, None)
    sys.path.insert(0, os.path.join(HERE, folder, "src"))
    try:
        mod = importlib.import_module("app")
    finally:
        sys.path.pop(0)
    mod.updater = None  # the hub has its own updater
    return mod


def main():
    global lang
    if "--kwt-auto" in sys.argv:
        load("kwt").auto()
        return
    if "--setup" in sys.argv:  # download Chrome for all bots
        for folder in ("memory", "zeeguu", "fluentu"):
            load(folder)
            sys.modules["bot"].ensure_browser()
        return
    root = tk.Tk()
    root.title("Study Bots " + hubupdate.VERSION)
    root.geometry("700x860")
    icon = os.path.join(HERE, "icon.png")
    if os.path.exists(icon):
        root.iconphoto(True, tk.PhotoImage(file=icon))
    bar = ttk.Frame(root)
    bar.pack(fill="x")
    book = ttk.Notebook(root)
    footer = ttk.Frame(root)
    footer.pack(side="bottom", fill="x")
    ttk.Label(footer, text="met liefde gemaakt door cava").pack(side="right", padx=8, pady=2)
    apps, pages = [], []

    def switch():
        global lang
        lang = 1 - lang
        walk(root)

    ttk.Button(bar, text="NL / EN", command=switch).pack(side="right", padx=8, pady=6)
    current = [None]

    def start_tutorial():
        if current[0] is None or not current[0].card.winfo_exists():
            current[0] = tutorial.Tutorial(
                root, book, pages, lambda key: (key, *T.get(key, ())), set_language)

    ttk.Button(bar, text="Update", command=lambda: hubupdate.check(lang)).pack(side="right", padx=8, pady=6)
    ttk.Button(bar, text="Tutorial", command=start_tutorial).pack(side="right", pady=6)
    book.pack(fill="both", expand=True)
    for folder, label in (("memory", "MemoryLab"), ("zeeguu", "Zeeguu"), ("fluentu", "FluentU"), ("kwt", "KWT")):
        page = Page(book)
        book.add(page, text=label)
        pages.append(page)
        apps.append(load(folder).App(page))

    def sync_dark(source):
        dark = bool(source.dark.get())
        for app in apps:
            if bool(app.dark.get()) != dark:
                app.dark.set(dark)
        for app in apps:
            app.apply_theme()
        style_tabs(dark)

    def style_tabs(dark):
        bg, tab, active, fg = (("#1e1e1e", "#2d2d2d", "#454545", "#f0f0f0") if dark
                               else ("#dcdad5", "#bab5ab", "#eeebe7", "#000000"))
        style = ttk.Style()
        style.configure("TNotebook", background=bg, bordercolor=active)
        style.configure("TNotebook.Tab", background=tab, foreground=fg,
                        bordercolor=active, lightcolor=tab, darkcolor=tab)
        style.map("TNotebook.Tab", background=[("selected", active), ("active", active)],
                  foreground=[("selected", fg)], lightcolor=[("selected", active)])

    for app in apps:
        app.dark.trace_add("write", lambda *_, a=app: root.after_idle(sync_dark, a))
    sync_dark(apps[0])

    def tick():
        walk(root)
        root.after(300, tick)

    def close():
        for app in apps:
            app.on_close()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", close)
    tick()

    def set_language(choice):
        global lang
        lang = choice
        walk(root)

    if not os.path.exists(tutorial.DONE):
        root.after(600, start_tutorial)
    root.mainloop()


if __name__ == "__main__":
    main()
