"""Replace the 3 strip-blurred photos with the originals (no faces visible in them). New path busts the CDN cache."""
import io, json, sys, urllib.request, urllib.parse
from PIL import Image, ImageOps
ROOT = sys.argv[1]
FILES = ['Statistics and Probability/Solving sequences/photo_2026-12-17_21-46-21.jpg',
         'electronic/exam + solving/photo_25_2026-12-17_21-47-02.jpg',
         'ov/Solving sequences/CHAPTER 05/photo_2026-12-17_16-47-55.jpg']
keys = {k['name']: k['api_key'] for k in json.load(open('keys.json')) if k['type'] == 'legacy'}
SVC = keys['service_role']; URL = 'https://dzutrykdmssofyoumgsq.supabase.co'
H = {'apikey': SVC, 'Authorization': 'Bearer ' + SVC}
def req(m, p, data=None, h=None):
    r = urllib.request.Request(URL + p, data=data, method=m, headers={**H, **(h or {})})
    with urllib.request.urlopen(r, timeout=120) as x: return x.read()
def jpeg(im, q):
    b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True); return b.getvalue()
for f in FILES:
    name = f.rsplit('/', 1)[1]
    n = json.loads(req('GET', '/rest/v1/nodes?select=id,storage_path&kind=eq.file&name=eq.' + urllib.parse.quote(name)))
    assert len(n) == 1, f; n = n[0]
    old = n['storage_path']; new = old[:-4] + '_v2.jpg'
    im = ImageOps.exif_transpose(Image.open(ROOT + '/' + f)).convert('RGB')
    big = im.copy(); big.thumbnail((2400, 2400)); data = jpeg(big, 85)
    th = im.copy(); th.thumbnail((480, 480))
    for path, d in ((new, data), (new + '__t.jpg', jpeg(th, 75))):
        req('POST', '/storage/v1/object/s1auto/' + urllib.parse.quote(path), d, {'Content-Type': 'image/jpeg', 'x-upsert': 'true'})
    req('PATCH', '/rest/v1/nodes?id=eq.' + n['id'], json.dumps({'storage_path': new, 'size': len(data)}).encode(),
        {'Content-Type': 'application/json', 'Prefer': 'return=minimal'})
    req('DELETE', '/storage/v1/object/s1auto', json.dumps({'prefixes': [old, old + '__t.jpg']}).encode(), {'Content-Type': 'application/json'})
    print('ok', new)
