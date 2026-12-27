"""KWT: enrol for 3rd period on the days you pick, through the Zermelo API."""
import base64, datetime as dt, glob, json, os, plistlib, ssl, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request
import tkinter as tk
from tkinter import messagebox, ttk

PERIOD = 3
DAYS = ("Maandag", "Dinsdag", "Woensdag", "Donderdag", "Vrijdag")
CONFIG = os.path.join(os.path.expanduser("~"), ".studybots_zermelo.json")
updater = None


def request(school, path, token=None, data=None, method=None):
    try:
        import certifi
        context = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        context = ssl.create_default_context()
    headers = {}
    if token and method == "POST":  # enrolment links take the token in the address
        path += ("&" if "?" in path else "?") + "access_token=" + urllib.parse.quote(token)
    elif token:
        headers["Authorization"] = "Bearer " + token
    body = urllib.parse.urlencode(data).encode() if data else None
    req = urllib.request.Request(f"https://{school}.zportal.nl{path}", body, headers, method=method)
    try:
        with urllib.request.urlopen(req, context=context, timeout=15) as response:
            return json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf-8", "replace")
        try:
            info = json.loads(text)["response"]
            text = info.get("details") or info.get("message") or text
        except (ValueError, KeyError, AttributeError):
            pass
        raise RuntimeError(f"{e.code} {e.reason}: {str(text)[:200]}") from None


def label(a):
    return " ".join(", ".join(a.get(k) or []) for k in ("subjects", "teachers", "locations")).strip() or "KWT"


def third(ap):
    return str(PERIOD) in (str(ap.get("startTimeSlot")), str(ap.get("startTimeSlotName")))


def enrols(path):
    """True if this link enrols you. Zermelo hides the query in base64 after action=."""
    query = path.split("?", 1)[-1]
    if query.startswith("action="):
        raw = query[7:]
        query = base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)).decode("utf-8", "replace")
    q = urllib.parse.parse_qs(query)
    return "enroll" in q or "createAndEnroll" in q


def fixed(ap):
    """Decided by someone else (code 4009): nothing to choose."""
    actions = ap.get("actions") or []
    return bool(actions) and all(any(x.get("code") == 4009 for x in a.get("status") or []) for a in actions)


def day_options(appointments, allowed_only=True):
    """{weekday 0-4: {label: enrol path}} for allowed choices in the 3rd period."""
    days = {}
    for ap in appointments:
        if not third(ap) or not ap.get("start"):
            continue
        day = dt.datetime.fromtimestamp(ap["start"]).weekday()
        for action in ap.get("actions") or []:
            path = action.get("post") or ""
            if day < 5 and (action.get("allowed") or not allowed_only) and path and enrols(path):
                name = label(action.get("appointment") or {})
                options, i = days.setdefault(day, {}), 2
                key = name
                while key in options and options[key] != path:
                    key, i = f"{name} ({i})", i + 1
                options[key] = path
    return days


TASK = "studybots-kwt"
LOG = os.path.join(os.path.expanduser("~"), ".studybots_kwt_auto.log")


def identity(a):
    """Lesson and teacher; rooms may change from week to week."""
    return "|".join(",".join(sorted(a.get(k) or [])) for k in ("subjects", "teachers"))


def apply_favourites(appointments, favourites, post):
    """Enrol where a favourite is open and not already chosen. Returns what was done."""
    done = []
    for ap in appointments:
        if not third(ap) or not ap.get("start") or fixed(ap):
            continue
        day = dt.datetime.fromtimestamp(ap["start"]).weekday()
        want = favourites.get(str(day))
        if not want or identity(ap) == want["id"]:
            continue
        for action in ap.get("actions") or []:
            path = action.get("post")
            if action.get("allowed") and path and enrols(path) and identity(action.get("appointment") or {}) == want["id"]:
                post(path)
                done.append(f"{DAYS[day]} {dt.datetime.fromtimestamp(ap['start']):%d-%m}: {want['label']}")
                break
    return done


