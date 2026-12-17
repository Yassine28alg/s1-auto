import sys, os
from PIL import Image, ImageDraw, ImageOps
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
files = []
for root, _, fs in os.walk(src):
    for f in sorted(fs):
        if f.lower().endswith(('.jpg','.jpeg','.png')):
            files.append(os.path.join(root, f))
files.sort()
W, H, COLS, PER = 300, 400, 5, 15
for s in range(0, len(files), PER):
    chunk = files[s:s+PER]
    rows = (len(chunk)+COLS-1)//COLS
    sheet = Image.new('RGB', (COLS*W, rows*(H+20)), 'white')
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(chunk):
        im = ImageOps.exif_transpose(Image.open(f)).convert('RGB'); im.thumbnail((W, H))
        x, y = (i%COLS)*W, (i//COLS)*(H+20)
        sheet.paste(im, (x, y+20)); d.text((x+3, y+3), f"{s+i}", fill='red')
    sheet.save(os.path.join(out, f"sheet_{s//PER:02d}.jpg"), quality=70)
with open(os.path.join(out, 'index.txt'), 'w', encoding='utf-8') as fh:
    for i, f in enumerate(files): fh.write(f"{i}\t{os.path.relpath(f, src)}\n")
print(len(files))
