# -*- coding: utf-8 -*-
import struct
import os
import re
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser, ttk
from PIL import Image
import strings
import theme

# Windows dark title bar
if sys.platform == 'win32':
    try:
        import ctypes
        from ctypes import wintypes
        
        DWMWA_USE_IMMERSIVE_DARK_MODE = 20
        DWMWA_USE_IMMERSIVE_DARK_MODE_OLD = 19
        
        def set_dark_title_bar(window):
            try:
                hwnd = window.winfo_id()
                user32 = ctypes.windll.user32
                dwmapi = ctypes.windll.dwmapi
                
                root_hwnd = user32.GetParent(hwnd)
                target_hwnd = root_hwnd if root_hwnd != 0 else hwnd
                
                value = ctypes.c_int(1)
                for h in [target_hwnd, hwnd]:
                    for attr in [DWMWA_USE_IMMERSIVE_DARK_MODE, DWMWA_USE_IMMERSIVE_DARK_MODE_OLD]:
                        dwmapi.DwmSetWindowAttribute(
                            wintypes.HWND(h), attr, ctypes.byref(value), ctypes.sizeof(value)
                        )
            except Exception:
                pass
    except ImportError:
        def set_dark_title_bar(window):
            pass
else:
    def set_dark_title_bar(window):
        pass

# Constants
WAD_MAGIC = b"WAD3"
SCRIPT_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
TEMPLATES_DIR = os.path.join(SCRIPT_DIR, "templates")
ICON_PATH = os.path.join(SCRIPT_DIR, "icon.ico")
DEFAULT_VMAT = os.path.join(TEMPLATES_DIR, "default.vmat")
DEFAULT_TRANS_VMAT = os.path.join(TEMPLATES_DIR, "default_trans.vmat")

# Utils
def read_cstring(data):
    return data.split(b'\x00', 1)[0].decode('latin-1', errors='ignore')

def normalize_name(name):
    name = re.sub(r'[^0-9a-zA-Z_]', '_', name)
    return name or strings.DEFAULT_TEXTURE_NAME

# Material creation
def create_material(texture_name, out_dir, has_transparency):
    materials_dir = os.path.join(out_dir, "materials")
    os.makedirs(materials_dir, exist_ok=True)
    
    template_path = DEFAULT_TRANS_VMAT if has_transparency else DEFAULT_VMAT
    with open(template_path, "r") as f:
        lines = f.readlines()
    
    if has_transparency:
        lines[30] = f'    TextureColor1 "wad_textures/{texture_name}.png"\n'
        lines[36] = f'    TextureTranslucency1 "wad_textures/{texture_name}_trans.png"\n'
    else:
        lines[25] = f'    TextureColor1 "wad_textures/{texture_name}.png"\n'
    
    with open(os.path.join(materials_dir, f"{texture_name}.vmat"), "w") as f:
        f.writelines(lines)

