#!/usr/bin/env python3
# python3 test.py: websocket framing and feature settings, with no world.
import io, os, tempfile
from importlib.machinery import SourceFileLoader
d = tempfile.mkdtemp()
open(f'{d}/conf', 'w').write('CLOUD_INSTANCES=*\nCLOUD_USER=u\nCLOUD_PASSWORD=p\nCLOUD_ACCOUNT=a\nCLOUD_REGION=r\n'
                             'CLOUD_CONSOLE=available\nCLOUD_CONSOLE_LOG=on\n')
os.environ.update(NUTHANGER_CONF=f'{d}/conf', NUTHANGER_STATE=d)
n = SourceFileLoader('nuthanger', os.path.join(os.path.dirname(__file__) or '.', 'nuthanger')).load_module()

# RFC 6455's example handshake.
assert n.ws_accept('dGhlIHNhbXBsZSBub25jZQ==') == 's3pPLMBiTxaQ9kYGzzhZRbK+xOo='
# Frames: what we send reads back; a masked client frame unmasks.
for size in (0, 5, 125, 126, 65535, 65536):
    data = bytes(range(256)) * (size // 256) + bytes(size % 256)
    assert n.ws_read(io.BytesIO(n.ws_frame(data))) == (2, data)
mask, msg = b'\x37\xfa\x21\x3d', b'Hello'
assert n.ws_read(io.BytesIO(bytes([0x81, 0x85]) + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(msg)))) == (1, msg)
assert n.ws_read(io.BytesIO(b'')) == (None, b'')

# Features: on is enabled, available isn't until turned on, off isn't offered.
assert n.enabled('console_log') and not n.enabled('console') and n.offered('console')
n.set_enabled('console', True)
assert n.enabled('console') and n.enabled('console_log')
assert n.V is n.VENDORS['nuthanger'] and n.REGION == 'r'
assert not n.offered('k8s_logs') and not n.K8S  # no cluster: no page, no logging setting

# Every vendor: stable IDs that fit in a URL path, and its own shapes over the same instances.
i = {'id': 'x', 'name': 'web1', 'state': 'stopped', 'type': 't', 'address': '10.0.0.1', 'zone': 'z'}
for name, v in n.VENDORS.items():
    assert v['iid']('web1') == v['iid']('web1') != v['iid']('web2') and '/' not in v['iid']('web1'), name
    assert 'web1' in str(v['list']([i])) and 'x' in str(v['done']('x', 'stop')), name
    assert 'boot' in str(v['output']('x', 'boot')), name
    assert len(v['codes']) == 3 and set(v['states']) == {'running', 'stopped'} and len(v['sizes']) == 3, name
    v['events']['setting'].format('Enable', 'Console')
    assert v['words']['k8s'] and v['events']['logs'] and 'k8s_logs' in v.get('features', n.FEATURES), name
assert n.VENDORS['nuthanger']['iid']('web1').startswith('i-0') and len(n.VENDORS['nuthanger']['iid']('web1')) == 19
print('ok')
