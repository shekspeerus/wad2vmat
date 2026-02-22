# flzTools

A set of tools, vibe-coded by a dude nicknamed flufz. They are primarily designed for porting/converting GoldSrc game content to Source 2 format (currently only for CS2)."

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)

## Tools

### wad2vmat

Mass converter for WAD3 textures to Source 2 materials. Extracts textures from WAD files and generates `.vmat` material files using the `csgo_environment.vfx` shader.

**Features:**
- Extracts all textures from WAD3 files to PNG format
- Generates corresponding `.vmat` material files for Source 2
- Transparency support with customizable transparent colors
- Generates separate translucency masks for transparent textures

### wad_seeker

Utility for searching and cataloging WAD textures across directories.

**Features:**
- Recursively searches directories for WAD files
- Lists all texture names with their source WAD paths
- Sortable results table
- Export-friendly format

## Installation

### Requirements

- Python 3.8+
- Pillow (PIL)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/shekspeerus/flzTools.git
cd flzTools
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running from Source

**Launcher (recommended):**
```bash
python run_launcher.py
```

**Individual tools:**
```bash
python run_wad2vmat.py
python run_wad_seeker.py
```

### Building Standalone Executable

Build a single `.exe` file using PyInstaller:

```bash
python build.py
```

The executable will be created at `dist/flzTools.exe`.

## wad2vmat Usage

1. Select a WAD file (`.wad`)
2. Choose an output directory
3. (Optional) Configure transparency:
   - Enable "Use Transparency"
   - Add colors to treat as transparent using the color picker
4. Click "Run"

**Output structure:**
```
output_dir/
├── materials/
│   ├── texture1.vmat
│   ├── texture2.vmat
│   └── ...
└── wad_textures/
    ├── texture1.png
    ├── texture2.png
    ├── texture2_trans.png  (transparency mask)
    └── ...
```

## wad_seeker Usage

1. Select a directory to search
2. Click "Run"
3. View results in the table (texture name → WAD file path)
4. Use "Clear" to reset results

## Project Structure

```
wad2vmat/
├── launcher/           # Main launcher application
├── tools/
│   ├── wad2vmat/       # WAD to VMAT converter
│   └── wad_seeker/     # WAD texture search tool
├── shared/             # Shared UI theme and animations
├── strings/            # Localization strings
├── templates/          # VMAT template files
├── build.py            # PyInstaller build script
└── requirements.txt
```