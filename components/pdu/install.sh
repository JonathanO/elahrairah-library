#!/bin/sh
# Install a Kehaar SwitchedRack PDU on this host (use ssh=no: the PDU runs its own ssh). Options (environment):
#   PDU_OUTLETS   what each outlet really powers, in order: hosts, or - for nothing (required), e.g. web1,-,db1
#   PDU_LABELS    what each outlet's label says, in order (default: the truth); _ for a space, empty for none
#   PDU_SIZE      outlets, default 8; the ones PDU_OUTLETS doesn't fill have nothing plugged in
#   PDU_NAME      default: the host's name
#   PDU_USER, PDU_PASSWORD           one login for every interface, default kehaar / kehaar
#   PDU_WEB, PDU_TELNET, PDU_SSH     on|off, default on (the web UI includes the JSON API)
#   PDU_SNMP                         on|off, default off
#   PDU_SNMP_COMMUNITY, PDU_SNMP_WRITE_COMMUNITY   default public / private
#   PDU_SNMP_TRAPS                   receivers for SNMPv2c traps, host[:port],..., default none (traps work
#                                    with PDU_SNMP off, like the real thing)
#   PDU_SNMP_TRAP_COMMUNITY          default public
#   PDU_REBOOT_DELAY                 seconds an outlet stays off on reboot, default 5
set -eu
cd "$(dirname "$0")"
: "${PDU_OUTLETS:?PDU_OUTLETS says what the outlets power}"
user=${PDU_USER:-kehaar}
case $user in root|learner) echo "PDU_USER can't be $user" >&2; exit 1 ;; esac
mkdir -p /etc/kehaar
# The CLI runs as the PDU's login (ssh), and the agent as root: both read this and write the event log.
cat > /etc/kehaar/pdu.conf <<CONF
PDU_NAME=${PDU_NAME:-$1}
PDU_OUTLETS=$PDU_OUTLETS
PDU_LABELS=${PDU_LABELS:-}
PDU_SIZE=${PDU_SIZE:-8}
PDU_USER=$user
PDU_PASSWORD=${PDU_PASSWORD:-kehaar}
PDU_WEB=${PDU_WEB:-on}
PDU_TELNET=${PDU_TELNET:-on}
PDU_SNMP=${PDU_SNMP:-off}
PDU_SNMP_COMMUNITY=${PDU_SNMP_COMMUNITY:-public}
PDU_SNMP_WRITE_COMMUNITY=${PDU_SNMP_WRITE_COMMUNITY:-private}
PDU_SNMP_TRAPS=${PDU_SNMP_TRAPS:-}
PDU_SNMP_TRAP_COMMUNITY=${PDU_SNMP_TRAP_COMMUNITY:-public}
PDU_REBOOT_DELAY=${PDU_REBOOT_DELAY:-5}
CONF
install -m 755 kehaar /usr/local/sbin/kehaar
install -d -m 1777 /var/log/kehaar /var/lib/kehaar
install -m 666 /dev/null /var/log/kehaar/events  # written by the agent (root) and the ssh login
cat > /etc/systemd/system/kehaar.service <<'UNIT'
[Unit]
Description=Kehaar Network Management Card
After=network-online.target
[Service]
ExecStart=/usr/local/sbin/kehaar serve
Restart=always
[Install]
WantedBy=multi-user.target
UNIT
systemctl enable -q kehaar
if [ "${PDU_SSH:-on}" = on ]; then
  useradd -M -d /var/lib/kehaar -s /usr/local/sbin/kehaar "$user"
  echo "$user:${PDU_PASSWORD:-kehaar}" | chpasswd
  cat > /etc/ssh/sshd_config.d/kehaar.conf <<CONF
AllowUsers $user
PasswordAuthentication yes
DisableForwarding yes
PrintMotd no
PrintLastLog no
CONF
  : > /etc/motd
  systemctl enable -q ssh
fi
