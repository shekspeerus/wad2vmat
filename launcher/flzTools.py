# -*- coding: utf-8 -*-
import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox
import importlib.util

import shared.theme as theme
import shared.animation_config as animation_config
import strings.launcher as launcher_strings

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
            except Exception:
                pass
    except ImportError:
        def set_dark_title_bar(window): pass
else:
    def set_dark_title_bar(window): pass

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT_DIR = getattr(sys, "_MEIPASS", PROJECT_ROOT)
ICON_PATH = os.path.join(SCRIPT_DIR, "icon.ico")

TOOLS = [
    {"id": "tools.wad2vmat.wad2vmat", "name": "wad2vmat",
     "description": "A mass converter of textures from the\nWAD3 pack to Source 2 materials\n(csgo_environment.vfx)."},
    {"id": "tools.wad_seeker.wad_seeker", "name": "wad_seeker",
     "description": "Searches for WAD files in a directory\nand shows a list of all texture names\nwith their source WAD paths in a table."},
]


def load_tool_module(tool_id):
    try:
        return importlib.import_module(tool_id)
    except ImportError:
        script_path = os.path.join(SCRIPT_DIR, tool_id.replace(".", os.sep) + ".py")
        if os.path.isfile(script_path):
            spec = importlib.util.spec_from_file_location(tool_id.split(".")[-1], script_path)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                return module
        return None


def _hex_interp(level):
    v = max(0, min(255, int(level)))
    return f"#{v:02x}{v:02x}{v:02x}"


def _apply_colors_to_widgets(widget, colors):
    bg = colors.get('frame_bg', colors.get('bg_color', '#000000'))
    fg = colors.get('text_color', colors.get('text_color_dark', '#ffffff'))
    accent = colors.get('accent_color', fg)
    border = colors.get('border_color', fg)
    entry_bg = colors.get('entry_bg', '#000000')
    
    def try_configure(w, **kwargs):
        try: w.configure(**kwargs)
        except: pass
    
    try:
        if isinstance(widget, (tk.Label, tk.Button)):
            try_configure(widget, bg=bg, fg=fg)
        elif isinstance(widget, tk.Canvas):
            try_configure(widget, bg=bg, highlightbackground=border, highlightcolor=accent)
            try:
                for item in widget.find_all():
                    widget.itemconfig(item, fill=fg)
            except: pass
        elif isinstance(widget, tk.Frame):
            try_configure(widget, bg=bg, highlightbackground=border, highlightcolor=accent)
        elif isinstance(widget, tk.Listbox):
            try_configure(widget, bg=entry_bg, fg=fg, selectbackground=accent,
                         selectforeground='black', highlightbackground=border, highlightcolor=accent)
        elif isinstance(widget, tk.Tk):
            try_configure(widget, bg=bg)
        elif isinstance(widget, (ttk.Label, ttk.Button, ttk.Checkbutton)):
            try_configure(widget, foreground=fg)
    except: pass
    
    for child in widget.winfo_children():
        _apply_colors_to_widgets(child, colors)


class ColorFade:
    def __init__(self, root, content_frame):
        self.root = root
        self.content_frame = content_frame
        self.alpha = 0.0
        self._fade_job = None
    
    def _get_colors_for_alpha(self, alpha):
        level = 255 * (1.0 - max(0, min(1, alpha)))
        c = _hex_interp(level)
        return {
            'bg_color': "#000000", 'frame_bg': "#000000", 'accent_color': c,
            'accent_hover': c, 'text_color': c, 'text_color_dark': c,
            'border_color': c, 'entry_bg': "#000000", 'status_color': c
        }
    
    def _apply_alpha(self, force_update=False):
        colors = self._get_colors_for_alpha(self.alpha)
        theme.configure_theme(self.root.style, colors)
        if hasattr(self.content_frame, 'winfo_children'):
            for child in self.content_frame.winfo_children():
                if hasattr(child, 'style') and isinstance(child.style, ttk.Style):
                    theme.configure_theme(child.style, colors)
        try: self.root.configure(bg=colors.get('bg_color', '#000000'))
        except: pass
        _apply_colors_to_widgets(self.content_frame, colors)
        if force_update:
            self.root.update_idletasks()
    
    def _ease_in_out(self, t):
        if t <= 0.5:
            return 2.0 * t * t
        return 1.0 - (-2.0 * t + 2.0) ** 2 / 2.0
    
    def fade_to(self, target_alpha, steps=None, duration=None, callback=None):
        steps = steps or animation_config.FADE_STEPS
        duration = duration or animation_config.FADE_DURATION
        start_alpha = self.alpha
        step_ms = max(1, int(duration / steps))
        
        if self._fade_job:
            try: self.root.after_cancel(self._fade_job)
            except: pass
        
        def step(i):
            if i <= steps:
                t = i / steps
                eased = self._ease_in_out(t)
                self.alpha = max(0.0, min(1.0, start_alpha + (target_alpha - start_alpha) * eased))
                self._apply_alpha(force_update=(i == steps))
                if i < steps:
                    self._fade_job = self.root.after(step_ms, lambda i=i: step(i + 1))
                else:
                    self.root.update_idletasks()
                    if callback: callback()
        step(0)