def auto():
    """One background check of this week and the next two."""
    def log(text):
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{dt.datetime.now():%d-%m %H:%M} {text}\n")

    try:
        with open(CONFIG, encoding="utf-8") as f:
            config = json.load(f)
        call = lambda path, method=None: request(config["school"], path, config["token"], method=method)
        me = call("/api/v3/users/~me?fields=code")["response"]["data"][0]["code"]
        for offset in range(3):
            year, week, _ = (dt.date.today() + dt.timedelta(weeks=offset)).isocalendar()
            query = urllib.parse.urlencode({"student": me, "week": f"{year}{week:02d}"})
            data = call("/api/v3/liveschedule?" + query)["response"]["data"]
            for line in apply_favourites(data[0]["appointments"] if data else [], config.get("favourites", {}),
                                         lambda path: enrol_path(config["school"], path)):
                log("ingeschreven " + line)
    except Exception as e:
        log(f"fout: {e}")
        if "Inloggen" in str(e):
            notify(str(e))


def schedule(on):
    """Add or remove the 5 minute background task."""
    if getattr(sys, "frozen", False):
        command = [sys.executable, "--kwt-auto"]
    else:
        exe = sys.executable.replace("python.exe", "pythonw.exe")
        command = [exe, os.path.abspath(__file__), "--auto"]
    if os.name == "nt":
        if on:
            subprocess.run(["schtasks", "/Create", "/F", "/SC", "MINUTE", "/MO", "5", "/TN", TASK,
                            "/TR", subprocess.list2cmdline(command)], check=True, capture_output=True)
        else:
            subprocess.run(["schtasks", "/Delete", "/F", "/TN", TASK], capture_output=True)
    elif sys.platform == "darwin":
        path = os.path.expanduser(f"~/Library/LaunchAgents/{TASK}.plist")
        subprocess.run(["launchctl", "unload", path], capture_output=True)
        if on:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                plistlib.dump({"Label": TASK, "ProgramArguments": command, "StartInterval": 300, "RunAtLoad": True}, f)
            subprocess.run(["launchctl", "load", path], check=True, capture_output=True)
        elif os.path.exists(path):
            os.remove(path)
    else:
        folder = os.path.expanduser("~/.config/systemd/user")
        timer = TASK + ".timer"
        if not on:
            subprocess.run(["systemctl", "--user", "disable", "--now", timer], capture_output=True)
            return
        os.makedirs(folder, exist_ok=True)
        quoted = " ".join(f'"{c}"' for c in command)
        with open(os.path.join(folder, TASK + ".service"), "w") as f:
            f.write(f"[Service]\nType=oneshot\nExecStart={quoted}\n")
        with open(os.path.join(folder, timer), "w") as f:
            f.write("[Timer]\nOnStartupSec=1min\nOnUnitActiveSec=5min\n[Install]\nWantedBy=timers.target\n")
        subprocess.run(["systemctl", "--user", "daemon-reload"], check=True)
        subprocess.run(["systemctl", "--user", "enable", "--now", timer], check=True, capture_output=True)


# Linked apps may read but not enrol, so enrolling uses the website session.
WEB_TOKEN = os.path.join(os.path.expanduser("~"), ".studybots_zermelo_web")
PROFILE = os.path.join(os.path.expanduser("~"), ".studybots_zermelo_chrome")


def token_from_log(entries, school):
    """The access token the website sends along with its own API calls."""
    host = f"https://{school}.zportal.nl/api/"
    for entry in reversed(entries):
        event = json.loads(entry["message"])["message"]
        sent = event.get("params", {}).get("request") or {}
        url = sent.get("url", "")
        if not url.startswith(host) or "/oauth" in url:
            continue
        token = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query).get("access_token")
        if token:
            return token[0]
        for key, value in sent.get("headers", {}).items():
            if key.lower() == "authorization" and value.startswith("Bearer "):
                return value[7:]


