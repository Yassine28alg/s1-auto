"""Register this computer's current public IP as an admin IP (run on the admin's PC)."""
import json, urllib.request
keys = {k['name']: k['api_key'] for k in json.load(open('keys.json')) if k['type'] == 'legacy'}
URL = 'https://dzutrykdmssofyoumgsq.supabase.co'
def call(key, path, body, prefer=None):
    h = {'apikey': key, 'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'}
    if prefer: h['Prefer'] = prefer
    r = urllib.request.Request(URL + path, data=json.dumps(body).encode(), method='POST', headers=h)
    with urllib.request.urlopen(r) as x: return x.read()
ip = json.loads(call(keys['anon'], '/rest/v1/rpc/client_ip', {}))
call(keys['service_role'], '/rest/v1/admin_ips', {'ip': ip, 'note': 'admin PC'}, 'resolution=ignore-duplicates,return=minimal')
print('registered current IP')
