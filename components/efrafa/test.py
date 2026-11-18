#!/usr/bin/env python3
# python3 test.py: Efrafa Insight's search, time filters, login and API, with no world.
import base64, datetime, json, os, tempfile, threading, urllib.error, urllib.request
from importlib.machinery import SourceFileLoader
d = tempfile.mkdtemp()
os.environ.update(EFRAFA_LOGS=f'{d}/remote.log.1:{d}/remote.log', EFRAFA_CONF=f'{d}/insight.conf')
i = SourceFileLoader('insight', os.path.join(os.path.dirname(__file__) or '.', 'insight')).load_module()
now = datetime.datetime.now().astimezone().replace(microsecond=0)
t = lambda ago: (now - datetime.timedelta(seconds=ago)).isoformat()
open(f'{d}/remote.log.1', 'w').write(f'{t(90000)} web1 CRON[12]: (root) CMD (run-parts /etc/cron.daily)\n')
open(f'{d}/remote.log', 'w').write(f'{t(600)} db1 postgres[7]: database system is ready to accept connections\n'
                                   f'not a syslog line\n'
                                   f'{t(60)} web1 nginx: GET /shop 200\n'
                                   f'{t(5)} web1 sshd[99]: Accepted publickey for learner\n')
open(f'{d}/insight.conf', 'w').write('EFRAFA_USER=sec\nEFRAFA_PASSWORD=pw\n')

r, more = i.search()
assert [x['tag'] for x in r] == ['sshd', 'nginx', 'postgres', 'CRON'] and not more, r  # both files, newest first
assert r[0] == {'time': now - datetime.timedelta(seconds=5), 'host': 'web1', 'tag': 'sshd', 'message': 'Accepted publickey for learner'}
assert [x['tag'] for x in i.search('CRON daily')[0]] == ['CRON']  # every word, any case
assert [x['tag'] for x in i.search(host='db1')[0]] == ['postgres']
assert [x['tag'] for x in i.search(since=i.when('1h', now))[0]] == ['sshd', 'nginx', 'postgres']
assert [x['tag'] for x in i.search(until=i.when(t(30), now))[0]] == ['nginx', 'postgres', 'CRON']
assert i.when('', now) is None and i.when('soon', now) is None and i.when('2026-01-01T00:00', now).tzinfo
r, more = i.search(limit=2)
assert [x['tag'] for x in r] == ['sshd', 'nginx'] and more  # the newest, and it says there were more
assert list(i.hosts()) == ['db1', 'web1'] and i.hosts()['web1'] == now - datetime.timedelta(seconds=5)

srv = i.ThreadingHTTPServer(('127.0.0.1', 0), i.Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_port}'


def get(path, login='sec:pw'):
    req = urllib.request.Request(url + path, headers={'Authorization': 'Basic ' + base64.b64encode(login.encode()).decode()})
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, ''


assert get('/', 'sec:wrong')[0] == 401
code, body = get('/api/search?q=publickey&host=web1&since=15m')
assert code == 200 and [x['tag'] for x in json.loads(body)['results']] == ['sshd'], body
assert json.loads(get('/api/hosts')[1]) == {'db1': t(600), 'web1': t(5)}
code, body = get('/?q=%3Cscript%3E')
assert code == 200 and 'No events match' in body and '<script>' not in body
code, body = get('/?q=nginx')
assert '<mark>nginx</mark>' in body and '1 event,' in body, body
assert get('/elsewhere')[0] == 404
print('ok')
