# -*- coding: utf-8 -*-
import os
import struct
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import strings.wad_seeker as strings
import shared.theme as theme

if sys.platform == 'win32':
    try:
        import ctypes
        from ctypes import wintypes
        def set_dark_title_bar(window):
            try:
                hwnd = window.winfo_id()
                user32 = ctypes.windll.user32
                dwmapi = ctypes.windll.dwmapi
                root_hwnd = user32.GetParent(hwnd)
                target_hwnd = root_hwnd if root_hwnd != 0 else hwnd
                value = ctypes.c_int(1)
                for h in [target_hwnd, hwnd]:
                    for attr in [20, 19]:
                        dwmapi.DwmSetWindowAttribute(wintypes.HWND(h), attr, ctypes.byref(value), ctypes.sizeof(value))
            except: pass
    except ImportError:
        def set_dark_title_bar(window): pass
else:
    def set_dark_title_bar(window): pass

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT_DIR = getattr(sys, "_MEIPASS", PROJECT_ROOT)
ICON_PATH = os.path.join(SCRIPT_DIR, "icon.ico")


def read_wad_textures(wad_path):
    textures = []
    try:
        with open(wad_path, "rb") as f:
            header = f.read(12)
            if len(header) != 12:
                return textures
            magic, num_entries, dir_offset = struct.unpack("<4sii", header)
            if magic != b"WAD3":
                return textures
            f.seek(dir_offset)
            for _ in range(num_entries):
                entry = f.read(32)
                if len(entry) != 32:
                    break
                offset, dsize, size, entry_type, compression, pad, name = struct.unpack("<iiiBBH16s", entry)
                name = name.split(b"\x00", 1)[0].decode('latin-1', errors='ignore')
                if name:
                    textures.append(name)
    except Exception:
        pass
    return textures


def search_wad_textures(root_dir, status_cb=None):
    results = []
    wad_count = 0
    for root, dirs, files in os.walk(root_dir):
        for filename in files:
            if filename.lower().endswith(".wad"):
                wad_path = os.path.join(root, filename)
                textures = read_wad_textures(wad_path)
                if textures:
                    wad_count += 1
                    for tex in textures:
                        results.append((tex, wad_path))
                if status_cb:
                    status_cb(strings.STATUS_FOUND % (len(results), wad_count))
    return sorted(results, key=lambda x: x[0].lower()), wad_count


