"""Writes Roblox's binary model format (.rbxm) from our own .rbxmx text, because Open Cloud doesn't accept .rbxmx.
It only knows the kinds of property that map_kit.py uses. Format: https://dom.rojo.space/binary"""
import base64, struct
import xml.etree.ElementTree as ET
from collections import defaultdict


def _text(raw): return struct.pack("<I", len(raw)) + raw

def _weave(words):
    """First all first bytes of the numbers, then all second bytes, and so on."""
    raw = b"".join(struct.pack(">I", w & 0xFFFFFFFF) for w in words); return b"".join(raw[i::4] for i in range(4))

def _floats(values):
    bits = [struct.unpack(">I", struct.pack(">f", v))[0] for v in values]; return _weave([(b << 1 | b >> 31) for b in bits])

def _refs(values):
    out, last = [], 0
    for v in values: d = v - last; out.append(d << 1 if d >= 0 else (-d << 1) - 1); last = v
    return _weave(out)

def _property(tag, found):
    """found has the XML element of every instance of a class, or None. Gives the type number and the bytes."""
    if tag == "string": return 1, b"".join(_text((e.text or "").encode()) for e in found)
    if tag == "BinaryString": return 1, b"".join(_text(base64.b64decode(e.text or "") if e is not None else b"") for e in found)
    if tag == "bool": return 2, bytes(e.text == "true" for e in found)
    if tag == "float": return 4, _floats([float(e.text) for e in found])
    if tag == "token": return 0x12, _weave([int(e.text) for e in found])
    axis = lambda name: [float(e.find(name).text) for e in found]; place = lambda: b"".join(_floats(axis(a)) for a in "XYZ")
    if tag == "Vector3": return 0x0E, place()
    if tag == "Color3uint8": return 0x1A, b"".join(bytes(int(e.text) >> shift & 255 for e in found) for shift in (16, 8, 0))
    if tag == "CoordinateFrame": return 0x10, b"".join(b"\0" + struct.pack("<9f", *(float(e.find(f"R{i}{j}").text) for i in range(3) for j in range(3))) for e in found) + place()
    raise ValueError("rbxm.py can't write " + tag)

def convert(xml):
    items, parents = [], []
    def walk(node, parent):
        for item in node.findall("Item"): items.append(item); parents.append(parent); walk(item, len(items) - 1)
    walk(ET.fromstring(xml), -1)
    chunk = lambda name, data: name + struct.pack("<III", 0, len(data), 0) + data
    classes = defaultdict(list)
    for i, item in enumerate(items): classes[item.get("class")].append(i)
    out = b"<roblox!\x89\xff\r\n\x1a\n" + struct.pack("<HiiQ", 0, len(classes), len(items), 0); props = b""
    for number, (name, members) in enumerate(classes.items()):
        out += chunk(b"INST", struct.pack("<I", number) + _text(name.encode()) + b"\0" + struct.pack("<I", len(members)) + _refs(members))
        have = [{e.get("name"): e for e in items[i].find("Properties")} for i in members]
        for key, tag in {k: e.tag for h in have for k, e in h.items()}.items():
            kind, data = _property(tag, [h.get(key) for h in have]); props += chunk(b"PROP", struct.pack("<I", number) + _text(key.encode()) + bytes([kind]) + data)
    children_first = list(range(len(items)))[::-1]
    out += props + chunk(b"PRNT", b"\0" + struct.pack("<I", len(items)) + _refs(children_first) + _refs([parents[i] for i in children_first]))
    return out + chunk(b"END\0", b"</roblox>")
