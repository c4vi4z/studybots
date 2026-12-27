import ast, glob, os, platform, shutil, subprocess, sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))
NAME, system = "StudyBots", platform.system()
if system == "Linux":
    sys.exit("Linux: use install.sh")
subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade",
                       "pyinstaller", "pillow", "selenium", "wordfreq"])
from PIL import Image

img = Image.open("icon.png").convert("RGBA")
icon = "icon.ico" if system == "Windows" else "icon.icns"
img.resize((256, 256) if system == "Windows" else (1024, 1024)).save(icon)

args = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed",
        "--name", NAME, "--icon", icon, "--add-data", "icon.png" + os.pathsep + "."]
for folder in ("memory/src", "zeeguu/src", "fluentu/src", "kwt/src"):
    args += ["--add-data", folder + os.pathsep + folder]
if os.path.isdir("memory/src/lists"):
    args += ["--add-data", "memory/src/lists" + os.pathsep + "lists"]

# The bots are loaded as data, so PyInstaller needs to be told what they import.
mods = set()
for path in glob.glob("*/src/*.py"):
    with open(path, encoding="utf-8") as f:
        for n in ast.walk(ast.parse(f.read())):
            if isinstance(n, ast.Import):
                mods.update(a.name for a in n.names)
            elif isinstance(n, ast.ImportFrom) and n.module:
                mods.add(n.module)
for m in sorted(mods):
    if m.split(".")[0] in sys.stdlib_module_names:
        args += ["--hidden-import", m]
for pkg in ("selenium", "wordfreq", "certifi"):
    args += ["--collect-all", pkg]
subprocess.check_call(args + ["main.py"])

if system == "Windows":
    iscc = shutil.which("ISCC") or r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
    subprocess.check_call([iscc, "installer.iss"])
else:
    app = f"dist/{NAME}.app"
    subprocess.check_call(["codesign", "--force", "--deep", "--sign", "-", app])
    shutil.rmtree("stage", ignore_errors=True)
    shutil.copytree(app, f"stage/{NAME}.app", symlinks=True)
    os.symlink("/Applications", "stage/Applications")
    subprocess.check_call(["hdiutil", "create", "-volname", NAME, "-srcfolder", "stage",
                           "-ov", "-format", "UDZO", f"{NAME}-{platform.machine()}.dmg"])
