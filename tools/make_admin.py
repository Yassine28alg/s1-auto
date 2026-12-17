import json, secrets, urllib.request, sys
keys = {k['name']+'/'+k['type']: k['api_key'] for k in json.load(open('keys.json'))}
svc = keys['service_role/legacy']; url = 'https://dzutrykdmssofyoumgsq.supabase.co'
email = sys.argv[1]; pw = secrets.token_urlsafe(12)
def call(method, path, body):
    req = urllib.request.Request(url+path, data=json.dumps(body).encode(), method=method,
        headers={'apikey': svc, 'Authorization': 'Bearer '+svc, 'Content-Type': 'application/json', 'Prefer': 'return=minimal'})
    with urllib.request.urlopen(req) as r: return r.read()
u = json.loads(call('POST', '/auth/v1/admin/users', {'email': email, 'password': pw, 'email_confirm': True}))
call('POST', '/rest/v1/admins', {'user_id': u['id']})
with open('.env.local', 'a') as f: f.write(f"ADMIN_EMAIL={email}\nADMIN_PASSWORD={pw}\n")
print('admin created', u['id'])
