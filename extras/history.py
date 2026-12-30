import ctypes
import re
import resource
import sys

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, GLib, Gtk, Pango

resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
ctypes.CDLL(None).prctl(4, 0, 0, 0, 0)
private = re.compile(
    r"password|passwd|token|secret|bearer|authorization|cookie|api.?key|private.?key|密码|密钥|口令|验证码|://\S+@|sk-[\w-]+|gh[pousr]_|\b(?:mysql|sshpass|redis-cli)\b.*\s-(?:p|a)\S|--(?:pass|auth)|\b\w*(?:pwd|pass)=|[\w+/=-]{38,}",
    re.IGNORECASE,
)


def commands(text):
    seen = set()
    for item in reversed(re.split(r"(?m)^ *\d+[ *] +", text)[1:]):
        s = item.rstrip("\n").strip(" ")
        if (
            not s
            or len(s) > 1800
            or s in seen
            or not s.isprintable()
            or private.search(s)
        ):
            continue
        seen.add(s)
        yield s


def main():
    lines = list(commands(sys.stdin.read()))
    win = Gtk.Window(title="历史命令  ·  F8")
    win.set_default_size(730, 480)
    win.set_position(Gtk.WindowPosition.CENTER)
    win.connect("destroy", lambda *_: Gtk.main_quit())
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin=14, spacing=10)
    win.add(box)
    entry = Gtk.SearchEntry()
    entry.set_placeholder_text("输入关键词搜索，例如 git、docker、ffmpeg")
    box.pack_start(entry, False, False, 0)
    tip = Gtk.Label(xalign=0)
    box.pack_start(tip, False, False, 0)
    area = Gtk.ScrolledWindow()
    box.pack_start(area, True, True, 0)
    view = Gtk.ListBox()
    area.add(view)
    view.set_activate_on_single_click(True)
    result = []

    def refresh(*_):
        keywords = entry.get_text().casefold().split()
        for r in view.get_children():
            r.destroy()
        found = [s for s in lines if all(k in s.casefold() for k in keywords)]
        tip.set_text(
            f"显示 {min(len(found), 100)} 条  ·  单击填入终端，回车执行  ·  Esc 取消"
            if found
            else "没有匹配的命令"
        )
        for cmd in found[:100]:
            row = Gtk.ListBoxRow()
            row.command = cmd
            label = Gtk.Label(xalign=0, margin=9)
            label.set_markup("<tt>" + GLib.markup_escape_text(cmd) + "</tt>")
            label.set_line_wrap(True)
            label.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
            label.set_max_width_chars(76)
            row.add(label)
            view.add(row)
        view.show_all()
        area.get_vadjustment().set_value(0)

    def choose(v, r):
        if r:
            result.append(r.command)
            win.destroy()

    view.connect("row-activated", choose)
    entry.connect("search-changed", refresh)
    entry.connect(
        "activate", lambda *_: (refresh(), choose(view, view.get_row_at_index(0)))
    )
    entry.connect("stop-search", lambda *_: win.destroy())
    win.connect(
        "key-press-event",
        lambda w, e: w.destroy() if e.keyval == Gdk.KEY_Escape else False,
    )
    refresh()
    win.show_all()
    entry.grab_focus()
    win.present()
    Gtk.main()
    if result:
        sys.stdout.write(result[0])


if __name__ == "__main__":
    main()
