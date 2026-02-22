# -*- coding: utf-8 -*-
from tkinter import ttk

COLORS = {
    'bg_color': "#000000",
    'frame_bg': "#000000",
    'accent_color': "#ffffff",
    'accent_hover': "#ffffff",
    'text_color': "#ffffff",
    'text_color_dark': "#ffffff",
    'border_color': "#ffffff",
    'entry_bg': "#000000",
    'status_color': "#ffffff"
}

FONTS = {
    'header': ('Segoe UI', 9, 'bold'),
    'body': ('Segoe UI', 9),
    'monospace': ('Consolas', 9),
    'title': ('Segoe UI', 18, 'bold'),
    'subtitle': ('Segoe UI', 10)
}


def configure_theme(style, colors):
    style.theme_use('clam')
    border_c = colors['border_color']
    style.configure('.', bordercolor=border_c, lightcolor=border_c, darkcolor=border_c)
    
    button_config = {'borderwidth': 1, 'bordercolor': border_c, 'lightcolor': border_c, 'darkcolor': border_c, 'focuscolor': 'none'}
    
    style.configure('Accent.TButton', background=colors['bg_color'], foreground=colors['text_color'], padding=10, **button_config)
    style.map('Accent.TButton',
              background=[('active', colors['accent_color']), ('pressed', colors['accent_color'])],
              foreground=[('active', 'black')],
              lightcolor=[('pressed', border_c), ('active', border_c)],
              darkcolor=[('pressed', border_c), ('active', border_c)],
              bordercolor=[('pressed', border_c), ('active', border_c)])
    
    style.configure('TButton', background=colors['frame_bg'], foreground=colors['text_color'], padding=8, **button_config)
    style.map('TButton',
              background=[('active', colors['accent_color']), ('pressed', colors['accent_color'])],
              foreground=[('active', 'black')],
              lightcolor=[('pressed', border_c), ('active', border_c)],
              darkcolor=[('pressed', border_c), ('active', border_c)],
              bordercolor=[('pressed', border_c), ('active', border_c)])
    
    style.configure('Modern.TEntry', fieldbackground=colors['entry_bg'], foreground=colors['text_color_dark'],
                   insertcolor=colors['text_color_dark'], borderwidth=1, bordercolor=border_c,
                   lightcolor=border_c, darkcolor=border_c, relief='solid', padding=5)
    style.map('Modern.TEntry',
              fieldbackground=[('focus', colors['entry_bg'])],
              bordercolor=[('focus', border_c)],
              lightcolor=[('focus', border_c)],
              darkcolor=[('focus', border_c)])
    
    style.configure('Header.TLabel', background=colors['bg_color'], foreground=colors['text_color_dark'], font=FONTS['header'])
    style.configure('Body.TLabel', background=colors['bg_color'], foreground=colors['text_color_dark'], font=FONTS['body'])
    
    style.configure('Body.TCheckbutton', background=colors['frame_bg'], foreground=colors['text_color'],
                   indicatorbackground=colors['frame_bg'], indicatorforeground=border_c,
                   bordercolor=border_c, lightcolor=border_c, darkcolor=border_c, focuscolor='none')
    style.map('Body.TCheckbutton',
              background=[('active', colors['frame_bg'])],
              indicatorbackground=[('active', colors['frame_bg']), ('pressed', colors['frame_bg'])],
              indicatorforeground=[('active', border_c), ('pressed', border_c)])
    
    style.configure('TScrollbar', background=colors['frame_bg'], troughcolor=colors['bg_color'],
                   borderwidth=1, bordercolor=border_c, lightcolor=border_c, darkcolor=border_c, arrowcolor=colors['text_color'])
    style.map('TScrollbar', background=[('active', colors['accent_color'])], arrowcolor=[('active', 'black')])
