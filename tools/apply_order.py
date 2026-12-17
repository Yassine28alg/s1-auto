"""Set `position` of files in each folder: Telegram export order (batch time, then N), plus content fixes."""
import json, os, sys, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from order_key import order_key
keys = {k['name']: k['api_key'] for k in json.load(open('keys.json')) if k['type'] == 'legacy'}
SVC = keys['service_role']; URL = 'https://dzutrykdmssofyoumgsq.supabase.co'
H = {'apikey': SVC, 'Authorization': 'Bearer ' + SVC, 'Content-Type': 'application/json'}
def req(m, p, body=None):
    r = urllib.request.Request(URL + p, data=json.dumps(body).encode() if body is not None else None, method=m, headers={**H, 'Prefer': 'return=minimal'})
    with urllib.request.urlopen(r) as x: return json.loads(x.read() or b'null')

# Content fixes: 1-based indexes in Telegram order -> wanted order.
FIXES = {
    # exam folder: each exam followed by its corrigé, EE240 textbook problems grouped after the exams
    'electronic/exam + solving': [1,2,3,4,5,6, 8,9, 12,13,14,15,16,17,18, 19,20,21,22,23,24, 7,10,11, 25],
    # board photo without the final answer comes before the one with it
    'electrotechnique/Solving sequences': list(range(1,17)) + [18, 17],
}
nodes = req('GET', '/rest/v1/nodes?select=id,parent_id,name,kind&limit=5000')
by_id = {n['id']: n for n in nodes}
def path(n):
    p = []
    while n: p.insert(0, n['name']); n = by_id.get(n['parent_id'])
    return '/'.join(p)
folders = {}
for n in nodes:
    if n['kind'] == 'file':
        parent = by_id.get(n['parent_id'])
        folders.setdefault(path(parent) if parent else '', []).append(n)
for fpath, files in folders.items():
    files.sort(key=lambda n: order_key(n['name']))
    fix = FIXES.get(fpath)
    if fix:
        assert sorted(fix) == list(range(1, len(files) + 1)), fpath
        files = [files[i - 1] for i in fix]
    for pos, n in enumerate(files, 1):
        req('PATCH', '/rest/v1/nodes?id=eq.' + n['id'], {'position': pos})
    print(fpath.encode('ascii', 'replace').decode(), len(files), 'fixed' if fix else '')
