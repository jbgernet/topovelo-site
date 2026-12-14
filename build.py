"""Assemble le site Topo : src/ -> dist/. Usage : python3 build.py"""
import json, re, shutil, pathlib, sys
PREVIEW = "--preview" in sys.argv
ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src"
DIST = ROOT / ("preview" if PREVIEW else "dist")
cfg = json.loads((ROOT / "config.json").read_text())
parts = {p.stem.upper(): p.read_text() for p in (SRC / "_partials").glob("*.html")}
if DIST.exists(): shutil.rmtree(DIST)
for f in SRC.rglob("*"):
    rel = f.relative_to(SRC)
    if rel.parts[0].startswith("_") or f.is_dir(): continue
    out = DIST / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    if f.suffix == ".html":
        txt = f.read_text()
        for _ in range(3):
            txt = re.sub(r"\{\{> (\w+)\}\}", lambda m: parts[m.group(1).upper()], txt)
        txt = re.sub(r"\{\{(\w+)\}\}", lambda m: cfg.get(m.group(1), m.group(0)), txt)
        if PREVIEW:
            up = "../" * (len(rel.parts) - 1)
            def fix(m):
                attr, path = m.group(1), m.group(2)
                path, _, frag = path.partition("#")
                if path.endswith("/") or path == "": path += "index.html"
                return f'{attr}="{up}{path.lstrip("/")}' + (f"#{frag}" if frag else "") + '"'
            txt = re.sub(r'(href|src)="/(?!/)([^"]*)"', fix, txt)
        elif cfg.get("BASE_PATH"):
            txt = re.sub(r'(href|src|action)="/(?!/)', lambda m: f'{m.group(1)}="{cfg["BASE_PATH"]}/', txt)
        out.write_text(txt)
    else:
        shutil.copy2(f, out)
print("ok", sum(1 for _ in DIST.rglob("*.html")), "pages")
