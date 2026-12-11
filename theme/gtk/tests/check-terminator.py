#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Check the header paint with Terminator's higher-priority CSS installed."""
from pathlib import Path
import sys
import cairo
import gi

gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk

if not Gtk.init_check()[0]:
    print('SKIP: Terminator header check needs a display')
    raise SystemExit(77)

root = Path(__file__).resolve().parents[1]
theme = Gtk.CssProvider()
theme.load_from_path(str(root / 'Ambiance/gtk-3.20/gtk.css'))
app = Gtk.CssProvider()
app.load_from_data(b'''
.terminator-terminal-window notebook header {
    background-color: @theme_bg_color;
}
''')
screen = Gdk.Screen.get_default()
Gtk.StyleContext.add_provider_for_screen(screen, theme, Gtk.STYLE_PROVIDER_PRIORITY_THEME)
Gtk.StyleContext.add_provider_for_screen(screen, app, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

path = Gtk.WidgetPath()
index = path.append_type(Gtk.Window)
path.iter_set_object_name(index, 'window')
path.iter_add_class(index, 'terminator-terminal-window')
index = path.append_type(Gtk.Notebook)
path.iter_set_object_name(index, 'notebook')
index = path.append_type(Gtk.Box)
path.iter_set_object_name(index, 'header')
path.iter_add_class(index, 'top')
context = Gtk.StyleContext()
context.set_screen(screen)
context.set_path(path)

for state in [Gtk.StateFlags.NORMAL, Gtk.StateFlags.BACKDROP]:
    context.set_state(state)
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 32, 16)
    Gtk.render_background(context, cairo.Context(surface), 0, 0, 32, 16)
    surface.flush()
    # cairo ARGB32 is a native-endian packed integer.
    offset = 8 * surface.get_stride() + 16 * 4
    pixel = int.from_bytes(surface.get_data()[offset:offset + 4], sys.byteorder)
    assert pixel == 0xffd8d5d0, (state, hex(pixel))
print('PASS: Ambiance header paint survives Terminator application CSS, focused and unfocused')
