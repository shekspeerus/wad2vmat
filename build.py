import os
import subprocess
import sys

try:
    import PyInstaller
except ImportError:
    print("PyInstaller required. Install: pip install pyinstaller")
    sys.exit(1)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
icon_ico = os.path.join(SCRIPT_DIR, "icon.ico")
if not os.path.exists(icon_ico):
    icon_ico = None
    print("Warning: icon.ico not found, exe will have no icon")

templates_dir = os.path.join(SCRIPT_DIR, "templates")
icon_arg = f"--icon={icon_ico}" if icon_ico else ""

launcher_data = [
    f"--add-data={os.path.join(templates_dir, 'default.vmat')};templates",
    f"--add-data={os.path.join(templates_dir, 'default_trans.vmat')};templates",
]
if icon_ico:
    launcher_data.append(f"--add-data={icon_ico};.")

launcher_hidden_imports = [
    "--hidden-import=launcher.flzTools",
    "--hidden-import=strings.launcher",
    "--hidden-import=strings.wad2vmat",
    "--hidden-import=strings.wad_seeker",
    "--hidden-import=shared.theme",
    "--hidden-import=shared.animation_config",
    "--hidden-import=tools.wad2vmat.wad2vmat",
    "--hidden-import=tools.wad_seeker.wad_seeker",
    "--hidden-import=PIL._tkinter_finder",
]

cmd_launcher = [
    sys.executable, "-m", "PyInstaller",
    "--onefile", "--windowed", "--name=flzTools",
    *launcher_data, *launcher_hidden_imports,
    os.path.join(SCRIPT_DIR, "launcher", "__main__.py"),
]
if icon_arg:
    cmd_launcher.insert(-1, icon_arg)

print("Building flzTools...")
subprocess.run(cmd_launcher, cwd=SCRIPT_DIR)

dist = os.path.join(SCRIPT_DIR, "dist")
if os.path.exists(os.path.join(dist, "flzTools.exe")):
    print(f"\nDone: dist\\flzTools.exe")
else:
    print("\nBuild failed.")
