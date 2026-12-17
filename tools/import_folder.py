"""Import the local 's1 auto' folder into the site as published content (service key, local only)."""
import io, json, urllib.error, os, sys, uuid, urllib.request, urllib.parse
from PIL import Image, ImageOps, ImageFilter

ROOT = sys.argv[1]
BLUR_BOTTOM = {  # photos where classmates appear from behind: blur the bottom strip
    'Statistics and Probability/Solving sequences/photo_2026-12-17_21-46-21.jpg': 0.30,
    'electronic/exam + solving/photo_25_2026-12-17_21-47-02.jpg': 0.30,
    'ov/Solving sequences/CHAPTER 05/photo_2026-12-17_16-47-55.jpg': 0.40,
}
keys = {k['name']: k['api_key'] for k in json.load(open('keys.json')) if k['type'] == 'legacy'}
SVC = keys['service_role']; URL = 'https://dzutrykdmssofyoumgsq.supabase.co'
H = {'apikey': SVC, 'Authorization': 'Bearer ' + SVC}

def req(method, path, data=None, headers=None):
    import time
    for attempt in range(5):
        try:
            r = urllib.request.Request(URL + path, data=data, method=method, headers={**H, **(headers or {})})
            with urllib.request.urlopen(r, timeout=120) as resp: return resp.read()
        except urllib.error.HTTPError as e:
            if e.code < 500 or attempt == 4: raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == 4: raise
        time.sleep(3 * (attempt + 1))

def insert(row):
    req('POST', '/rest/v1/nodes', json.dumps(row).encode(), {'Content-Type': 'application/json', 'Prefer': 'return=minimal'})

def upload(path, data, mime):
    req('POST', '/storage/v1/object/s1auto/' + urllib.parse.quote(path), data, {'Content-Type': mime, 'x-upsert': 'true'})

def jpeg(im, q):
    b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True); return b.getvalue()

existing = json.loads(req('GET', '/rest/v1/nodes?select=id,parent_id,name,kind'))
by_key = {(n['parent_id'], n['name'], n['kind']): n['id'] for n in existing}

def folder_id(parent, name):
    k = (parent, name, 'folder')
    if k not in by_key:
        nid = str(uuid.uuid4())
        insert({'id': nid, 'parent_id': parent, 'name': name, 'kind': 'folder', 'status': 'published'})
        by_key[k] = nid
    return by_key[k]

count = 0
for dirpath, dirs, files in os.walk(ROOT):
    dirs.sort()
    rel = os.path.relpath(dirpath, ROOT).replace('\\', '/')
    parent = None
    if rel != '.':
        for part in rel.split('/'):
            parent = folder_id(parent, part)
    for f in sorted(files):
        if f.lower() == 'desktop.ini' or (parent, f, 'file') in by_key:
            continue
        full = os.path.join(dirpath, f); relf = (rel + '/' + f) if rel != '.' else f
        ext = f.rsplit('.', 1)[-1].lower()
        nid = str(uuid.uuid4())
        safe = ''.join(c if c.isalnum() and c.isascii() or c in '-_' else '_' for c in f.rsplit('.', 1)[0])[:60]
        if ext in ('jpg', 'jpeg', 'png'):
            im = ImageOps.exif_transpose(Image.open(full)).convert('RGB')
            if relf in BLUR_BOTTOM:
                w, h = im.size; y = int(h * (1 - BLUR_BOTTOM[relf]))
                im.paste(im.crop((0, y, w, h)).filter(ImageFilter.GaussianBlur(28)), (0, y))
            big = im.copy(); big.thumbnail((2400, 2400)); data = jpeg(big, 85)
            th = im.copy(); th.thumbnail((480, 480)); tdata = jpeg(th, 75)
            path = f'p/{nid}/{safe}.jpg'; mime = 'image/jpeg'
            upload(path, data, mime); upload(path + '__t.jpg', tdata, 'image/jpeg')
        else:
            mimes = {'pdf': 'application/pdf', 'py': 'text/plain', 'txt': 'text/plain'}
            mime = mimes.get(ext)
            if not mime: print('skip', relf); continue
            data = open(full, 'rb').read(); path = f'p/{nid}/{safe}.{ext}'; upload(path, data, mime)
        insert({'id': nid, 'parent_id': parent, 'name': f, 'kind': 'file', 'storage_path': path,
                'mime': mime, 'size': len(data), 'status': 'published'})
        by_key[(parent, f, 'file')] = nid
        count += 1
        if count % 20 == 0: print(count, flush=True)
print('done', count)
