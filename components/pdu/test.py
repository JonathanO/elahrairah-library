#!/usr/bin/env python3
# python3 test.py: SNMP encoding and the CLI, with no world (every outlet's power reads as unknown).
import os, tempfile
from importlib.machinery import SourceFileLoader
c = tempfile.NamedTemporaryFile('w', delete=False)
c.write('PDU_NAME=pdu1\nPDU_OUTLETS=web1,-\nPDU_LABELS=web1,old_db\nPDU_SIZE=4\nPDU_USER=u\nPDU_PASSWORD=p\n'
        'PDU_SNMP_COMMUNITY=public\nPDU_SNMP_WRITE_COMMUNITY=private\n')
c.close()
os.environ['KEHAAR_CONF'] = c.name
k = SourceFileLoader('kehaar', os.path.join(os.path.dirname(__file__) or '.', 'kehaar')).load_module()
def no_world(*a, **kw):
    raise OSError('no world')
k.urllib.request.urlopen = no_world  # every host's power reads as unknown
k.STATE = tempfile.mkdtemp()
k.LOG = os.path.join(k.STATE, 'events')

assert k.LABELS == ['web1', 'old db', 'Outlet 3', 'Outlet 4'] and k.WIRED == ['web1', '-', '-', '-']
for o in [(1, 3, 6, 1, 2, 1, 1, 5, 0), k.BASE + (2, 1, 300)]:
    assert k.dec_oid(k.parse(k.enc_oid(o))[0][1]) == o
for x in (0, 1, 127, 128, 255, 256, -1, 2**31):
    assert int.from_bytes(k.parse(k.enc_int(x))[0][1], 'big', signed=True) == x


def ask(pdu, oid, community='public', value=None):
    vb = k.tlv(k.SEQ, k.enc_oid(oid) + (k.enc_int(value) if value is not None else k.tlv(k.NUL, b'')))
    req = k.tlv(pdu, k.enc_int(7) + k.enc_int(0) + k.enc_int(0) + k.tlv(k.SEQ, vb))
    r = k.snmp_reply(k.tlv(k.SEQ, k.enc_int(1) + k.tlv(k.STR, community.encode()) + req), None)
    if r is None:
        return None
    (_, body), = k.parse(r)
    (_, _), (_, _), (_, resp) = k.parse(body)
    (_, rid), (_, err), (_, _), (_, vbs) = k.parse(resp)
    (_, vb), = k.parse(vbs)
    (_, o), (t, v) = k.parse(vb)
    return int.from_bytes(err, 'big'), k.dec_oid(o), t, v


assert ask(0xA0, (1, 3, 6, 1, 2, 1, 1, 5, 0)) == (0, (1, 3, 6, 1, 2, 1, 1, 5, 0), k.STR, b'pdu1')
assert ask(0xA0, (1, 3, 6, 1, 2, 1, 1, 5, 0), 'wrong') is None
assert ask(0xA1, k.BASE + (2, 1, 2))[1:] == (k.BASE + (2, 1, 3), k.STR, b'Outlet 3')  # getnext
assert ask(0xA0, (1, 3, 6, 1, 9))[2] == 0x80  # noSuchObject
assert ask(0xA3, k.BASE + (2, 3, 2), 'public', 2)[0] == 16  # read-only community
assert ask(0xA3, k.BASE + (2, 3, 2), 'private', 2)[0] == 0  # outlet 2 has nothing plugged in: works anyway
assert ask(0xA3, k.BASE + (2, 3, 2), 'private', 9)[0] == 10  # wrongValue

out = []
lines = iter(['olStatus all', 'olOn 1,2', 'bogus', 'exit'])
k.cli(lambda: next(lines), out.append, 'u', 'test', banner=False)
text = ''.join(out)
assert ' 1: web1: Unknown' in text and ' 2: old db: Off' in text, text  # SNMP turned it off above
assert 'E200' in text and 'E101: Command Not Found' in text, text  # web1 can't be reached
print('ok')

# Traps: an outlet change, to a local receiver.
import socket
rx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
rx.bind(('127.0.0.1', 0))
rx.settimeout(5)
k.TRAPS = [f'127.0.0.1:{rx.getsockname()[1]}']
assert k.act(3, 'off', 'u', 'test') is None
(_, body), = k.parse(rx.recv(65535))
(_, _), (_, community), (pdu, rest) = k.parse(body)
(_, _), (_, _), (_, _), (_, vbs) = k.parse(rest)
oids = [k.dec_oid(k.parse(vb)[0][1]) for _, vb in k.parse(vbs)]
assert pdu == 0xA7 and community == b'public', (pdu, community)
assert oids[:2] == [(1, 3, 6, 1, 2, 1, 1, 3, 0), (1, 3, 6, 1, 6, 3, 1, 1, 4, 1, 0)] and oids[2] == k.BASE + (2, 1, 3), oids
assert k.dec_oid(k.parse(k.parse(vbs)[1][1])[1][1]) == k.BASE + (0, 2)  # snmpTrapOID: outlet off
print('traps ok')
