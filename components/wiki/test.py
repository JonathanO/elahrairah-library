#!/usr/bin/env python3
# python3 test.py (needs python3-markdown): rendering, link rewriting and search, with no world.
import os, re, tempfile
from importlib.machinery import SourceFileLoader
d, etc = tempfile.mkdtemp(), tempfile.mkdtemp()
os.environ.update(WIKI_DIR=d, WIKI_ETC=etc)
w = SourceFileLoader('wiki', os.path.join(os.path.dirname(__file__) or '.', 'wiki')).load_module()
os.makedirs(f'{d}/team')
open(f'{d}/web.md', 'w').write('# Web servers\n\nnginx on web1. See [power](team/power.md) and [db](/srv/wiki/db.md). R&D.\n')
open(f'{d}/team/power.md', 'w').write('The PDU: <http://pdu1/>, <http://pdu1.incus:80/outlets?x=1>, [nginx](../web.md#top), '
                                       '[elsewhere](http://db1:8080/).\n')
open(f'{etc}/links', 'w').write('pdu1 80 7101\n')

assert w.pages() == {'web': f'{d}/web.md', 'team/power': f'{d}/team/power.md'}
assert w.title('web', open(f'{d}/web.md').read()) == 'Web servers' and w.title('team/power', '') == 'Power'
assert w.outside('localhost:7100') and w.outside('127.0.0.1') and not w.outside('wiki') and not w.outside(None)

web = w.render('web', open(f'{d}/web.md').read(), False)
assert 'href="/team/power"' in web and 'href="/db"' in web, web
inside = w.render('team/power', open(f'{d}/team/power.md').read(), False)
assert 'href="http://pdu1/"' in inside and 'href="/web#top"' in inside, inside
out = w.render('team/power', open(f'{d}/team/power.md').read(), True)
assert 'href="http://localhost:7101/"' in out and 'href="http://localhost:7101/outlets?x=1"' in out, out
assert 'href="http://db1:8080/"' in out, out  # not exposed: left alone

assert [n for n, *_ in w.search('web')] == ['web', 'team/power']  # web has it in its title
assert [n for n, *_ in w.search('NGINX web1')] == ['web'] and w.search('nothing-here') == []
assert '<mark>nginx</mark>' in w.search('nginx')[0][2]
assert re.sub('</?mark>', '', w.search('see power')[0][2]) == 'nginx on web1. See power and db. R&amp;D.'  # plain text
assert '&amp;' in w.search('&')[0][2]
print('ok')
