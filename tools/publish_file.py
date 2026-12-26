"""Publish one local file into a folder of the site (service key, local only). Usage: publish_file.py <file> <folder path like math/sequences> <display name>"""
import json, sys, uuid, urllib.parse, urllib.request
src, folder, name = sys.argv[1:4]
keys = {k['name']: k['api_key'] for k in json.load(open('keys.json')) if k['type'] == 'legacy'}
SVC = keys['service_role']; URL = 'https://dzutrykdmssofyoumgsq.supabase.co'
H = {'apikey': SVC, 'Authorization': 'Bearer ' + SVC}
def req(m, p, data=None, h=None):
    r = urllib.request.Request(URL + p, data=data, method=m, headers={**H, **(h or {})})
    with urllib.request.urlopen(r, timeout=120) as x: return x.read()
nodes = json.loads(req('GET', '/rest/v1/nodes?select=id,parent_id,name,kind,position&limit=5000'))
pid = None
for part in folder.split('/'):
    m = [n for n in nodes if n['parent_id'] == pid and n['name'] == part and n['kind'] == 'folder']
    assert len(m) == 1, part; pid = m[0]['id']
assert not [n for n in nodes if n['parent_id'] == pid and n['name'] == name], 'already published'
pos = max([n['position'] or 0 for n in nodes if n['parent_id'] == pid and n['kind'] == 'file'] + [0]) + 1
data = open(src, 'rb').read(); nid = str(uuid.uuid4()); path = f'p/{nid}/summary.pdf'
req('POST', '/storage/v1/object/s1auto/' + urllib.parse.quote(path), data, {'Content-Type': 'application/pdf', 'x-upsert': 'true'})
req('POST', '/rest/v1/nodes', json.dumps({'id': nid, 'parent_id': pid, 'name': name, 'kind': 'file', 'storage_path': path,
    'mime': 'application/pdf', 'size': len(data), 'status': 'published', 'position': pos}).encode(),
    {'Content-Type': 'application/json', 'Prefer': 'return=minimal'})
print('published', URL + '/storage/v1/object/public/s1auto/' + path)
