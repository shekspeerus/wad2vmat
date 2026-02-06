# -*- coding: utf-8 -*-
"""Theme configuration for wad2vmat GUI"""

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
    """Configure ttk styles with the given color scheme"""
    style.theme_use('clam')
    
    # Button styles
    button_config = {
        'borderwidth': 1,
        'bordercolor': colors['border_color'],
        'focuscolor': 'none'
    }
    
    style.configure('Accent.TButton',
                   background=colors['bg_color'],
                   foreground=colors['text_color'],
                   padding=10, **button_config)
    style.map('Accent.TButton',
              background=[('active', colors['accent_color']), ('pressed', colors['accent_color'])],
              foreground=[('active', 'black')])
    
    style.configure('TButton',
                   background=colors['frame_bg'],
                   foreground=colors['text_color'],
                   padding=8, **button_config)
    style.map('TButton',
              background=[('active', colors['accent_color']), ('pressed', colors['accent_color'])],
              foreground=[('active', 'black')])
    
    # Entry style
    style.configure('Modern.TEntry',
                   fieldbackground=colors['entry_bg'],
                   foreground=colors['text_color_dark'],
                   borderwidth=1,
                   bordercolor=colors['border_color'],
                   relief='solid',
                   padding=5)
    style.map('Modern.TEntry',
              fieldbackground=[('focus', colors['entry_bg'])])
    
    # Label styles
    style.configure('Header.TLabel',
                   background=colors['bg_color'],
                   foreground=colors['text_color_dark'],
                   font=FONTS['header'])
    style.configure('Body.TLabel',
                   background=colors['bg_color'],
                   foreground=colors['text_color_dark'],
                   font=FONTS['body'])
    
    # Checkbutton style
    style.configure('Body.TCheckbutton',
                   background=colors['frame_bg'],
                   foreground=colors['text_color'],
                   focuscolor='none')
    style.map('Body.TCheckbutton',
              background=[('active', colors['frame_bg'])])
    
    # Scrollbar style
    style.configure('TScrollbar',
                   background=colors['frame_bg'],
                   troughcolor=colors['bg_color'],
                   borderwidth=1,
                   bordercolor=colors['border_color'],
                   arrowcolor=colors['text_color'],
                   darkcolor=colors['frame_bg'],
                   lightcolor=colors['frame_bg'])
    style.map('TScrollbar',
              background=[('active', colors['accent_color'])],
              arrowcolor=[('active', 'black')])
