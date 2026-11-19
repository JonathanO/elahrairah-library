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
assert get('/alerts')[0] == 404 and 'Alerts' not in get('/')[1]  # alerts are off

# Alerts: rules, firing and resolving, following the log, and the API against a fake host actions server.
r = i.rule({'name': 'nginx errors', 'match': ' nginx emerg ', 'host': 'web1', 'count': '3', 'window': '5m'})
assert r == {'name': 'nginx errors', 'match': 'nginx emerg', 'host': 'web1', 'count': 3, 'window': '5m'}
for bad in ({'name': '', 'match': 'x'}, {'name': 'a', 'match': ''}, {'name': 'a', 'match': 'x', 'count': 0},
            {'name': 'a', 'match': 'x', 'window': '2d'}, {'name': 'a', 'match': 'x', 'host': 'two hosts'}, 'not a dict'):
    try:
        i.rule(bad)
        raise AssertionError(bad)
    except ValueError:
        pass
os.makedirs(f'{d}/alerts.d')
open(f'{d}/alerts.d/disk.rule', 'w').write('# the security team\nname=disk full\nmatch=No space left\ncount=1\nwindow=10m\n')
open(f'{d}/alerts.d/broken.rule', 'w').write('name=broken\n')
open(f'{d}/alerts.d/ignored.txt', 'w').write('name=x\nmatch=y\n')
i.ALERTS_D = f'{d}/alerts.d'
assert i.managed_rules() == [{'name': 'disk full', 'match': 'No space left', 'host': '', 'count': 1, 'window': '10m'}]

w = i.Watch(r)
ev = lambda host, msg: (i.parse(f'{t(0)} {host} nginx[1]: {msg}'), f'{t(0)} {host} nginx[1]: {msg}')
for k in range(2):
    w.feed(*ev('web1', '[emerg] unexpected "}"'), 100 + k)
w.feed(*ev('web2', '[emerg] elsewhere'), 102)  # another host
w.feed(*ev('web1', 'started'), 103)  # doesn't match
assert w.step(104) is None
w.feed(*ev('web1', '[EMERG] again'), 110)  # any case
assert w.step(111).startswith('FIRING nginx errors: 3 matching events from web1 in the last 5m.')
assert w.step(112) is None  # once
assert w.step(401) is None  # two have aged out: below since now
assert w.step(700) is None and w.step(701).startswith('RESOLVED nginx errors')
assert w.step(702) is None
old = [w]
assert i.watches_for([r], old)[0] is w and i.watches_for([dict(r, count=4)], old)[0] is not w  # kept unless changed

log = f'{d}/follow.log'
open(log, 'w').write('old line\n')
f = i.follow(log)
assert next(f) is None  # what's there already isn't news
open(log, 'a').write('new li')
assert next(f) is None  # half a line
open(log, 'a').write('ne\n')
assert next(f) == 'new line\n'
os.rename(log, log + '.1'); open(log, 'w').write('after rotation\n')
assert next(f) == 'after rotation\n' and next(f) is None


class FakeActions(i.BaseHTTPRequestHandler):
    settings, chat = {}, []

    def log_message(self, *a):
        pass

    def reply(self, data, code=200):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.reply(FakeActions.settings if self.headers['Authorization'] == 'Bearer tok' else {}, 200 if self.headers['Authorization'] == 'Bearer tok' else 403)

    def do_PUT(self):
        FakeActions.settings = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.reply({'ok': True})

    def do_POST(self):
        FakeActions.chat.append(json.loads(self.rfile.read(int(self.headers['Content-Length']))))
        self.reply({'ok': True})


fake = i.ThreadingHTTPServer(('127.0.0.1', 0), FakeActions)
threading.Thread(target=fake.serve_forever, daemon=True).start()
open(f'{d}/token', 'w').write('tok\n')
i.ACTIONS, i.TOKEN, i.ALERTS_ON, i.ALERT_STATE = f'http://127.0.0.1:{fake.server_port}', f'{d}/token', f'{d}/alerts.on', f'{d}/alerts.json'
open(i.ALERTS_ON, 'w').close()


def call(method, path, body=None):
    req = urllib.request.Request(url + path, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={'Authorization': 'Basic ' + base64.b64encode(b'sec:pw').decode()})
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


assert call('POST', '/api/alerts', {'name': 'oom', 'match': 'Out of memory', 'count': 1, 'window': '1m'}) == (200, {'ok': True})
assert FakeActions.settings == {'rules': [{'name': 'oom', 'match': 'Out of memory', 'host': '', 'count': 1, 'window': '1m'}]}
assert call('POST', '/api/alerts', {'name': 'disk full', 'match': 'x'})[0] == 400  # a managed rule's name
assert call('POST', '/api/alerts', {'name': 'bad', 'match': 'x', 'window': 'soon'})[0] == 400
code, a = call('GET', '/api/alerts')
assert [(x['name'], x['source']) for x in a['rules']] == [('disk full', 'managed'), ('oom', 'custom')] and a['firing'] == []
code, body = get('/alerts')
assert 'Customer Success Partner' in body and 'Delete' in body and 'Out of memory' in body and '>Alerts<' in get('/')[1]
assert call('DELETE', '/api/alerts/oom') == (200, {'ok': True}) and FakeActions.settings == {'rules': []}
i.TOKEN = f'{d}/no-token'
code, a = call('GET', '/api/alerts')
assert 'unreachable' in a['error'] and [x['name'] for x in a['rules']] == ['disk full']  # managed rules still show
assert call('POST', '/api/alerts', {'name': 'x', 'match': 'y'})[0] == 400
print('ok')
