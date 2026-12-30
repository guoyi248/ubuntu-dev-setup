import ctypes
import os
import re
import resource
import sys
import time

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Wnck", "3.0")
from gi.repository import Gdk, Gio, GLib, Gtk, Wnck

secret = re.compile(
    r"密码|口令|验证码|密钥|私钥|助记词|令牌|银行卡|身份证|授权码|password|passwd|passphrase|token|bearer|cookie|authorization|api[ _-]?key|secret|private key|://[^/ ]+:[^/ ]+@|[?&][^= ]+=|(?:sk-|gh[pousr]_|github_pat_|AKIA|AIza|eyJ)[\w.-]+|[a-z0-9_+=/-]{24,}|(?:\d[ -]?){4,}|[\w.+-]+@[\w.-]+\.",
    re.IGNORECASE,
)


def allowed(t):
    if not t or not 2 <= len(t.strip()) <= 4096 or secret.search(t):
        return False
    return not (re.fullmatch(r"[!-~]+", t.strip()) and re.search(r"\d|[^a-zA-Z]", t))


def private(name):
    return re.search(
        "keepass|bitwarden|1password|lastpass|seahorse|enpass|proton pass|密码|密钥|incognito|private browsing|隐身|无痕|隐私浏览|inprivate|authenticator",
        name,
        re.IGNORECASE,
    )


class History(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="local.ubuntu_dev_setup.PrivateHistory")
        self.rows = []
        self.paused = False
        self.locked = False
        self.win = None
        self.seq = 0

    def do_startup(self):
        Gtk.Application.do_startup(self)
        self.hold()
        self.screen = Wnck.Screen.get_default()
        self.clip = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        self.clip.connect("owner-change", self.changed)
        self.get_dbus_connection().signal_subscribe(
            "org.gnome.ScreenSaver",
            "org.gnome.ScreenSaver",
            "ActiveChanged",
            None,
            None,
            Gio.DBusSignalFlags.NONE,
            self.lock,
        )
        GLib.timeout_add_seconds(2, self.expire)

    def lock(self, conn, sender, path, iface, signal, params, *args):
        self.locked = params.unpack()[0]
        if self.locked:
            self.clear()

    def clear(self, *args):
        self.seq += 1
        self.rows.clear()
        if self.win:
            self.win.destroy()

    def expire(self):
        now = time.monotonic()
        if self.rows and self.rows[-1][0] <= now:
            self.rows = [r for r in self.rows if r[0] > now]
            if self.win:
                self.win.destroy()
        return True

    def changed(self, c, event):
        self.seq += 1
        if self.paused or self.locked or c.get_owner():
            return
        self.screen.force_update()
        w = self.screen.get_active_window()
        if not w or private(
            (w.get_class_group_name() or "") + " " + (w.get_name() or "")
        ):
            return
        c.request_targets(self.targets, self.seq)

    def targets(self, c, atoms, count, n):
        if n != self.seq or not atoms:
            return
        names = [a.name().lower() for a in atoms]
        if any(
            re.search(
                "password|secret|sensitive|x-kde-passwordmanagerhint|hidden|image/|uri-list",
                x,
            )
            for x in names
        ):
            return
        if "utf8_string" in names or any(s.startswith("text/plain") for s in names):
            c.request_text(self.save, n)

    def save(self, c, t, n):
        if n != self.seq or self.paused or self.locked or not allowed(t):
            return
        self.rows = (
            [(time.monotonic() + 600, t)] + [r for r in self.rows if r[1] != t]
        )[:20]

    def choose(self, b, t):
        self.win.destroy()
        self.clip.set_text(t, -1)

    def toggle(self, *args):
        self.paused = not self.paused
        self.clear()
        self.activate()

    def do_activate(self):
        if self.locked:
            return
        self.expire()
        if self.win:
            self.win.present()
            return
        w = self.win = Gtk.ApplicationWindow(application=self, title="隐私剪贴板")
        w.set_default_size(500, 390)
        w.set_position(Gtk.WindowPosition.CENTER)
        w.connect("destroy", lambda *_: setattr(self, "win", None))
        w.connect(
            "key-press-event",
            lambda w, e: w.destroy() if e.keyval == Gdk.KEY_Escape else False,
        )
        w.connect(
            "notify::is-active",
            lambda win, _: win.destroy() if not win.is_active() else None,
        )
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, margin=14)
        w.add(box)
        box.pack_start(
            Gtk.Label(
                label="已暂停记录"
                if self.paused
                else "仅文本 · 最近 20 条 · 10 分钟过期 · 锁屏清空"
            ),
            False,
            False,
            0,
        )
        sc = Gtk.ScrolledWindow()
        box.pack_start(sc, True, True, 0)
        items = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        sc.add(items)
        if not self.rows:
            items.add(Gtk.Label(label="暂无历史记录"))
        for _, t in self.rows:
            b = Gtk.Button()
            label = Gtk.Label(label=" ".join(t.split())[:110], xalign=0)
            label.set_ellipsize(3)
            b.add(label)
            b.connect("clicked", self.choose, t)
            items.add(b)
        box.pack_start(
            Gtk.Label(label="点击记录后用 Ctrl + V 粘贴。敏感内容请先暂停记录。"),
            False,
            False,
            0,
        )
        bar = Gtk.Box(spacing=6, homogeneous=True)
        box.pack_start(bar, False, False, 0)
        for title, fn in [
            ("恢复记录" if self.paused else "暂停并清空", self.toggle),
            ("清空历史", self.clear),
            ("关闭窗口", lambda *_: w.destroy()),
            ("退出记录", lambda *_: self.quit()),
        ]:
            b = Gtk.Button(label=title)
            b.connect("clicked", fn)
            bar.add(b)
        w.show_all()
        w.present()


if __name__ == "__main__":
    if os.environ.get("XDG_SESSION_TYPE") != "x11":
        sys.exit("此工具只支持 X11 桌面。")
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    ctypes.CDLL(None).prctl(4, 0, 0, 0, 0)
    sys.exit(History().run(sys.argv))
