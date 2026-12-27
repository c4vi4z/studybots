"""One updater for all bots, fed by the GitHub releases of the hub."""
import io, json, os, re, ssl, sys, urllib.request, webbrowser, zipfile
from tkinter import messagebox

VERSION = "1.0.1"
REPO = "c4vi4z/studybots"
HERE = os.path.dirname(os.path.abspath(__file__))


def number(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3])


def get(url):
    try:
        import certifi
        context = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        context = ssl.create_default_context()
    request = urllib.request.Request(url, headers={"User-Agent": "studybots"})
    with urllib.request.urlopen(request, context=context, timeout=15) as response:
        return response.read()


def check(lang):
    """lang: 0 = Dutch, 1 = English"""
    def say(nl, en):
        return (nl, en)[lang]

    try:
        release = json.loads(get(f"https://api.github.com/repos/{REPO}/releases/latest"))
        tag = release["tag_name"]
        if number(tag) <= number(VERSION):
            messagebox.showinfo("Update", say("Je hebt de nieuwste versie: ", "You have the latest version: ") + VERSION)
            return
        if not messagebox.askyesno("Update", say("Bijwerken naar ", "Update to ") + tag + "?"):
            return
        if getattr(sys, "frozen", False):  # EXE or DMG: download the new installer by hand
            webbrowser.open(release["html_url"])
            return
        if os.path.isdir(os.path.join(HERE, ".git")):
            messagebox.showinfo("Update", say("Dit is een git-map. Gebruik git pull.", "This is a git folder. Use git pull."))
            return
        url = next(a["browser_download_url"] for a in release["assets"] if a["name"] == "code.zip")
        with zipfile.ZipFile(io.BytesIO(get(url))) as archive:
            archive.extractall(HERE)
        messagebox.showinfo("Update", say("Klaar. Start de app opnieuw.", "Done. Restart the app."))
    except Exception as e:
        messagebox.showerror("Update", say("Bijwerken is mislukt: ", "Update failed: ") + str(e))
