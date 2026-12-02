"""Consistency of a form: objects in the .dfm against the published fields of
the form class, event handlers declared and implemented, object/end balance,
Picture.Data blocks decodable as TPngImage. Usage: checkdfm2.py dfm pas class"""

import re
import sys
import io
from PIL import Image

dfm_name, pas_name, cls_name = sys.argv[1:4]
dfm = open(dfm_name, encoding="ascii").read()
pas = open(pas_name, encoding="ascii").read()
objs = re.findall(r"^\s*object (\w+): (\w+)", dfm, re.M)[1:]
start = pas.index(cls_name + " = class(TForm)")
cls = pas[start : pas.index("  private", start)]
fields = dict(re.findall(r"^\s+(\w+): (T\w+);", cls, re.M))
methods = set(re.findall(r"procedure (\w+)\(Sender: TObject", cls))
ok = True
for n, c in objs:
    if fields.get(n) != c:
        print("MISMATCH", n, c, fields.get(n))
        ok = False
names = [n for n, _ in objs]
if len(names) != len(set(names)):
    print("DUPLICATE NAMES")
    ok = False
for n in fields:
    if n not in dict(objs):
        print("FIELD NOT IN DFM", n)
        ok = False
for ev in set(re.findall(r"^\s*On\w+ = (\w+)", dfm, re.M)):
    if ev not in methods:
        print("MISSING HANDLER", ev)
        ok = False
    if "procedure %s.%s(Sender: TObject" % (cls_name.split()[0], ev) not in pas:
        print("NO IMPL", ev)
        ok = False
depth = 0
for line in dfm.splitlines():
    t = line.strip()
    if t.startswith("object ") or t == "item":
        depth += 1
    elif t in ("end", "end>"):
        depth -= 1
pngs = 0
for blk in re.findall(r"Picture\.Data = \{([0-9A-F\s]+)\}", dfm):
    raw = bytes.fromhex("".join(blk.split()))
    assert raw[0] == 9 and raw[1:10] == b"TPngImage", "bad class prefix"
    Image.open(io.BytesIO(raw[10:])).verify()
    pngs += 1
print(
    "objects",
    len(objs),
    "fields",
    len(fields),
    "pngs",
    pngs,
    "depth",
    depth,
    "OK" if ok and depth == 0 else "FAIL",
)
