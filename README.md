# wad2vmat

WAD3 texture pack (Half-Life, Counter-Strike 1.6, Counter-Strike: Condition Zero) to VMAT (Counter-Strike 2) materials converter for Source 2 (CS2).

Extracts textures from WAD3 files and generates `.vmat` materials with PNG textures, including optional transparency support.

## Features

- Extract textures from WAD3 files
- Generate VMAT materials `(csgo_environment.vfx)`
- Optional transparency: define colors to treat as transparent

## Requirements

- Python 3.8+
- [Pillow](https://pypi.org/project/Pillow/)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Run from source:

```bash
python wad2vmat.py
```

1. Select a WAD3 file
2. Choose output folder
3. (Optional) Add RGB colors for transparency
4. Click **Run**

Output structure:

```
output_folder/
├── materials/
│   └── texture_name.vmat
└── wad_textures/
    ├── texture_name.png
    └── texture_name_trans.png  (if transparency used)
```

## Building EXE (Windows)

```bash
pip install pyinstaller
python build.py
```

Executable will be in `dist/wad2vmat.exe`.

## Project Structure

```
wad2vmat/
├── wad2vmat.py      # Main app
├── build.py         # PyInstaller build script
├── theme.py         # GUI theme
├── strings.py       # UI strings
├── templates/       # VMAT templates
│   ├── default.vmat
│   └── default_trans.vmat
└── requirements.txt
```

## License

MIT
