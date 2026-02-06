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
main_script = os.path.join(SCRIPT_DIR, "wad2vmat.py")

add_data_args = [
    f"--add-data={os.path.join(templates_dir, 'default.vmat')};templates",
    f"--add-data={os.path.join(templates_dir, 'default_trans.vmat')};templates",
]
if icon_ico:
    add_data_args.append(f"--add-data={icon_ico};.")
icon_arg = f"--icon={icon_ico}" if icon_ico else ""

cmd = [
    sys.executable, "-m", "PyInstaller",
    "--onefile",
    "--windowed",
    "--name=wad2vmat",
    *add_data_args,
    "--hidden-import=PIL._tkinter_finder",
    main_script
]
if icon_arg:
    cmd.insert(-1, icon_arg)

print("Running PyInstaller...")
subprocess.run(cmd, cwd=SCRIPT_DIR)

if os.path.exists(os.path.join(SCRIPT_DIR, "dist", "wad2vmat.exe")):
    print("\nDone: dist\\wad2vmat.exe")
else:
    print("\nBuild failed.")
