# elahrairah-library

Reusable components for [elahrairah](../elahrairah) worlds. Use one from a world's `hosts` file:

```
logs   container   component=efrafa ssh=no
```

A component is a directory in `components/` with an `install.sh` (runs on the host at first boot, with the host's options as environment variables), an optional `packages` list (installed into the world's image) and an optional `manual.md` (the vendor's documentation, in the world's wiki under `vendor/`).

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

## Licence

Copyright 2026 Jonathan Oddy. Apache License 2.0: see `LICENSE`.
