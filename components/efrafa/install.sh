#!/bin/sh
# Install the Efrafa Labs Agentic Blockchain log collector on this host. Its vendor faults are all off
# unless an option turns one on; scenarios usually switch them from break with efrafa-ctl. Options (environment):
#   EFRAFA_INPUTS           protocols it accepts, default "udp tcp relp"
#   EFRAFA_MAINTENANCE      on|off      scheduled index maintenance (pauses ingestion)
#   EFRAFA_SCHEDULE         cron spec   when maintenance runs, default every 20 minutes
#   EFRAFA_PAUSE            seconds     how long each run pauses ingestion, default 300
#   EFRAFA_THROTTLE         on|off      ingestion throttled ("fair use")
#   EFRAFA_RATE             1-99        percent of each second it ingests while throttled, default 25
#   EFRAFA_UPDATES          on|off      scheduled appliance updates (the collector restarts, closing connections)
#   EFRAFA_UPDATE_SCHEDULE  cron spec   when updates run, default 04:00 daily
#   EFRAFA_SEARCH           on|off      Efrafa Insight, a read-only search page and JSON API on port 80, default off
#   EFRAFA_USER, EFRAFA_PASSWORD        its login, default efrafa / efrafa
#   EFRAFA_ALERTS           on|off      alerts in the company chat, from rules (Insight's Alerts page), default off
#   EFRAFA_ALERT_NAME       name        who the alerts are from in the chat, default Insight
set -eu
cd "$(dirname "$0")"
mkdir -p /etc/efrafa /var/spool/rsyslog
cat > /etc/efrafa/efrafa.conf <<CONF
EFRAFA_SCHEDULE='${EFRAFA_SCHEDULE:-*/20 * * * *}'
EFRAFA_PAUSE=${EFRAFA_PAUSE:-300}
EFRAFA_RATE=${EFRAFA_RATE:-25}
EFRAFA_UPDATE_SCHEDULE='${EFRAFA_UPDATE_SCHEDULE:-0 4 * * *}'
CONF
cp rsyslog.conf /etc/rsyslog.conf
install -m 755 maintenance /usr/local/sbin/efrafa-maintenance
install -m 755 throttle /usr/local/sbin/efrafa-throttle
install -m 755 efrafa-ctl /usr/local/sbin/efrafa-ctl
install -m 755 insight /usr/local/sbin/efrafa-insight
printf 'EFRAFA_USER=%s\nEFRAFA_PASSWORD=%s\nEFRAFA_ALERT_NAME=%s\n' "${EFRAFA_USER:-efrafa}" "${EFRAFA_PASSWORD:-efrafa}" \
  "${EFRAFA_ALERT_NAME:-Insight}" > /etc/efrafa/insight.conf
mkdir -p /etc/efrafa/alerts.d  # managed alert rules: the world's provision.sh can put some here
chmod 600 /etc/efrafa/insight.conf
cat > /etc/systemd/system/efrafa-insight.service <<'UNIT'
[Unit]
Description=Efrafa Insight
After=network-online.target

[Service]
ExecStart=/usr/local/sbin/efrafa-insight serve
Restart=always

[Install]
WantedBy=multi-user.target
UNIT
cat > /etc/systemd/system/efrafa-alerts.service <<'UNIT'
[Unit]
Description=Efrafa Insight alerts
After=network-online.target rsyslog.service

[Service]
ExecStart=/usr/local/sbin/efrafa-insight alerts
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
UNIT
cat > /etc/systemd/system/efrafa-throttle.service <<'UNIT'
[Unit]
Description=Efrafa ingestion fair use
After=rsyslog.service

[Service]
ExecStart=/usr/local/sbin/efrafa-throttle
# Stopped mid-pause: resume ingestion, unless index maintenance has it paused.
ExecStopPost=/usr/bin/flock -n /run/efrafa-maintenance.lock pkill -CONT -x rsyslogd

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
efrafa-ctl inputs ${EFRAFA_INPUTS:-udp tcp relp}
efrafa-ctl maintenance "${EFRAFA_MAINTENANCE:-off}"
efrafa-ctl throttle "${EFRAFA_THROTTLE:-off}"
efrafa-ctl updates "${EFRAFA_UPDATES:-off}"
efrafa-ctl search "${EFRAFA_SEARCH:-off}"
efrafa-ctl alerts "${EFRAFA_ALERTS:-off}"
# Rotate the collected log hourly past 500 MB, keeping one.
cat > /etc/logrotate.d/efrafa <<'CONF'
/var/log/remote.log {
	rotate 1
	maxsize 500M
	missingok
	notifempty
	postrotate
		pkill -HUP -x rsyslogd || true
	endscript
}
CONF
echo '7 * * * * root /usr/sbin/logrotate /etc/logrotate.d/efrafa' > /etc/cron.d/efrafa-logrotate