class FlzToolsLauncher(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(launcher_strings.WINDOW_TITLE)
        self.resizable(False, False)
        self.colors = theme.COLORS
        self.configure(bg=self.colors["bg_color"])
        self.style = ttk.Style()
        theme.configure_theme(self.style, self.colors)
        
        if os.path.exists(ICON_PATH):
            try: self.iconbitmap(ICON_PATH)
            except: pass
        
        self.current_content = None
        self.current_tool_id = None
        self.fade_overlay = None
        self._build_ui()
        self.update_idletasks()
        self.after(100, self._store_launcher_size)
        
        if sys.platform == "win32":
            self.after(10, lambda: set_dark_title_bar(self))
    
    def _store_launcher_size(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        self.launcher_size = (w, h) if w > 1 and h > 1 else (500, 400)
    
    def _build_ui(self):
        self.content_frame = tk.Frame(self, bg=self.colors["bg_color"])
        self.content_frame.pack(fill="both", expand=True)
        self._build_launcher_ui()
    
    def _build_launcher_ui(self, colors=None):
        c = colors or self.colors
        if self.current_content:
            self.current_content.destroy()
        
        main_frame = tk.Frame(self.content_frame, bg=c["bg_color"], padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)
        self.current_content = main_frame
        
        header = tk.Frame(main_frame, bg=c["bg_color"])
        header.pack(fill="x", pady=(0, 15))
        ttk.Label(header, text=launcher_strings.WINDOW_TITLE, style="Header.TLabel", font=theme.FONTS["title"]).pack(anchor="w")
        ttk.Label(header, text=launcher_strings.SUBTITLE, style="Body.TLabel", foreground=c["status_color"]).pack(anchor="w", pady=(2, 0))
        ttk.Label(header, text=launcher_strings.LABEL_CHOOSE_TOOL, style="Body.TLabel").pack(anchor="w", pady=(8, 0))
        
        for tool in TOOLS:
            self._create_tool_card(main_frame, tool, c)
    
    def _create_card(self, parent, c=None):
        c = c or self.colors
        card = tk.Frame(parent, bg=c["frame_bg"], relief="flat", bd=1,
                       highlightbackground=c["border_color"], highlightthickness=1)
        card.pack(fill="x", pady=(0, 12))
        return card
    
    def _create_tool_card(self, parent, tool, c=None):
        c = c or self.colors
        card = self._create_card(parent, c)
        inner = tk.Frame(card, bg=c["frame_bg"], padx=15, pady=15)
        inner.pack(fill="x")
        row = tk.Frame(inner, bg=c["frame_bg"])
        row.pack(fill="x")
        ttk.Label(row, text=tool["name"], style="Header.TLabel").pack(side="left", anchor="w")
        ttk.Button(row, text="Launch", command=lambda: self._transition_to_tool(tool["id"]), width=12).pack(side="right")
        ttk.Label(inner, text=tool["description"], style="Body.TLabel").pack(anchor="w", pady=(4, 0))
    
    def _ease_in_out(self, t):
        if t <= 0.5:
            return 2.0 * t * t
        return 1.0 - (-2.0 * t + 2.0) ** 2 / 2.0
    
    def _animate_resize(self, tw, th, steps=None, duration=None, callback=None):
        steps = steps or animation_config.RESIZE_STEPS
        duration = duration or animation_config.RESIZE_DURATION
        self.update_idletasks()
        sx, sy, sw, sh = self.winfo_x(), self.winfo_y(), self.winfo_width(), self.winfo_height()
        cx, cy = sx + sw // 2, sy + sh // 2
        tx, ty = cx - tw // 2, cy - th // 2
        scrw, scrh = self.winfo_screenwidth(), self.winfo_screenheight()
        tx, ty = max(0, min(tx, scrw - tw)), max(0, min(ty, scrh - th))
        step_ms = max(1, int(duration / steps))
        
        def step(i):
            if i <= steps:
                t = i / steps
                eased = self._ease_in_out(t)
                w = int(sw + (tw - sw) * eased)
                h = int(sh + (th - sh) * eased)
                x = max(0, min(int(sx + (tx - sx) * eased), scrw - w))
                y = max(0, min(int(sy + (ty - sy) * eased), scrh - h))
                self.geometry(f"{w}x{h}+{x}+{y}")
                if i < steps:
                    self.after(step_ms, lambda i=i: step(i + 1))
                elif callback:
                    callback()
        step(0)
    
    def _transition_to_tool(self, tool_id):
        module = load_tool_module(tool_id)
        if not module:
            messagebox.showerror("Error", f"Tool not found: {tool_id}")
            return
        if not hasattr(module, 'create_widget'):
            messagebox.showerror("Error", f"Tool {tool_id} doesn't support embedded mode")
            return
        
        temp_widget = module.create_widget(self)
        temp_widget.update_idletasks()
        tool_size = temp_widget.get_window_size() if hasattr(temp_widget, 'get_window_size') else (600, 550)
        tool_title = temp_widget.get_window_title() if hasattr(temp_widget, 'get_window_title') else tool_id
        temp_widget.destroy()
        
        if not self.fade_overlay:
            self.fade_overlay = ColorFade(self, self.content_frame)
        
        def fade_out_done():
            def resize_done():
                self.fade_overlay.alpha = 1.0
                self.fade_overlay._apply_alpha()
                self.update_idletasks()
                self.current_content.destroy()
                self.current_content = None
                black_colors = self.fade_overlay._get_colors_for_alpha(1.0)
                tool_widget = module.create_widget(self.content_frame, back_callback=self._transition_to_launcher, initial_colors=black_colors)
                tool_widget.pack(fill="both", expand=True)
                self.current_content = tool_widget
                self.current_tool_id = tool_id
                self.title(tool_title)
                self.update_idletasks()
                def fade_in_done():
                    self.fade_overlay.alpha = 0.0
                    self.fade_overlay._apply_alpha()
                self.fade_overlay.fade_to(0.0, callback=fade_in_done)
            self._animate_resize(tool_size[0], tool_size[1], callback=resize_done)
        
        self.fade_overlay.alpha = 0.0
        self.fade_overlay._apply_alpha()
        self.fade_overlay.fade_to(1.0, callback=fade_out_done)
    
    def _transition_to_launcher(self):
        if not self.fade_overlay:
            self.fade_overlay = ColorFade(self, self.content_frame)
        
        def fade_out_done():
            def resize_done():
                self.fade_overlay.alpha = 1.0
                self.fade_overlay._apply_alpha()
                self.update_idletasks()
                if self.current_content:
                    self.current_content.destroy()
                self.current_content = None
                self.current_tool_id = None
                black_colors = self.fade_overlay._get_colors_for_alpha(1.0)
                self._build_launcher_ui(colors=black_colors)
                self.title(launcher_strings.WINDOW_TITLE)
                self.update_idletasks()
                def fade_in_done():
                    self.fade_overlay.alpha = 0.0
                    self.fade_overlay._apply_alpha()
                self.fade_overlay.fade_to(0.0, callback=fade_in_done)
            target_size = getattr(self, 'launcher_size', (500, 400))
            if target_size[0] < 10 or target_size[1] < 10:
                target_size = (500, 400)
            self._animate_resize(target_size[0], target_size[1], callback=resize_done)
        
        self.fade_overlay.alpha = 0.0
        self.fade_overlay._apply_alpha()
        self.fade_overlay.fade_to(1.0, callback=fade_out_done)


def main():
    FlzToolsLauncher().mainloop()


if __name__ == "__main__":
    main()
