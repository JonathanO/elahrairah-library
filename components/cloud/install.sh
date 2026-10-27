#!/bin/sh
# Install the Nuthanger Cloud console (web UI and JSON API on port 80) on this host. Use ssh=no.
# Its instances are the world's hosts. Options (environment):
#   CLOUD_INSTANCES        which hosts it shows, comma-separated, or * for all (required)
#   CLOUD_VENDOR           nuthanger, myxomatosis or silverweed: whose console it is, default nuthanger
#   CLOUD_USER, CLOUD_PASSWORD   default admin / the vendor's name
#   CLOUD_ACCOUNT          default: the host's name
#   CLOUD_REGION           default: the vendor's
#   CLOUD_CONSOLE          the interactive serial console: on, available (off, can be enabled in
#                          Settings) or off (not offered), default available
#   CLOUD_CONSOLE_LOG      console output, the same, default on
#   CLOUD_K8S              a managed Kubernetes cluster: its control plane host (component=k8s with K8S_MANAGED=yes),
#                          hidden from the instances; CLOUD_K8S_NAME default cluster-1
#   CLOUD_K8S_LOGS         its control plane logs, as CLOUD_CONSOLE, default available
set -eu
cd "$(dirname "$0")"
: "${CLOUD_INSTANCES:?CLOUD_INSTANCES says which hosts the console shows}"
case ${CLOUD_VENDOR:-nuthanger} in nuthanger|myxomatosis|silverweed) ;; *) echo "CLOUD_VENDOR is nuthanger, myxomatosis or silverweed" >&2; exit 1 ;; esac
mkdir -p /etc/nuthanger
cat > /etc/nuthanger/cloud.conf <<CONF
CLOUD_INSTANCES=$CLOUD_INSTANCES
CLOUD_VENDOR=${CLOUD_VENDOR:-nuthanger}
CLOUD_USER=${CLOUD_USER:-admin}
CLOUD_PASSWORD=${CLOUD_PASSWORD:-${CLOUD_VENDOR:-nuthanger}}
CLOUD_ACCOUNT=${CLOUD_ACCOUNT:-$1}
CLOUD_REGION=${CLOUD_REGION:-}
CLOUD_CONSOLE=${CLOUD_CONSOLE:-available}
CLOUD_CONSOLE_LOG=${CLOUD_CONSOLE_LOG:-on}
CLOUD_K8S=${CLOUD_K8S:-}
CLOUD_K8S_NAME=${CLOUD_K8S_NAME:-}
CLOUD_K8S_LOGS=${CLOUD_K8S:+${CLOUD_K8S_LOGS:-available}}
CONF
install -m 755 nuthanger /usr/local/sbin/nuthanger
install -d /var/lib/nuthanger
cat > /etc/systemd/system/nuthanger.service <<'UNIT'
[Unit]
Description=Nuthanger Cloud console
After=network-online.target
[Service]
ExecStart=/usr/local/sbin/nuthanger
Restart=always
[Install]
WantedBy=multi-user.target
UNIT
systemctl enable -q nuthanger
