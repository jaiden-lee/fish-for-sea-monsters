"""Puts the pictures of a layer on one sheet: python contact_sheet.py FOLDER. Saves sheet.jpg in that folder."""
import os, sys
from PIL import Image
d = sys.argv[1]; get = lambda n: Image.open(os.path.join(d, n + ".png")).convert("RGB"); s = Image.new("RGB", (1242, 1080))
for i, n in enumerate(("top", "middle", "bottom")): s.paste(get(n).resize((640, 360)), (0, 360 * i))
s.paste(get("whole").resize((602, 803)), (640, 0)); s.paste(get("phone").resize((602, 277)), (640, 803)); s.save(os.path.join(d, "sheet.jpg"), quality=88)