def web_login(school, visible):
    """Open the website, wait for a session and store its token."""
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    options = webdriver.ChromeOptions()
    options.add_argument("--user-data-dir=" + PROFILE)
    if not visible:
        options.add_argument("--headless=new")
    options.set_capability("goog:loggingPrefs", {"performance": "ALL"})
    # use the shared Chrome if it is there; otherwise Selenium finds one itself
    shared = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "studybots-browser")
    def find(pattern):
        hits = [h for h in glob.glob(os.path.join(shared, pattern), recursive=True) if os.path.isfile(h)]
        return hits[0] if hits else None
    chrome = find("chrome-*/chrome") or find("chrome-*/chrome.exe") or find("chrome-*/**/Google Chrome for Testing")
    driver_path = find("chromedriver-*/chromedriver") or find("chromedriver-*/chromedriver.exe")
    if chrome and driver_path:
        options.binary_location = chrome
    driver = webdriver.Chrome(options=options, service=Service(driver_path if chrome else None))
    try:
        driver.get(f"https://{school}.zportal.nl/")
        end = time.time() + (300 if visible else 30)
        entries = []
        while time.time() < end:
            entries += driver.get_log("performance")
            token = token_from_log(entries, school)
            if token:
                try:
                    request(school, "/api/v3/users/~me?fields=code", token)
                except Exception:
                    entries = []  # an old session: wait for a new one
                else:
                    with open(os.open(WEB_TOKEN, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
                        f.write(token)
                    return token
            time.sleep(1)
        raise RuntimeError("Sessie verlopen: klik op 'Inloggen voor inschrijven'")
    finally:
        driver.quit()


def enrol_path(school, path):
    """Enrol with the saved session; renew it headless if Zermelo rejects it."""
    try:
        with open(WEB_TOKEN) as f:
            token = f.read().strip()
    except OSError:
        raise RuntimeError("Klik eerst op 'Inloggen voor inschrijven'") from None
    try:
        return request(school, path, token, method="POST")
    except RuntimeError as e:
        if not str(e).startswith(("401", "403")):
            raise
    return request(school, path, web_login(school, visible=False), method="POST")


def notify(text):
    if os.name == "nt":
        command = ["msg", "*", text]
    elif sys.platform == "darwin":
        command = ["osascript", "-e", f'display notification {json.dumps(text)} with title "KWT"']
    else:
        command = ["notify-send", "KWT", text]
    try:
        subprocess.run(command, capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        pass


class App:
    def __init__(self, root):
        self.root, self.options = root, {}
        self.dark = tk.BooleanVar()
        try:
            with open(CONFIG, encoding="utf-8") as f:
                self.config = json.load(f)
        except (OSError, ValueError):
            self.config = {}
        self.school = tk.StringVar(value=self.config.get("school", ""))
        self.code = tk.StringVar()
        self.ahead = tk.StringVar(value="1")
        self.status = tk.StringVar()

        link = ttk.LabelFrame(root, text="1. Koppel Zermelo")
        link.pack(fill="x", padx=12, pady=8)
        for row, (text, var) in enumerate((("School (de naam vóór .zportal.nl)", self.school), ("Koppelcode", self.code))):
            ttk.Label(link, text=text).grid(row=row, column=0, sticky="w", padx=6, pady=4)
            ttk.Entry(link, textvariable=var, width=24).grid(row=row, column=1, padx=6, pady=4)
        ttk.Button(link, text="Koppelen", command=lambda: self.safe(self.link)).grid(row=2, column=1, sticky="e", padx=6, pady=4)

        week = ttk.LabelFrame(root, text="2. Kies je dagen (3e uur)")
        week.pack(fill="x", padx=12, pady=8)
        ahead = ttk.Frame(week)
        ahead.grid(row=0, column=0, sticky="w", padx=6)
        ttk.Label(ahead, text="Weken vooruit").pack(side="left")
        ttk.Spinbox(ahead, from_=0, to=8, width=3, textvariable=self.ahead, command=self.clear).pack(side="left", padx=4)
        ttk.Button(week, text="Opties ophalen", command=lambda: self.safe(self.load)).grid(row=0, column=1, sticky="e", padx=6, pady=4)
        self.boxes = []
        for i, day in enumerate(DAYS):
            ttk.Label(week, text=day).grid(row=i + 1, column=0, sticky="w", padx=6, pady=3)
            box = ttk.Combobox(week, state="readonly", width=34, values=["—"])
            box.set("—")
            box.grid(row=i + 1, column=1, padx=6, pady=3)
            self.boxes.append(box)
        ttk.Button(root, text="Inloggen voor inschrijven", command=lambda: self.safe(self.login)).pack(pady=4)
        auto_box = ttk.LabelFrame(root, text="Automatisch")
        auto_box.pack(fill="x", padx=12, pady=8)
        ttk.Button(auto_box, text="Bewaar als favorieten", command=lambda: self.safe(self.favourite)).pack(anchor="w", padx=6, pady=4)
        self.auto_on = tk.BooleanVar(value=self.config.get("auto", False))
        ttk.Checkbutton(auto_box, text="Automatisch inschrijven (op de achtergrond)", variable=self.auto_on,
                        command=lambda: self.safe(self.toggle)).pack(anchor="w", padx=6, pady=4)
        self.favourite_text = tk.StringVar()
        ttk.Label(auto_box, textvariable=self.favourite_text, wraplength=520).pack(anchor="w", padx=6, pady=4)
        self.show_favourites()
        ttk.Label(root, textvariable=self.status, wraplength=520).pack(padx=12)
        ttk.Button(root, text="3. Inschrijven", command=lambda: self.safe(self.enrol)).pack(pady=8)

    def safe(self, work):
        try:
            work()
        except Exception as e:
            messagebox.showerror("KWT", str(e))

    def link(self):
        school = self.school.get().strip().lower().replace("https://", "").split(".")[0]
        code = "".join(self.code.get().split())
        if not school.replace("-", "").isalnum() or not code:
            raise ValueError("School + koppelcode?")
        token = request(school, "/api/v3/oauth/token",
                        data={"grant_type": "authorization_code", "code": code})["access_token"]
        self.config.update(school=school, token=token)
        self.save()
        self.code.set("")
        messagebox.showinfo("KWT", "Gekoppeld")

    def api(self, path, method=None):
        if "token" not in self.config:
            raise ValueError("1. Koppel Zermelo")
        return request(self.config["school"], path, self.config["token"], method=method)

    def clear(self):
        self.options = {}
        self.status.set("")
        for box in self.boxes:
            box.configure(values=["—"])
            box.set("—")

    def show_favourites(self):
        favourites = self.config.get("favourites", {})
        self.favourite_text.set("\n".join(f"{DAYS[int(d)]}: {v['label']}" for d, v in sorted(favourites.items())))

    def favourite(self):
        chosen = {str(i): box.get() for i, box in enumerate(self.boxes) if box.get() != "—"}
        known = self.config.get("ids", {})
        favourites = self.config.setdefault("favourites", {})
        for i, box in enumerate(self.boxes):
            name = chosen.get(str(i))
            if name and name in known:
                favourites[str(i)] = {"label": name, "id": known[name]}
            elif not name and self.options:
                favourites.pop(str(i), None)
        self.save()
        self.show_favourites()

    def toggle(self):
        on = self.auto_on.get()
        try:
            if on and not self.config.get("favourites"):
                raise ValueError("Bewaar eerst je favorieten")
            schedule(on)
        except Exception:
            self.auto_on.set(not on)
            raise
        self.config["auto"] = on
        self.save()

    def login(self):
        school = self.config.get("school")
        if not school:
            raise ValueError("1. Koppel Zermelo")
        result = []

        def job():
            try:
                web_login(school, visible=True)
                result.append(None)
            except Exception as e:
                result.append(str(e))

        def wait():
            if not result:
                self.root.after(500, wait)
            elif result[0]:
                messagebox.showerror("KWT", result[0])
            else:
                messagebox.showinfo("KWT", "Ingelogd")

        threading.Thread(target=job, daemon=True).start()
        wait()

    def save(self):
        with open(os.open(CONFIG, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
            json.dump(self.config, f)

    def week(self, me, offset):
        date = dt.date.today() + dt.timedelta(weeks=offset)
        year, week, weekday = date.isocalendar()
        query = urllib.parse.urlencode({"student": me, "week": f"{year}{week:02d}"})
        data = self.api("/api/v3/liveschedule?" + query)["response"]["data"]
        return f"{year}-{week:02d}", date - dt.timedelta(days=weekday - 1), data[0]["appointments"] if data else []

    def load(self):
        self.clear()
        me = self.api("/api/v3/users/~me?fields=code")["response"]["data"][0]["code"]
        cache = self.config.setdefault("cache", {})
        # remember what is offered per weekday: this week, or the latest week that had KWT
        for offset in (0, -1, -2, -3):
            found = day_options(self.week(me, offset)[2], allowed_only=False)
            if found:
                cache.update({str(day): sorted(options) for day, options in found.items()})
                break
        # skip holiday weeks: take the first week from the chosen one that has a 3rd period
        start = int(self.ahead.get())
        for offset in range(start, start + 5):
            self.key, monday, appointments = self.week(me, offset)
            if any(third(a) for a in appointments):
                self.ahead.set(str(offset))
                break
        with open(os.path.join(os.path.expanduser("~"), ".studybots_kwt_debug.json"), "w", encoding="utf-8") as f:
            json.dump([a for a in appointments if third(a)], f, indent=1)
        self.options = day_options(appointments)
        everything = day_options(appointments, allowed_only=False)
        decided = {dt.datetime.fromtimestamp(a["start"]).weekday() for a in appointments if third(a) and fixed(a)}
        ids = self.config.setdefault("ids", {})
        for ap in appointments:
            for action in ap.get("actions") or []:
                lesson = action.get("appointment") or {}
                if third(ap) and lesson:
                    ids[label(lesson)] = identity(lesson)
        picks = self.config.get("picks", {}).get(self.key, {})
        locked = 0
        for day, box in enumerate(self.boxes):
            names = [] if day in decided else list(everything.get(day, {})) or cache.get(str(day), [])
            locked += bool(names) and day not in self.options
            box.configure(values=["—", *names])
            if picks.get(str(day)) in names:
                box.set(picks[str(day)])
        self.save()
        self.status.set(f"Week {self.key[-2:]} ({monday:%d-%m}): {len(self.options)} dagen open, "
                        f"{locked} op slot, {sum(third(a) for a in appointments)} lessen in het 3e uur")
        if not everything and not locked:
            messagebox.showinfo("KWT", "Geen keuzes gevonden")

    def enrol(self):
        chosen = [(i, box.get()) for i, box in enumerate(self.boxes) if box.get() != "—"]
        if not chosen:
            return
        summary = "\n".join(f"{DAYS[i]}: {name}" for i, name in chosen)
        if not messagebox.askyesno("KWT", summary):
            return
        results, picks = [], self.config.setdefault("picks", {}).setdefault(self.key, {})
        for i, name in chosen:
            path = self.options.get(i, {}).get(name)
            if not path:
                picks[str(i)] = name
                results.append(f"{DAYS[i]}: bewaard, niet open, NIET ingeschreven")
                continue
            try:
                enrol_path(self.config["school"], path)
                picks.pop(str(i), None)
                results.append(f"{DAYS[i]}: OK")
            except Exception as e:
                results.append(f"{DAYS[i]}: {e}")
        self.save()
        self.load()
        messagebox.showinfo("KWT", "\n".join(results))

    def apply_theme(self):
        self.root.configure(bg=ttk.Style().lookup(".", "background"))

    def on_close(self):
        pass


if __name__ == "__main__" and "--auto" in sys.argv:
    auto()
