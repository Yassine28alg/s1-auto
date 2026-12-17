import json, urllib.request, urllib.parse
keys = {k['name']: k['api_key'] for k in json.load(open('keys.json')) if k['type'] == 'legacy'}
SVC = keys['service_role']; URL = 'https://dzutrykdmssofyoumgsq.supabase.co'
H = {'apikey': SVC, 'Authorization': 'Bearer ' + SVC, 'Content-Type': 'application/json'}
def req(m, p, body=None):
    r = urllib.request.Request(URL + p, data=json.dumps(body).encode() if body is not None else None, method=m, headers=H)
    with urllib.request.urlopen(r) as x: return json.loads(x.read() or b'null')
rows = req('GET', '/rest/v1/nodes?select=id,storage_path,name&storage_path=like.u/*')
folders = req('GET', '/rest/v1/nodes?select=id&name=eq.' + urllib.parse.quote('TEST-سري'))
paths = [p for r in rows for p in (r['storage_path'], r['storage_path'] + '__t.jpg')]
if paths: req('DELETE', '/storage/v1/object/s1auto', {'prefixes': paths})
for f in folders: req('DELETE', '/rest/v1/nodes?id=eq.' + f['id'])
print('removed', len(rows), 'files,', len(folders), 'folders;', [r['name'] for r in rows])
