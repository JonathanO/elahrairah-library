#!/bin/sh
# Install the company wiki on this host: the world's wiki/ as a web site on port 80, with search. The
# framework puts the pages in /srv/wiki and the exposed web interfaces in /etc/wiki/links. Options:
#   WIKI_TITLE   the site's name, default Wiki; _ for a space
set -eu
cd "$(dirname "$0")"
mkdir -p /etc/wiki /srv/wiki
echo "WIKI_TITLE=$(echo "${WIKI_TITLE:-Wiki}" | tr _ ' ')" > /etc/wiki/wiki.conf
install -m 755 wiki /usr/local/sbin/wiki
cat > /etc/systemd/system/wiki.service <<'UNIT'
[Unit]
Description=Wiki
After=network-online.target
[Service]
ExecStart=/usr/local/sbin/wiki serve
Restart=always
[Install]
WantedBy=multi-user.target
UNIT
systemctl enable -q wiki