class WadSeekerWidget(tk.Frame):
    def __init__(self, parent=None, back_callback=None, initial_colors=None):
        super().__init__(parent)
        self.colors = initial_colors if initial_colors else theme.COLORS.copy()
        self.configure(bg=self.colors['bg_color'])
        self.style = ttk.Style()
        theme.configure_theme(self.style, self.colors)
        self._configure_treeview_style()
        self.search_dir = tk.StringVar()
        self.back_callback = back_callback
        self._build_ui()
    
    def _configure_treeview_style(self):
        self.style.configure('Results.Treeview',
            background=self.colors['entry_bg'],
            foreground=self.colors['text_color'],
            fieldbackground=self.colors['entry_bg'],
            borderwidth=1,
            relief='solid',
            rowheight=22
        )
        self.style.configure('Results.Treeview.Heading',
            background=self.colors['frame_bg'],
            foreground=self.colors['text_color'],
            borderwidth=1,
            relief='flat'
        )
        self.style.map('Results.Treeview',
            background=[('selected', self.colors['accent_color'])],
            foreground=[('selected', 'black')]
        )
        self.style.map('Results.Treeview.Heading',
            background=[('active', self.colors['accent_color'])],
            foreground=[('active', 'black')]
        )
    
    def get_window_size(self):
        self.update_idletasks()
        return (750, 500)
    
    def get_window_title(self):
        return strings.WINDOW_TITLE
    
    def _build_ui(self):
        main_frame = tk.Frame(self, bg=self.colors['bg_color'], padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        top_frame = tk.Frame(main_frame, bg=self.colors['bg_color'])
        top_frame.pack(fill='x')
        self._create_search_section(top_frame)
        
        bottom_frame = tk.Frame(main_frame, bg=self.colors['bg_color'])
        bottom_frame.pack(side='bottom', fill='x')
        self._create_status_bar(bottom_frame)
        self._create_action_buttons(bottom_frame)
        
        middle_frame = tk.Frame(main_frame, bg=self.colors['bg_color'])
        middle_frame.pack(fill='both', expand=True)
        self._create_results_table(middle_frame)
    
    def _create_search_section(self, parent):
        frame = self._create_card(parent)
        inner = tk.Frame(frame, bg=self.colors['frame_bg'], padx=15, pady=15)
        inner.pack(fill='x')
        ttk.Label(inner, text=strings.LABEL_SEARCH_DIR, style='Header.TLabel').pack(anchor='w', pady=(0, 8))
        input_frame = tk.Frame(inner, bg=self.colors['frame_bg'])
        input_frame.pack(fill='x')
        ttk.Entry(input_frame, textvariable=self.search_dir, width=50, style='Modern.TEntry').pack(side='left', fill='x', expand=True, padx=(0, 8))
        ttk.Button(input_frame, text=strings.BUTTON_BROWSE, command=self.browse_dir, width=12).pack(side='left')
    
    def _create_results_table(self, parent):
        frame = self._create_card(parent, expand=True)
        inner = tk.Frame(frame, bg=self.colors['frame_bg'], padx=15, pady=15)
        inner.pack(fill='both', expand=True)
        ttk.Label(inner, text=strings.LABEL_RESULTS, style='Header.TLabel').pack(anchor='w', pady=(0, 8))
        
        table_frame = tk.Frame(inner, bg=self.colors['frame_bg'])
        table_frame.pack(fill='both', expand=True)
        
        scrollbar_y = ttk.Scrollbar(table_frame, orient='vertical')
        scrollbar_y.pack(side='right', fill='y')
        
        scrollbar_x = ttk.Scrollbar(table_frame, orient='horizontal')
        scrollbar_x.pack(side='bottom', fill='x')
        
        self.tree = ttk.Treeview(
            table_frame,
            columns=('texture', 'wad_path'),
            show='headings',
            style='Results.Treeview',
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )
        self.tree.heading('texture', text=strings.COL_TEXTURE, anchor='w')
        self.tree.heading('wad_path', text=strings.COL_WAD_PATH, anchor='w')
        self.tree.column('texture', width=200, minwidth=100)
        self.tree.column('wad_path', width=450, minwidth=200)
        self.tree.pack(side='left', fill='both', expand=True)
        
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)
    
    def _create_action_buttons(self, parent):
        frame = tk.Frame(parent, bg=self.colors['bg_color'])
        frame.pack(side='bottom', fill='x')
        run_btn = ttk.Button(frame, text=strings.BUTTON_RUN, command=self.run, style='Accent.TButton', width=20)
        run_btn.pack(side='left', padx=(0, 10))
        
        ttk.Button(frame, text=strings.BUTTON_CLEAR, command=self.clear_results, width=12).pack(side='left')
        
        if self.back_callback:
            def create_back_button():
                frame.update_idletasks()
                btn_height = run_btn.winfo_height()
                if btn_height < 10:
                    btn_height = 32
                btn_container = tk.Frame(frame, bg=self.colors['bg_color'], height=btn_height)
                btn_container.pack(side='right', padx=(10, 0))
                back_canvas = tk.Canvas(btn_container, width=btn_height, height=btn_height, bg=self.colors['frame_bg'],
                                       highlightthickness=1, highlightbackground=self.colors['border_color'],
                                       highlightcolor=self.colors['accent_color'], relief='solid', bd=1)
                back_canvas.pack()
                cx, cy = btn_height // 2, btn_height // 2
                back_canvas.create_text(cx, cy, text="←", fill=self.colors['text_color'],
                                       font=('Segoe UI', max(12, btn_height // 2), 'bold'), tags='arrow')
                back_canvas.bind('<Button-1>', lambda e: self.back_callback())
                back_canvas.bind('<Enter>', lambda e: (back_canvas.config(bg=self.colors['accent_color']), back_canvas.itemconfig('arrow', fill='black')))
                back_canvas.bind('<Leave>', lambda e: (back_canvas.config(bg=self.colors['frame_bg']), back_canvas.itemconfig('arrow', fill=self.colors['text_color'])))
                self.back_button_canvas = back_canvas
            frame.after(10, create_back_button)
    
    def _create_status_bar(self, parent):
        frame = tk.Frame(parent, bg=self.colors['bg_color'], height=30)
        frame.pack(side='bottom', fill='x', pady=(10, 0))
        self.status = ttk.Label(frame, text="", style='Body.TLabel', foreground=self.colors['status_color'])
        self.status.pack(anchor='w')
    
    def _create_card(self, parent, expand=False):
        card = tk.Frame(parent, bg=self.colors['frame_bg'], relief='flat', bd=1,
                       highlightbackground=self.colors['border_color'], highlightthickness=1)
        card.pack(fill='both' if expand else 'x', expand=expand, pady=(0, 10))
        return card
    
    def browse_dir(self):
        if path := filedialog.askdirectory():
            self.search_dir.set(path)
    
    def set_status(self, text):
        self.status.config(text=text)
        self.update_idletasks()
    
    def clear_results(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.set_status("")
    
    def run(self):
        search_path = self.search_dir.get()
        if not search_path or not os.path.isdir(search_path):
            messagebox.showerror(strings.ERROR_TITLE, strings.ERROR_SELECT_DIR)
            return
        
        self.clear_results()
        self.set_status(strings.STATUS_SEARCHING)
        
        results, wad_count = search_wad_textures(search_path, self.set_status)
        
        if results:
            for texture, wad_path in results:
                self.tree.insert('', 'end', values=(texture, wad_path))
            self.set_status(strings.STATUS_DONE % (len(results), wad_count))
        else:
            self.set_status(strings.STATUS_NO_TEXTURES)


class WadSeekerGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(strings.WINDOW_TITLE)
        self.resizable(True, True)
        self.minsize(600, 400)
        self.colors = theme.COLORS
        self.configure(bg=self.colors['bg_color'])
        self.style = ttk.Style()
        theme.configure_theme(self.style, self.colors)
        if os.path.exists(ICON_PATH):
            try: self.iconbitmap(ICON_PATH)
            except: pass
        self.widget = WadSeekerWidget(self)
        self.widget.pack(fill='both', expand=True)
        if sys.platform == 'win32':
            self.after(10, lambda: set_dark_title_bar(self))


def create_widget(parent, back_callback=None, initial_colors=None):
    return WadSeekerWidget(parent, back_callback=back_callback, initial_colors=initial_colors)


if __name__ == "__main__":
    WadSeekerGUI().mainloop()
