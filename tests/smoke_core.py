"""
A quick check of Atlas's file work on the system it runs on: python tests/smoke_core.py
Makes a small folder in the temp folder, sends it the page's requests (list, search, copy, zip, delete...)
and checks the answers. Prints what each system-specific request gave, for reading in a CI log.
"""

import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import atlas_core as core  # noqa: E402

failures = []


def run(op, **a):
    return core.run(op, a, core.State())


def run_events(op, **a):
    st = core.State()
    r = core.run(op, a, st)
    evs = []
    while not st.events.empty():
        evs.append(st.events.get())
    return r, evs


def check(what, ok, got=None):
    print(("ok    " if ok else "FAIL  ") + what + ("" if ok else "  ->  " + json.dumps(got, default=str)[:400]))
    if not ok:
        failures.append(what)


def show(what, fn):
    try:
        r = fn()
        print("info  " + what + ": " + json.dumps(r, default=str)[:600])
    except Exception as e:
        print("info  " + what + " raised: " + str(e)[:300])


# on Linux not in /tmp: GIO won't move things from a RAM disk to the Trash
box = tempfile.mkdtemp(prefix="atlas-smoke-", dir=None if sys.platform == "win32" else os.path.expanduser("~/.cache"))
try:
    a, b = os.path.join(box, "a"), os.path.join(box, "b")
    os.makedirs(os.path.join(a, "sub", "deep"))
    os.makedirs(b)
    for rel, text in (("one.txt", "hello"), ("sub/two.md", "# hi\n"), ("sub/deep/three.txt", "x" * 1000)):
        with open(os.path.join(a, *rel.split("/")), "w", newline="") as f:   # the same bytes on Windows
            f.write(text)

    r = run("list", path=a)
    check("list a folder", sorted(e["n"] for e in r.get("entries", [])) == ["one.txt", "sub"], r)
    check("its parent", r.get("parent") == box, r)
    top = os.path.splitdrive(box)[0] + os.sep
    r = run("list", path=top)
    check("the top of the drive has no parent", r.get("parent") == "" and not r.get("error"), r)
    r = run("list", path="relative")
    check("a path that isn't full is refused", bool(r.get("error")), r)

    r = run("search", root=a, query="two", options={})
    check("search", r.get("found") == 1, r)
    import atlas_find
    found = {}
    for label, use_rg in (("ripgrep", True), ("Python", False)):
        if label == "ripgrep" and not atlas_find.rg_path():
            continue
        keep = atlas_find.rg_path
        if not use_rg:
            atlas_find.rg_path = lambda: None
        try:
            r, evs = run_events("search", root=a, query="HELLO", options={"content": True})
        finally:
            atlas_find.rg_path = keep
        items = [e for ev in evs for e in ev.get("items", [])]
        found[label] = sorted(os.path.basename(e["p"]) for e in items)
        check("search inside files (%s)" % label, found[label] == ["one.txt"] and items[0].get("hit") == "hello" and items[0].get("ln") == 1, items)
    r, evs = run_events("search", root=a, query="# hi", options={"content": True, "ext": "md"})
    check("search inside files, with an extension", [os.path.basename(e["p"]) for ev in evs for e in ev.get("items", [])] == ["two.md"], evs)

    for n in ("dup1.bin", os.path.join("sub", "dup2.bin")):
        with open(os.path.join(a, n), "wb") as f:
            f.write(b"same" * 50000)
    with open(os.path.join(a, "near.bin"), "wb") as f:
        f.write(b"same" * 49999 + b"diff")
    r = run("dupes", root=a, options={})
    g = r.get("groups") or []
    check("duplicate files", len(g) == 1 and sorted(os.path.basename(x["p"]) for x in g[0]["files"]) == ["dup1.bin", "dup2.bin"] and r.get("wasted") == 200000, r)
    for n in ("dup1.bin", os.path.join("sub", "dup2.bin"), "near.bin"):
        os.unlink(os.path.join(a, n))

    r = run("recent")
    check("recent files", isinstance(r.get("items"), list), r)
    show("recent files", lambda: [e["n"] for e in r["items"][:5]])

    import struct
    import zlib
    png = os.path.join(a, "pic.png")
    with open(png, "wb") as f:   # a 3 x 2 picture
        ihdr = struct.pack(">IIBBBBB", 3, 2, 8, 2, 0, 0, 0)
        f.write(b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + ihdr + struct.pack(">I", zlib.crc32(b"IHDR" + ihdr)))
    r = run("media", path=png)
    check("a picture's size", ["Picture", "3 \u00D7 2"] in r.get("rows", []), r)
    os.unlink(png)

    r = run("sizes", paths=[a])
    check("folder size", r["sizes"][0]["bytes"] == 1010 and r["sizes"][0]["files"] == 3, r)

    r = run("mkdir", dir=b, name="new")
    check("new folder", r.get("name") == "new" and os.path.isdir(os.path.join(b, "new")), r)
    r = run("mkdir", dir=b, name="new")
    check("a taken name gets a free one", r.get("name") == "new (2)", r)
    r = run("mkdir", dir=b, name="a/b")
    check("a name with / is refused", bool(r.get("error")), r)
    if sys.platform == "win32":
        r = run("mkdir", dir=b, name="CON")
        check("a name Windows keeps is refused", bool(r.get("error")), r)
        r = run("mkdir", dir=b, name="what?")
        check("a name with ? is refused", bool(r.get("error")), r)

    r = run("copy", sources=[a], dest=b, move=False, policy="keep")
    check("copy a folder", r.get("filesDone") == 3 and not r.get("problems"), r)
    r = run("copy", sources=[os.path.join(b, "a")], dest=box, move=True, policy="keep")
    check("move it where a folder of that name is", not r.get("problems") and os.path.isdir(os.path.join(box, "a (2)")), r)
    # a folder moved onto one of the same name: what is skipped keeps its original, the rest goes
    def put(text, *parts):
        p = os.path.join(box, *parts)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", newline="") as f:
            f.write(text)
        return p

    def read(p):
        try:
            with open(p) as f:
                return f.read()
        except OSError:
            return None
    mine, new = put("mine", "m", "d", "in", "same.txt"), put("new", "m", "d", "gone", "new.txt")
    theirs = put("theirs", "n", "d", "in", "same.txt")
    r = run("copy", sources=[os.path.join(box, "m", "d")], dest=os.path.join(box, "n"), move=True, policy="skip")
    got = [read(mine), read(theirs), read(new), read(os.path.join(box, "n", "d", "gone", "new.txt")), os.path.isdir(os.path.dirname(new))]
    check("a move with Skip keeps the originals it skipped", not r.get("problems") and got == ["mine", "theirs", None, "new", False], [r, got])
    r = run("copy", sources=[os.path.join(box, "m", "d")], dest=os.path.join(box, "n"), move=True, policy="replace")
    got = [read(theirs), os.path.exists(os.path.join(box, "m", "d"))]
    check("a move with Replace takes them all", not r.get("problems") and got == ["mine", False], [r, got])
    r = run("rename", items=[{"path": os.path.join(box, "a (2)"), "name": "c"}])
    check("rename", r.get("done") == 1 and os.path.isdir(os.path.join(box, "c")), r)

    r = run("hash", path=os.path.join(a, "one.txt"))
    check("hash", r.get("sha256", "").startswith("2CF24DBA"), r)
    r = run("compare", left=a, right=os.path.join(box, "c"))
    check("compare two copies", r["counts"]["same"] == 3 and not r["items"], r)

    r = run("zip", paths=[os.path.join(a, "sub")], dir=box, name="s.zip")
    check("make a zip", r.get("files") == 2, r)
    z = os.path.join(box, "s.zip")
    r = run("list", path=os.path.join(z, "sub"))
    check("look inside it", sorted(e["n"] for e in r.get("entries", [])) == ["deep", "two.md"], r)
    r = run("unzip", zip=z, dest="", entries=None, inner="")
    check("extract it", r.get("files") == 2 and not r.get("problems"), r)
    r = run("readtext", path=os.path.join(a, "sub", "two.md"))
    check("read a text file", r.get("text") == "# hi\n", r)
    r = run("details", path=os.path.join(a, "one.txt"))
    check("details", r.get("s") == 5, r)
    print("info  owner: " + repr(r.get("owner")) + ", attributes: " + repr(r.get("attributes")))

    r = run("drives")
    check("drives", len(r.get("drives", [])) > 0 and len(r.get("places", [])) > 0, r)
    print("info  drives: " + ", ".join("%s (%s, %s)" % (d["path"], d["type"], d.get("label")) for d in r["drives"]))
    print("info  places: " + ", ".join(p["name"] for p in r["places"]))
    r = run("recyclable", path=box)
    print("info  recyclable: " + json.dumps(r))

    gone = os.path.join(box, "c", "one.txt")
    r = run("delete", paths=[gone], permanent=False)
    check("delete to the bin", r.get("removed") == 1 and not os.path.exists(gone), r)
    if r.get("trashed"):
        run("restore", paths=[t["to"] for t in r["trashed"]])   # out of the Trash again, so it isn't left there
        run("delete", paths=[gone], permanent=True)
    r = run("delete", paths=[os.path.join(box, "c")], permanent=True)
    check("delete for good", r.get("removed") == 1 and not os.path.exists(os.path.join(box, "c")), r)

    if sys.platform == "darwin":
        r = run("list", path="/Applications")
        apps = [e for e in r.get("entries", []) if e["n"].endswith(".app")]
        check("apps are listed as apps, not folders", apps and not any(e["d"] for e in apps), r.get("entries", [])[:5])
        calc = "/System/Applications/Calculator.app"
        counted = core.system._count(calc)
        print("info  Calculator.app: Spotlight says %s, counted %d" % (core.system.spotlight_sizes([calc]).get(calc), counted))
        r = run("list", path="/System/Applications")
        shown = next((e["s"] for e in r.get("entries", []) if e["n"] == "Calculator.app"), 0)
        check("an app's size is everything in it", counted > 1000000 and abs(shown - counted) <= counted // 20, {"shown": shown, "counted": counted})

    # cloud folders the services' apps have made are found, and a file still in the cloud is marked
    class Marks:
        st_file_attributes = 0x400000   # Windows: recall on data access
        st_flags = 0x40000000           # macOS: dataless
    if sys.platform == "darwin":
        # in a pretend home: never the real folders of whoever runs this
        real_home = os.environ["HOME"]
        os.environ["HOME"] = os.path.join(box, "pretend-home")
        spot = os.path.expanduser("~/Library/CloudStorage")
        made = [os.path.join(spot, "OneDrive-Personal"), os.path.join(spot, "GoogleDrive-someone@example.com", "My Drive"), os.path.join(spot, "Dropbox")]
        for m in made:
            os.makedirs(m, exist_ok=True)
        got = {c["label"]: c["path"] for c in run("drives").get("clouds", [])}
        check("OneDrive, Google Drive and Dropbox are found", got.get("OneDrive") == made[0] and got.get("Google Drive") == made[1] and got.get("Dropbox") == made[2], got)
        os.environ["HOME"] = real_home
    if sys.platform == "win32":
        od = os.path.join(box, "OneDrive")
        os.makedirs(od)
        os.environ["OneDrive"] = od
        got = run("drives").get("clouds", [])
        check("OneDrive is found", any(c["service"] == "onedrive" and c["path"] == od for c in got), got)
    if sys.platform == "darwin":
        import errno
        kept = core.system.kept_private("/Volumes/Backups", PermissionError(errno.EPERM, "Operation not permitted"))
        check("a folder macOS keeps private says how to open it", bool(kept and kept.get("fullDisk")), kept)
        check("a locked folder is just a locked folder", core.system.kept_private("/x", PermissionError(errno.EACCES, "Permission denied")) is None)
    if sys.platform in ("darwin", "win32"):
        check("an online-only file is marked", core.system.online_only("x", Marks) is True)
        check("a file on this computer isn't", core.system.online_only("x", os.stat(__file__)) is False, os.stat(__file__))
    if sys.platform != "win32":
        one = os.path.join(a, "one.txt")
        r = run("mklink", paths=[one], dir=a)
        made = (r.get("made") or [{}])[0]
        check("a link is made beside the file", made.get("name") == "Link to one.txt" and os.readlink(made.get("path", "")) == "one.txt", r)
        r2 = run("mklink", paths=[one], dir=a)
        check("a second link gets a free name", (r2.get("made") or [{}])[0].get("name") == "Link to one (2).txt", r2)
        e = [x for x in run("list", path=a)["entries"] if x["n"] == "Link to one.txt"]
        check("the link is listed as a link", bool(e) and "l" in e[0]["a"], e)
        run("chperm", paths=[one], on=0o111, off=0, group="", recursive=False)
        e = [x for x in run("list", path=a)["entries"] if x["n"] == "one.txt"]
        check("a runnable file is marked x", bool(e) and "x" in e[0]["a"], e)
        run("chperm", paths=[one], on=0, off=0o111, group="", recursive=False)
        e = [x for x in run("list", path=a)["entries"] if x["n"] == "one.txt"]
        check("and unmarked again", bool(e) and "x" not in e[0]["a"], e)
        for x in (made.get("path"), (r2.get("made") or [{}])[0].get("path")):
            if x:
                os.unlink(x)
    if sys.platform.startswith("linux"):
        check("a phone's name is readable", core.system.device_label("SAMSUNG_SAMSUNG_Android_R58M12ABCDE") == "SAMSUNG Android")
        check("the drive list has its clouds", isinstance(run("drives").get("clouds"), list))

    if sys.platform == "win32":
        r = run("list", path=top[:2])
        check("C: is read as C:\\", r.get("path", "").endswith(":\\") and not r.get("error"), r)
        r = run("list", path="%NOSUCHNAME%\\x")
        check("an unknown %NAME% says so", "no setting" in r.get("error", ""), r)
        show("letters (AtlasCore.ps1)", lambda: run("letters"))
        show("access (AtlasCore.ps1)", lambda: {k: v for k, v in run("access", path=box).items() if k != "entries"})
        with open(os.path.join(a, "one.txt")) as held:
            show("inuse (AtlasCore.ps1)", lambda: run("inuse", paths=[os.path.join(a, "one.txt")]))
        show("shares of \\\\localhost (AtlasCore.ps1)", lambda: run("list", path="\\\\localhost"))
finally:
    shutil.rmtree(box, ignore_errors=True)

print()
print("%d failed" % len(failures) if failures else "all passed")
sys.exit(1 if failures else 0)
