"""Puts the pictures of a layer on one sheet: python contact_sheet.py FOLDER CoralReef. Saves CoralReef_sheet.jpg in that folder."""
import os, sys
from PIL import Image
d, key = sys.argv[1:3]; get = lambda n: Image.open(os.path.join(d, f"{key}_{n}.png")).convert("RGB"); s = Image.new("RGB", (1242, 1080))
for i, n in enumerate(("top", "middle", "bottom")): s.paste(get(n).resize((640, 360)), (0, 360 * i))
s.paste(get("whole").resize((602, 803)), (640, 0)); s.paste(get("phone").resize((602, 277)), (640, 803)); both = Image.new("RGB", (1242, 1330)); both.paste(s, (0, 0))
for i, n in enumerate(("front", "left", "right")): both.paste(get(n).resize((414, 233)), (414 * i, 1090))      # the other sides
both = both.crop((0, 0, 1242, 1090 + 233)); both.paste((20, 24, 58), (0, 1080, 1242, 1090)); both.save(os.path.join(d, key + "_sheet.jpg"), quality=88)
