"""Puts the pictures of a layer on one sheet: python contact_sheet.py FOLDER. Saves sheet.jpg in that folder."""
import os, sys
from PIL import Image
d = sys.argv[1]; get = lambda n: Image.open(os.path.join(d, n + ".png")).convert("RGB"); s = Image.new("RGB", (1560, 1080))
for i, n in enumerate(("top", "middle", "bottom")): s.paste(get(n).resize((640, 360)), (0, 360 * i))
s.paste(get("whole").resize((560, 747)), (640, 0)); s.paste(get("phone").resize((724, 333)), (640, 747)); s.crop((0, 0, 1364, 1080)).save(os.path.join(d, "sheet.jpg"), quality=88)
