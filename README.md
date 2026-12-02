# elahrairah-library

Reusable components for [elahrairah](https://github.com/JonathanO/elahrairah) worlds. Use one from a world's `hosts` file:

```
logs   container   component=efrafa ssh=no
```

A component is a directory in `components/` with an `install.sh` (runs on the host at first boot, with the host's options as environment variables), an optional `packages` list (installed into the world's image), an optional `manual.md` (the vendor's documentation, on the world's internet at `vendor/<name>.md`, or for a component sold under several names, one per name in `vendor/<name>.md`, of which the world gets the one its `<COMPONENT>_VENDOR` option picks, default the name in `vendor/default`) and an optional `actions` (the host actions it needs, one a line: `power`; `chat`, to post alerts in the chat; `settings`, to keep the learner's settings across resets).

## Components

### efrafa: Efrafa Labs Agentic Blockchain

A third-party security log collector. A vendor-managed black box: no ssh (`ssh=no`), and learners don't change its config. Accepts syslog on UDP 514, TCP 514 and RELP 2514, and writes it to `/var/log/remote.log` (rotated hourly past 500 MB, one kept).

Like the real thing, the vendor's box has faults of its own. All are off unless an option or a scenario turns them on:

| Fault | Options (defaults) | What senders see |
|---|---|---|
| inputs | `EFRAFA_INPUTS` (`udp tcp relp`) | a protocol it stops accepting: TCP and RELP refused, UDP silently dropped |
| index maintenance | `EFRAFA_MAINTENANCE` (`off`), `EFRAFA_SCHEDULE` (`*/20 * * * *`), `EFRAFA_PAUSE` (`300` s) | ingestion stops for a while, then catches up |
| fair use | `EFRAFA_THROTTLE` (`off`), `EFRAFA_RATE` (`25`, percent of each second it ingests) | ingestion slows to a crawl |
| updates | `EFRAFA_UPDATES` (`off`), `EFRAFA_UPDATE_SCHEDULE` (`0 4 * * *`) | the collector restarts, closing every connection |

Its manual (`manual.md`) is long, glossy and tells you nothing, like the real thing.

On the box: `efrafa-ctl maintenance|throttle|updates on|off|status|run` (`off` also ends a run in progress; maintenance runs don't overlap) and `efrafa-ctl inputs [udp] [tcp] [relp]`. Settings live in `/etc/efrafa/efrafa.conf`. Scenarios switch faults on (or change their settings) from `break`, and checks can hold them off while they run.

Optionally, the learner can read what it has collected: Efrafa Insight, a read-only search page with a JSON API, on port 80 (the manual's section 5.7). It's for worlds where the central log is somewhere to look for evidence, such as logs a host no longer has.

| Option | Default | |
|---|---|---|
| `EFRAFA_SEARCH` | `off` | Efrafa Insight (`efrafa-ctl search on|off`) |
| `EFRAFA_USER`, `EFRAFA_PASSWORD` | `efrafa`, `efrafa` | its login |
| `EFRAFA_ALERTS` | `off` | alerts in the company chat (`efrafa-ctl alerts on|off`) |
| `EFRAFA_ALERT_NAME` | `Insight` | who they're from in the chat |

Alerts (the manual's section 5.8) post to the chat through the framework's host actions when enough collected events match a rule within a window (`3 in 5m`), and again when it's resolved. Managed rules are the world's: files in `/etc/efrafa/alerts.d/` (`key=value` lines: `name`, `match`, `host`, `count`, `window`), written by the world's `provision.sh`, or by a `break`. Custom rules are the learner's, added on Insight's Alerts page or its API and kept by the framework across resets. Alerts count only what the box has ingested.

`python3 components/efrafa/test.py` tests the search, the alerts and their API without a world.

### pdu: Kehaar SwitchedRack PDU

A remote-controlled power strip. Its outlets hard power hosts off, on, or cycle them (through the framework's host actions: nothing in the world can reach Incus). Managed like the real thing: a web UI with a JSON API, a vendor-style CLI over telnet and SSH, and optionally SNMP v1/v2c, with traps. Load and power readings are made up, steady per host. Several can share a world, and an outlet can power any host: the log box, the bastion, or another PDU (cut its power and everything on it goes off too; restore it and they come back).

```
pdu1   container   component=pdu ssh=no PDU_OUTLETS=web1,db1,-,web2 PDU_LABELS=web1,web2,db2,spare
```

What an outlet powers and what its label says are separate, so labels can be right, swapped, name hosts that are long gone, or be missing. Use `ssh=no` on the host: the PDU runs its own SSH, which takes only its own login and goes straight to the CLI.

| Option | Default | |
|---|---|---|
| `PDU_OUTLETS` | (required) | what each outlet powers, in order: a host, or `-` for nothing |
| `PDU_LABELS` | the truth | what each outlet's label says; `_` for a space, empty for none |
| `PDU_SIZE` | `8` | outlets; any `PDU_OUTLETS` doesn't fill have nothing plugged in |
| `PDU_NAME` | the host's name | |
| `PDU_USER`, `PDU_PASSWORD` | `kehaar`, `kehaar` | one login for every interface |
| `PDU_WEB`, `PDU_TELNET`, `PDU_SSH` | `on` | each interface on or off |
| `PDU_SNMP` | `off` | |
| `PDU_SNMP_COMMUNITY`, `PDU_SNMP_WRITE_COMMUNITY` | `public`, `private` | |
| `PDU_SNMP_TRAPS` | none | SNMPv2c trap receivers, `host[:port]` comma-separated: coldStart, authenticationFailure, outlet on/off/reboot |
| `PDU_SNMP_TRAP_COMMUNITY` | `public` | |
| `PDU_REBOOT_DELAY` | `5` | seconds an outlet stays off on reboot |

On the box: `/etc/kehaar/pdu.conf`, the event log in `/var/log/kehaar/events`. `python3 components/pdu/test.py` tests the SNMP and CLI code without a world.

### cloud: Nuthanger, Myxomatosis and Silverweed cloud consoles

A cloud provider's web console and JSON API, with the world's hosts as its instances: list them, start, stop (graceful: the guest's own shutdown, which it can ignore), force stop, read console output, and an interactive serial console in the browser (the real console: a `login:` prompt, no way in without a password). An events page records who did what. Optionally a managed Kubernetes cluster (`CLOUD_K8S`): the framework's `k8s` control plane with `K8S_MANAGED=yes`, hidden from the instances and shown as the provider's: version, endpoint, its flags read-only, and its logs once enabled in Settings. A pack can set control plane flags (edit the static pod manifests in `provision.sh`) that the learner can only read here, as on a real managed service. Through the framework's host actions, like the PDU.

`CLOUD_VENDOR` picks whose console it is. Same instances and operations underneath; each has its own look, words, IDs, event names, error codes, API shapes and manual (`vendor/<name>.md`):

- `nuthanger`: the world's first vibe-coded cloud, proudly. Dark navy and orange, `i-0…` IDs, `StopInstances`.
- `myxomatosis`: the enterprise cloud. Blue portal, GUIDs, "Stopped (deallocated)", every product renamed at least three times.
- `silverweed`: the planet-scale, ivory-tower cloud. White and blue, numeric IDs, `TERMINATED` (which means stopped), everything in Preview or deprecated, an architecture best admired from a distance.

A pack can run several in one world for a multi-cloud estate: one host each, with its own `CLOUD_INSTANCES`.

```
cloud   container   component=cloud ssh=no CLOUD_INSTANCES=web1,db1 CLOUD_CONSOLE=available
```

| Option | Default | |
|---|---|---|
| `CLOUD_INSTANCES` | (required) | which hosts it shows, or `*` |
| `CLOUD_VENDOR` | `nuthanger` | `nuthanger`, `myxomatosis` or `silverweed` |
| `CLOUD_USER`, `CLOUD_PASSWORD` | `admin`, the vendor's name | |
| `CLOUD_ACCOUNT`, `CLOUD_REGION` | the host's name, the vendor's (`uk-south-1`, `UK Downs`, `uk-down1`) | |
| `CLOUD_CONSOLE` | `available` | the serial console: `on`, `available` (off until enabled in Settings) or `off` (not offered) |
| `CLOUD_CONSOLE_LOG` | `on` | console output, the same |
| `CLOUD_K8S` | | a managed cluster: its control plane host |
| `CLOUD_K8S_NAME` | `cluster-1` | |
| `CLOUD_K8S_LOGS` | `available` | its control plane logs, as `CLOUD_CONSOLE` |

The browser console loads xterm.js from a CDN. `python3 components/cloud/test.py` tests the websocket and settings code without a world.

Planned: CDN, load balancer, forge. Ideas for the vendors: more of what AWS is mocked for on Nuthanger (surprise bills, the always-green health dashboard, long product names, encoded authorization failures); or a separate AWS parody, Woundwort Web Services (Efrafa's Marks as IAM), with Nuthanger as a vibe-coded developer platform.

### wiki: the company wiki

The world's `wiki/` (markdown) as a web site, the way staff would read it: a page list, search, and links between pages and to the world's other web interfaces (`<http://pdu1/>`). The learner's browser reaches it like any world site (`http://wiki.localhost:7000/`); the bastion keeps its copy in `/srv/wiki`, for `grep`.

```
wiki   container   component=wiki ssh=no
```

| Option | Default | |
|---|---|---|
| `WIKI_TITLE` | `Wiki` | the site's name (`_` for a space) |

`index.md`, if there is one, is the home page; a page's title is its first `# ` heading. Links to other pages are relative (`power.md`, `../web.md`) or by path (`/srv/wiki/web.md`).

## Licence

Copyright 2026 Jonathan Oddy. Apache License 2.0: see `LICENSE`.
