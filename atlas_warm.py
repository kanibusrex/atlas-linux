"""
A quicker start on Linux. Most of the wait for Atlas's window is WebKit: a big library to read in, then two
processes of its own (the page's and the network's) that have to start and find each other. None of that needs
Atlas, so it is set going first, and gets on with it while Python imports the rest. pywebview is then given the
web view made here, where it would have made one.

Nothing depends on it: if any of it fails, pywebview makes its own, as it does when atlas.py is run by itself.
"""
import importlib
import sys
import threading

APP_ID = "dev.atlas.Atlas"
# what Atlas imports, in pieces: WebKit's processes are answered between one and the next
PARTS = ("subprocess", "http.server", "sqlite3", "zipfile", "urllib.request", "asyncio", "atlas_core", "atlas_linux",
         "bottle", "webview.util", "webview", "webview.platforms.gtk", "atlas")


def _library():
    import ctypes
    try:
        ctypes.CDLL("libwebkit2gtk-4.1.so.0")   # (other threads run while it loads)
    except OSError:
        pass


def _is_open(Gio, GLib):
    """Whether an Atlas is open already: this one then only passes its folder on, and makes no window."""
    try:
        bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        r = bus.call_sync("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "NameHasOwner",
                          GLib.Variant("(s)", (APP_ID,)), None, Gio.DBusCallFlags.NONE, 1000, None)
        return r.unpack()[0]
    except GLib.Error:
        return False


def begin(always=False):
    own_window = sys.argv[1:2] in (["--pick"], ["--window"])
    if not own_window and sys.argv[1:2] and sys.argv[1].startswith("--"):
        return
    try:
        from gi.repository import Gio, GLib
        if not (always or own_window) and _is_open(Gio, GLib):
            return
        threading.Thread(target=_library, daemon=True).start()
        import gi
        gi.require_version("Gtk", "3.0")
        gi.require_version("Gdk", "3.0")
        gi.require_version("WebKit2", "4.1")
        from gi.repository import Gtk, WebKit2  # noqa: F401  (Gtk sets itself up as it is imported)
        ctx = WebKit2.WebContext.new_ephemeral()
        manager = WebKit2.UserContentManager()
        view = WebKit2.WebView(user_content_manager=manager, web_context=ctx)
        view.evaluate_javascript("0", -1, None, None, None, None)                                  # the page's process
        ctx.get_website_data_manager().fetch(WebKit2.WebsiteDataTypes.COOKIES, None, None, None)   # the network's
        main = GLib.MainContext.default()
        for name in PARTS:
            importlib.import_module(name)
            for _ in range(20):
                if not main.iteration(False):
                    break
        sys.modules["webview.platforms.gtk"].webkit = _Given(WebKit2, ctx, manager, view)
    except Exception:
        pass   # the usual way, then: whatever is really wrong is said there


class _Given:
    """WebKit2 as pywebview's GTK window sees it: the first view it makes, and that view's parts, are the ones above."""
    def __init__(self, real, ctx, manager, view):
        self._real, self._ctx, self._manager, self._view = real, ctx, manager, view
        given = self

        class WebContext:
            get_default = staticmethod(real.WebContext.get_default)
            new_with_website_data_manager = staticmethod(real.WebContext.new_with_website_data_manager)

            @staticmethod
            def new_ephemeral():
                ctx, given._ctx = given._ctx, None
                return ctx or real.WebContext.new_ephemeral()
        self.WebContext = WebContext

    def __getattr__(self, name):
        return getattr(self._real, name)

    def UserContentManager(self):
        manager, self._manager = self._manager, None
        return manager or self._real.UserContentManager()

    def WebView(self, **parts):
        view, self._view = self._view, None
        if view and parts.get("user_content_manager") == view.get_user_content_manager() and parts.get("web_context") == view.get_context():
            return view
        return self._real.WebView(**parts)
