# Victoria 2 campaign analyzer
# Copyright (C) 2026 vic2tools
#
# This program is free software: you can redistribute it and/or modify it under
# the terms of the GNU Affero General Public License as published by the Free
# Software Foundation, either version 3 of the License, or (at your option) any
# later version. It is distributed WITHOUT ANY WARRANTY; without even the
# implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See
# <https://www.gnu.org/licenses/> for the full text, or the LICENSE file beside
# this one.
"""
The report in a window of the program's own, instead of in the browser.

The window is the WebView2 engine that comes with Windows, driven by pywebview.
It runs as a second process (`--view PATH`), because it and the tkinter window
each want the main thread to themselves. Wherever it cannot be had -- not
Windows, pywebview not installed, no WebView2 runtime -- the report opens in the
browser as it always did.
"""

import os
import pathlib
import subprocess
import sys

from keeper import open_with_system

FLAG = "--view"
TITLE = "Victoria 2 campaign report"


def available():
    if sys.platform != "win32":
        return False
    try:
        import importlib.util
        return importlib.util.find_spec("webview") is not None
    except (ImportError, ValueError):
        return False


def open_report(path):
    """Show the report without holding up the caller. Raises OSError."""
    if not available():
        open_with_system(path)
        return
    command = [sys.executable]
    if not getattr(sys, "frozen", False):
        command.append(os.path.abspath(__file__))
    command += [FLAG, os.path.abspath(path)]
    # A packaged one-file program that starts itself has to be told the copy
    # is a fresh program, or it borrows the parent's unpacked files and loses
    # them when the parent is closed.
    env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
    subprocess.Popen(command, env=env)


def show(path):
    """The child process: the window itself. Returns an exit code."""
    try:
        import webview
        if sys.platform == "win32":
            from webview.platforms import winforms
            if winforms.renderer != "edgechromium":
                # pywebview would fall back to Internet Explorer's engine,
                # which cannot draw this report.
                raise RuntimeError("the WebView2 runtime is not installed")
        import settings
        webview.settings["ALLOW_DOWNLOADS"] = True   # the PNG exports
        webview.create_window(TITLE, pathlib.Path(path).resolve().as_uri(),
                              width=1440, height=900, min_size=(900, 600),
                              maximized=True, text_select=True)
        # Not private: the report keeps its own switches between launches.
        held = os.path.join(os.path.dirname(settings.ANALYZER), "window")
        webview.start(private_mode=False, storage_path=held)
    except Exception as err:                          # noqa: BLE001
        print("Could not open the report window: %s" % err, file=sys.stderr)
        open_with_system(path)
    return 0


def main():
    if len(sys.argv) == 3 and sys.argv[1] == FLAG:
        return show(sys.argv[2])
    print("usage: viewer.py --view report.html", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