# WAD extraction
def extract_wad(wad_path, out_dir, status_cb, transparent_colors, use_transparency):
    textures_dir = os.path.join(out_dir, "wad_textures")
    os.makedirs(textures_dir, exist_ok=True)
    
    with open(wad_path, "rb") as f:
        if f.read(4) != WAD_MAGIC:
            raise ValueError(strings.ERROR_NOT_WAD3)
        
        num_lumps, dir_offset = struct.unpack("<ii", f.read(8))
        f.seek(dir_offset)
        lumps = [struct.unpack("<iiiBBH16s", f.read(32)) for _ in range(num_lumps)]
        
        count = 0
        for offset, _, _, ltype, _, _, _ in lumps:
            if ltype != 67:  # texture
                continue
            
            f.seek(offset)
            raw_name = read_cstring(f.read(16))
            tex_name = normalize_name(raw_name)
            
            width, height = struct.unpack("<ii", f.read(8))
            mip_offsets = struct.unpack("<4i", f.read(16))
            
            f.seek(offset + mip_offsets[0])
            pixels = f.read(width * height)
            
            sizes = [width * height, (width // 2) * (height // 2),
                    (width // 4) * (height // 4), (width // 8) * (height // 8)]
            
            f.seek(offset + mip_offsets[0] + sum(sizes) + 2)
            palette = f.read(256 * 3)
            
            # Create base texture
            img = Image.frombytes("P", (width, height), pixels)
            img.putpalette(palette)
            img = img.convert("RGB")
            
            # Create transparency mask
            has_trans = False
            if use_transparency and transparent_colors:
                mask_data = [0 if (r, g, b) in transparent_colors else 255
                           for r, g, b in img.getdata()]
                trans_mask = Image.new("L", (width, height), 255)
                trans_mask.putdata(mask_data)
                has_trans = any(m == 0 for m in mask_data)
            
            # Save files
            img.save(os.path.join(textures_dir, f"{tex_name}.png"))
            if has_trans:
                trans_mask.save(os.path.join(textures_dir, f"{tex_name}_trans.png"))
            
            create_material(tex_name, out_dir, has_trans)
            count += 1
            status_cb(strings.STATUS_PROCESSED % tex_name)
    
    return count

# GUI
class WadGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(strings.WINDOW_TITLE)
        self.resizable(False, False)
        
        # Theme setup
        self.colors = theme.COLORS
        self.configure(bg=self.colors['bg_color'])
        self.style = ttk.Style()
        theme.configure_theme(self.style, self.colors)
        
        # Variables
        self.wad_path = tk.StringVar()
        self.out_path = tk.StringVar()
        self.transparent_colors = set()
        self.use_transparency = tk.BooleanVar(value=True)
        
        # Window icon (title bar + taskbar)
        if os.path.exists(ICON_PATH):
            try:
                self.iconbitmap(ICON_PATH)
            except Exception:
                pass
        
        # Build UI
        self._build_ui()
        
        # Apply dark title bar
        if sys.platform == 'win32':
            self.after(10, lambda: set_dark_title_bar(self))
    
    def _build_ui(self):
        main_frame = tk.Frame(self, bg=self.colors['bg_color'], padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        self._create_section(main_frame, strings.LABEL_WAD_FILE, self.wad_path, self.browse_wad)
        self._create_section(main_frame, strings.LABEL_OUTPUT_FOLDER, self.out_path, self.browse_out)
        self._create_transparency_section(main_frame)
        self._create_action_buttons(main_frame)
        self._create_status_bar(main_frame)
    
    def _create_section(self, parent, label_text, var, browse_cmd):
        frame = self._create_card(parent)
        inner = tk.Frame(frame, bg=self.colors['frame_bg'], padx=15, pady=15)
        inner.pack(fill='x')
        
        ttk.Label(inner, text=label_text, style='Header.TLabel').pack(anchor='w', pady=(0, 8))
        
        input_frame = tk.Frame(inner, bg=self.colors['frame_bg'])
        input_frame.pack(fill='x')
        
        ttk.Entry(input_frame, textvariable=var, width=50, style='Modern.TEntry').pack(
            side='left', fill='x', expand=True, padx=(0, 8)
        )
        ttk.Button(input_frame, text=strings.BUTTON_BROWSE, command=browse_cmd, width=12).pack(side='left')
    
    def _create_transparency_section(self, parent):
        frame = self._create_card(parent)
        inner = tk.Frame(frame, bg=self.colors['frame_bg'], padx=15, pady=15)
        inner.pack(fill='both', expand=True)
        
        ttk.Label(inner, text="Transparency Settings", style='Header.TLabel').pack(anchor='w', pady=(0, 10))
        ttk.Checkbutton(inner, text=strings.LABEL_USE_TRANSPARENCY,
                       variable=self.use_transparency, style='Body.TCheckbutton').pack(anchor='w', pady=(0, 10))
        
        list_frame = tk.Frame(inner, bg=self.colors['frame_bg'])
        list_frame.pack(fill='both', expand=True)
        
        listbox_frame = tk.Frame(list_frame, bg=self.colors['frame_bg'])
        listbox_frame.pack(side='left', fill='both', expand=True, padx=(0, 8))
        
        scrollbar = ttk.Scrollbar(listbox_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.color_list = tk.Listbox(listbox_frame, height=5, width=35,
                                    bg=self.colors['entry_bg'], fg=self.colors['text_color_dark'],
                                    selectbackground=self.colors['accent_color'],
                                    selectforeground='black',
                                    borderwidth=1, relief='solid',
                                    highlightbackground=self.colors['border_color'],
                                    highlightcolor=self.colors['accent_color'],
                                    font=theme.FONTS['monospace'])
        self.color_list.pack(side='left', fill='both', expand=True)
        self.color_list.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.color_list.yview)
        
        btn_frame = tk.Frame(list_frame, bg=self.colors['frame_bg'])
        btn_frame.pack(side='left')
        ttk.Button(btn_frame, text=strings.BUTTON_ADD_COLOR, command=self.add_color, width=15).pack(pady=(0, 8))
        ttk.Button(btn_frame, text=strings.BUTTON_REMOVE, command=self.remove_color, width=15).pack()
    
    def _create_action_buttons(self, parent):
        frame = tk.Frame(parent, bg=self.colors['bg_color'])
        frame.pack(fill='x', pady=(5, 0))
        ttk.Button(frame, text=strings.BUTTON_RUN, command=self.run,
                  style='Accent.TButton', width=20).pack(side='left', padx=(0, 10))
        ttk.Button(frame, text=strings.BUTTON_ABOUT, command=self.show_credits, width=20).pack(side='left')
    
    def _create_status_bar(self, parent):
        frame = tk.Frame(parent, bg=self.colors['bg_color'], height=30)
        frame.pack(fill='x', pady=(15, 0))
        self.status = ttk.Label(frame, text="", style='Body.TLabel', foreground=self.colors['status_color'])
        self.status.pack(anchor='w')
    
    def _create_card(self, parent):
        card = tk.Frame(parent, bg=self.colors['frame_bg'], relief='flat', bd=1,
                       highlightbackground=self.colors['border_color'], highlightthickness=1)
        card.pack(fill='x', pady=(0, 15))
        return card
    
    def browse_wad(self):
        if path := filedialog.askopenfilename(filetypes=[(strings.FILE_DIALOG_WAD_FILES, strings.FILE_DIALOG_WAD_EXT)]):
            self.wad_path.set(path)
    
    def browse_out(self):
        if path := filedialog.askdirectory():
            self.out_path.set(path)
    
    def add_color(self):
        if color := colorchooser.askcolor()[0]:
            rgb = tuple(map(int, color))
            if rgb not in self.transparent_colors:
                self.transparent_colors.add(rgb)
                self.color_list.insert(tk.END, strings.COLOR_FORMAT % rgb)
    
    def remove_color(self):
        if sel := self.color_list.curselection():
            idx = sel[0]
            text = self.color_list.get(idx)
            rgb = tuple(map(int, text.replace(strings.COLOR_PREFIX, "").split()))
            self.transparent_colors.discard(rgb)
            self.color_list.delete(idx)
    
    def set_status(self, text):
        self.status.config(text=text)
        self.update_idletasks()
    
    def show_credits(self):
        win = tk.Toplevel(self)
        win.title(strings.CREDITS_TITLE)
        win.resizable(False, False)
        win.transient(self)
        win.grab_set()
        win.configure(bg=self.colors['bg_color'])
        if os.path.exists(ICON_PATH):
            try:
                win.iconbitmap(ICON_PATH)
            except Exception:
                pass
        
        if sys.platform == 'win32':
            win.after(1, lambda: set_dark_title_bar(win))
        
        win.update_idletasks()
        x = (win.winfo_screenwidth() // 2) - (win.winfo_width() // 2)
        y = (win.winfo_screenheight() // 2) - (win.winfo_height() // 2)
        win.geometry(f"+{x}+{y}")
        
        content = self._create_card(win)
        content.pack(padx=20, pady=20, fill='both', expand=True)
        inner = tk.Frame(content, bg=self.colors['frame_bg'], padx=30, pady=25)
        inner.pack(fill='both', expand=True)
        
        credits_data = [
            (strings.CREDITS_PROGRAM_NAME, theme.FONTS['title']),
            (strings.CREDITS_VERSION, theme.FONTS['subtitle']),
            (strings.CREDITS_DESCRIPTION, theme.FONTS['body']),
            ("", theme.FONTS['body']),
            (strings.CREDITS_AUTHOR, theme.FONTS['body']),
            (strings.CREDITS_YEAR, theme.FONTS['body']),
            ("", theme.FONTS['body']),
        ]
        
        for text, font in credits_data:
            if text:
                tk.Label(inner, text=text, font=font, bg=self.colors['frame_bg'],
                        fg=self.colors['text_color']).pack(pady=4)
            else:
                tk.Label(inner, text="", bg=self.colors['frame_bg']).pack(pady=8)
        
        ttk.Button(inner, text="OK", command=win.destroy, style='Accent.TButton', width=15).pack(pady=(5, 0))
    
    def run(self):
        if not self.wad_path.get() or not self.out_path.get():
            messagebox.showerror(strings.ERROR_TITLE, strings.ERROR_SELECT_FILES)
            return
        
        extract_wad(self.wad_path.get(), self.out_path.get(), self.set_status,
                   self.transparent_colors, self.use_transparency.get())
        self.set_status(strings.STATUS_DONE)

if __name__ == "__main__":
    WadGUI().mainloop()
