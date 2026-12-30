"""Apply GNOME's screen timeout and ambient light setting on power changes."""

from gi.repository import Gio, GLib

session = Gio.Settings.new("org.gnome.desktop.session")
power = Gio.Settings.new("org.gnome.settings-daemon.plugins.power")


def apply(on_battery):
    delay = 900 if on_battery else 0
    if not session.set_uint("idle-delay", delay):
        raise RuntimeError("Unable to set idle-delay")
    if not power.set_boolean("ambient-enabled", on_battery):
        raise RuntimeError("Unable to set ambient-enabled")
    Gio.Settings.sync()
    print(
        f"OnBattery={on_battery}, idle-delay={delay}, ambient-enabled={on_battery}",
        flush=True,
    )


def main():
    loop = GLib.MainLoop()
    proxy = Gio.DBusProxy.new_for_bus_sync(
        Gio.BusType.SYSTEM,
        Gio.DBusProxyFlags.GET_INVALIDATED_PROPERTIES,
        None,
        "org.freedesktop.UPower",
        "/org/freedesktop/UPower",
        "org.freedesktop.UPower",
        None,
    )

    def update(*args):
        state = proxy.get_cached_property("OnBattery")
        if state is None:
            loop.quit()
            return False
        apply(state.get_boolean())
        return True

    def changed(proxy, props, invalid):
        if "OnBattery" in props.unpack() or "OnBattery" in invalid:
            update()

    proxy.connect("g-properties-changed", changed)
    proxy.connect("notify::g-name-owner", update)
    if update():
        loop.run()
    raise SystemExit("UPower unavailable, retrying")


if __name__ == "__main__":
    main()
