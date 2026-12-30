"""GNOME AppIndicator for CPU and memory."""

import subprocess

import gi
import psutil

gi.require_version("Gtk", "3.0")
gi.require_version("AyatanaAppIndicator3", "0.1")
from gi.repository import AyatanaAppIndicator3 as AppIndicator
from gi.repository import GLib, Gtk

indicator = AppIndicator.Indicator.new(
    "ubuntu-dev-monitor",
    "utilities-system-monitor-symbolic",
    AppIndicator.IndicatorCategory.SYSTEM_SERVICES,
)
menu = Gtk.Menu()
item = Gtk.MenuItem(label="打开系统监视器")
item.connect("activate", lambda *_: subprocess.Popen(["/usr/bin/gnome-system-monitor"]))
menu.append(item)
menu.show_all()
indicator.set_menu(menu)
indicator.set_status(AppIndicator.IndicatorStatus.ACTIVE)


def update():
    cpu = psutil.cpu_percent()
    ram = psutil.virtual_memory().percent
    indicator.set_label(f"CPU {cpu:.0f}%   内存 {ram:.0f}%", "")
    return True


update()
GLib.timeout_add_seconds(3, update)
Gtk.main()
