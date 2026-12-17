import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from order_key import order_key
from PIL import Image, ImageDraw, ImageOps
src, out = sys.argv[1], sys.argv[2]
fs = sorted([f for f in os.listdir(src) if f.lower().endswith('.jpg')], key=order_key)
W, H, COLS = 360, 480, 6
rows = (len(fs)+COLS-1)//COLS
sheet = Image.new('RGB', (COLS*W, rows*(H+24)), 'white'); d = ImageDraw.Draw(sheet)
for i, f in enumerate(fs):
    im = ImageOps.exif_transpose(Image.open(os.path.join(src, f))).convert('RGB'); im.thumbnail((W, H))
    x, y = (i%COLS)*W, (i//COLS)*(H+24); sheet.paste(im, (x, y+24)); d.text((x+3, y+3), f"{i+1}", fill='red')
sheet.save(out, quality=80); print('\n'.join(f"{i+1} {f}" for i, f in enumerate(fs)))
