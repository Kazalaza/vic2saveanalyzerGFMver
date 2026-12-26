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
The 3D globe.

The page is `globe3d/web/` and is ours to change. What reads the save and feeds
it is a small web server in Java, `globe3d/lib/engine.jar`, taken from The Great
Analyzer (see globe3d/README.txt); `java/GlobeLaunch.java` starts it on one save.

Java is the one thing not carried. An installed one is used; failing that, one
is fetched from Adoptium, once, into the settings folder.
"""

import glob
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
import urllib.request
import zipfile

import settings

HERE = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.abspath(__file__))
NEEDS = 17                     # the oldest Java the engine runs on
FETCHES = 21                   # the one fetched when there is none
ASK = ("https://api.adoptium.net/v3/assets/latest/%d/hotspot"
       "?os=%s&architecture=%s&image_type=jre")
QUIET = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class GlobeError(Exception):
    """Something the person can put right, said in a sentence."""


def _kept():
    """Where a fetched Java lives."""
    return os.path.join(os.path.dirname(settings.ANALYZER), "java")


def _binary():
    return "java.exe" if os.name == "nt" else "java"


def version_of(java):
    """The major version of this Java, or 0 if it does not run."""
    try:
        out = subprocess.run([java, "-version"], capture_output=True,
                             timeout=30, creationflags=QUIET)
    except (OSError, subprocess.SubprocessError):
        return 0
    found = re.search(rb'version "(\d+)', out.stderr + out.stdout)
    return int(found.group(1)) if found else 0


def find_java():
    """A Java new enough, or None: ours first, then whatever is installed."""
    tried = glob.glob(os.path.join(glob.escape(_kept()), "*", "bin", _binary()))
    # macOS archives keep it one level further in.
    tried += glob.glob(os.path.join(glob.escape(_kept()), "*", "Contents",
                                    "Home", "bin", _binary()))
    home = os.environ.get("JAVA_HOME")
    if home:
        tried.append(os.path.join(home, "bin", _binary()))
    on_path = shutil.which("java")
    if on_path:
        tried.append(on_path)
    for java in tried:
        if os.path.isfile(java) and version_of(java) >= NEEDS:
            return java
    return None


def fetch_java(say):
    """
    Download a Java runtime into the settings folder and return its java.

    Checked against the checksum Adoptium publishes beside it, and unpacked
    into a temporary folder first so that a half-done one is never picked up.
    """
    system = {"Windows": "windows", "Darwin": "mac"}.get(platform.system(),
                                                         "linux")
    arch = "aarch64" if platform.machine().lower() in ("arm64", "aarch64") \
        else "x64"
    try:
        with urllib.request.urlopen(ASK % (FETCHES, system, arch),
                                    timeout=30) as reply:
            package = json.load(reply)[0]["binary"]["package"]
        os.makedirs(_kept(), exist_ok=True)
        with tempfile.TemporaryDirectory(dir=_kept()) as work:
            archive = os.path.join(work, "java.download")
            digest, got, shown = hashlib.sha256(), 0, -1
            with urllib.request.urlopen(package["link"], timeout=60) as reply, \
                    open(archive, "wb") as out:
                while True:
                    piece = reply.read(1 << 16)
                    if not piece:
                        break
                    out.write(piece)
                    digest.update(piece)
                    got += len(piece)
                    tenth = got * 10 // max(package.get("size") or got, 1)
                    if tenth != shown:
                        shown = tenth
                        say("  Java: %d MB\n" % (got // 1048576))
            if digest.hexdigest() != package["checksum"]:
                raise GlobeError("The Java download came through damaged. "
                                 "Try again.")
            unpacked = os.path.join(work, "unpacked")
            if package["link"].endswith(".zip"):
                with zipfile.ZipFile(archive) as packed:
                    packed.extractall(unpacked)
            else:
                with tarfile.open(archive) as packed:
                    packed.extractall(unpacked, filter="data")
            for name in os.listdir(unpacked):
                where = os.path.join(_kept(), name)
                shutil.rmtree(where, ignore_errors=True)
                os.replace(os.path.join(unpacked, name), where)
    except GlobeError:
        raise
    except Exception as err:                                  # noqa: BLE001
        raise GlobeError("Could not download Java (%s). Installing Java %d or "
                         "newer from adoptium.net does the same job."
                         % (err, NEEDS))
    java = find_java()
    if not java:
        raise GlobeError("Java downloaded but did not run.")
    return java


# The same three blocks the scanner reads (`read_subjects`): who is whose puppet.
SUBJECT = re.compile(rb'\b(?:vassal|union|substate)\s*=\s*\{\s*first\s*=\s*"([A-Z0-9]{3})"'
                     rb'\s*second\s*=\s*"([A-Z0-9]{3})"')


def write_overlords(save):
    """
    A folder holding what the page needs and the engine does not read: each
    subject's overlord, from the save. None if it could not be written; the
    globe then shows every nation in its own colour.
    """
    try:
        with open(save, "rb") as fh:
            pairs = SUBJECT.findall(fh.read())
        folder = os.path.join(os.path.dirname(settings.ANALYZER), "globe-run")
        os.makedirs(os.path.join(folder, "globe"), exist_ok=True)
        with open(os.path.join(folder, "globe", "overlords.json"), "w",
                  encoding="ascii") as fh:
            json.dump({under.decode(): over.decode() for over, under in pairs}, fh)
        return folder
    except OSError:
        return None


class Globe:
    """One running globe. Starting another stops the one before it."""

    def __init__(self):
        self.process = None

    def stop(self):
        process, self.process = self.process, None
        if process and process.poll() is None:
            process.kill()
            try:
                process.wait(timeout=5)     # let go of our files first
            except subprocess.TimeoutExpired:
                pass

    def start(self, java, save, game, mod, say, ready, failed):
        """
        Serve the globe for `save`. Returns at once; `say` gets what Java
        prints, `ready(url)` the address once it is up, `failed()` is called if
        it ends without ever giving one. All three from another thread.
        """
        self.stop()
        launcher = os.path.join(HERE, "java")
        page = os.path.join(HERE, "globe3d", "web")
        jars = sorted(glob.glob(os.path.join(
            glob.escape(os.path.join(HERE, "globe3d", "lib")), "*.jar")))
        if not (os.path.isfile(os.path.join(launcher, "GlobeLaunch.class"))
                and os.path.isdir(page) and jars):
            raise GlobeError("The globe3d and java folders are not all here "
                             "beside the analyzer.")
        run = write_overlords(save)
        path = [launcher] + ([run] if run else []) + [page] + jars
        command = [java, "-Xmx3g", "-Dfile.encoding=UTF-8",
                   "-Dstdout.encoding=UTF-8", "-cp",
                   os.pathsep.join(path), "GlobeLaunch"]
        try:
            process = subprocess.Popen(
                command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, creationflags=QUIET)
            process.stdin.write(("%s\n%s\n%s\n" % (save, game, mod or ""))
                                .encode("utf-8"))
            process.stdin.flush()     # left open: closing it ends the globe
        except OSError as err:
            raise GlobeError("Could not start Java: %s" % err)
        self.process = process
        threading.Thread(target=self._listen, daemon=True,
                         args=(process, say, ready, failed)).start()

    def _listen(self, process, say, ready, failed):
        # Read to the end: a pipe nobody empties stops the program writing it.
        url = None
        for raw in process.stdout:
            line = raw.decode("utf-8", "replace").rstrip()
            if url is None and line.startswith("GLOBE http"):
                url = line.split(" ", 1)[1]
                ready(url)
            elif line:
                say(line + "\n")
        process.wait()
        if url is None and self.process is process:
            failed()
