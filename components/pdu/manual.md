# Kehaar SwitchedRack™ PDU — User's Guide

Models KPDU8230, KPDU8231, KPDU8232. Network Management Card OS v6.9.6. Document 990-KH-0042, revision K.

Congratulations on your purchase of a Kehaar SwitchedRack™ Power Distribution Unit. Kehaar: Power Where You Need It™.

## Safety

**Warning:** This unit distributes electricity. Electricity is dangerous. Do not touch the electricity.

**Caution:** Turning off an outlet turns off the equipment connected to it. Read this sentence again before turning off an outlet.

**Note:** Outlet names are set by the administrator. The unit has no way to know what is plugged into an outlet, and does not try.

## 1. Overview

The SwitchedRack™ PDU provides remote outlet control, real-time load monitoring and event logging for your rack. It can be managed through:

| Interface | Port | Default |
|---|---|---|
| Web | TCP 80 | Enabled |
| Telnet | TCP 23 | Enabled |
| SSH | TCP 22 | Enabled |
| SNMP v1/v2c | UDP 161 | Disabled |

Kehaar recommends disabling unused interfaces. Kehaar ships with every interface enabled for your convenience.

## 2. Logging in

The default user name is `kehaar` and the default password is `kehaar`. Change the default password at the earliest opportunity. The earliest opportunity is described in a later revision of this guide.

After three failed attempts, the telnet session ends. You may start another.

## 3. The command line interface

The command line is available over telnet and SSH. Commands are case-insensitive, except where they are not.

| Command | Description |
|---|---|
| `?`, `help` | Lists the commands. |
| `about` | Shows the model, serial number and firmware. |
| `olStatus [all\|n\|n,m\|name]` | Shows the state of outlets. |
| `olOn <outlets>` | Turns outlets on. |
| `olOff <outlets>` | Turns outlets off, immediately. |
| `olReboot <outlets>` | Turns outlets off, then on again after the reboot delay. |
| `olName` | Lists outlet names. |
| `olReading [all\|n]` | Shows each outlet's current and power. |
| `phReading`, `devReading` | Shows the voltage, current and power of the unit. `devReading energy` shows energy since start-up. |
| `eventlog` | Shows recent events. |
| `whoami` | Shows the current user. |
| `exit`, `quit` | Ends the session. |

Commands return a code:

| Code | Meaning |
|---|---|
| `E000: Success` | The command succeeded. |
| `E101: Command Not Found` | The command was not found. |
| `E102: Parameter Error` | A parameter was in error. |
| `E200: Input Error` | Input was in error. |

Over SSH, a single command can be given on the command line: `ssh kehaar@<pdu> olStatus all`.

## 4. The web interface

Browse to the unit's address and log in. **Home** shows the device load and the state of each outlet. **Outlet Control** turns outlets on, off, or reboots them. **Event Log** shows what happened, and to which outlet, by name.

### 4.1 The JSON API

For automation, the web interface also answers:

- `GET /api/outlets`: the unit's readings and every outlet's name, state and power.
- `POST /api/outlets/<n>/on`, `/off`, `/reboot`: control an outlet.

The API uses the same login as the web interface (HTTP basic authentication). There is no separate API key. There is no separate anything.

## 5. SNMP

When enabled, the unit answers SNMP v1 and v2c requests with the read community (default `public`) and the write community (default `private`). Communities are case-sensitive and secret, and the defaults are printed in this guide.

| OID | Object | Access |
|---|---|---|
| `1.3.6.1.2.1.1` | The MIB-2 system group | Read |
| `1.3.6.1.4.1.64999.1.1.1.0` | Unit name | Read |
| `1.3.6.1.4.1.64999.1.1.2.0` | Number of outlets | Read |
| `1.3.6.1.4.1.64999.1.1.3.0` | Unit load, W | Read |
| `1.3.6.1.4.1.64999.1.2.1.<n>` | Outlet name | Read |
| `1.3.6.1.4.1.64999.1.2.2.<n>` | Outlet state: 1 on, 2 off | Read |
| `1.3.6.1.4.1.64999.1.2.3.<n>` | Outlet command: write 1 on, 2 off, 3 reboot | Write |
| `1.3.6.1.4.1.64999.1.2.4.<n>` | Outlet power, W | Read |

The Kehaar MIB is available to Kehaar Premier Partners.

### 5.1 Traps

The unit can send SNMPv2c traps to up to as many receivers as are configured:

| Trap | When |
|---|---|
| `coldStart` (`1.3.6.1.6.3.1.1.5.1`) | The management card starts. |
| `authenticationFailure` (`1.3.6.1.6.3.1.1.5.5`) | A login or community string is wrong. |
| `1.3.6.1.4.1.64999.1.0.1` | An outlet was turned on. |
| `1.3.6.1.4.1.64999.1.0.2` | An outlet was turned off. |
| `1.3.6.1.4.1.64999.1.0.3` | An outlet was rebooted. |

Outlet traps carry the outlet's name and state. Traps are sent once. If nobody is listening, nobody is told.

## 6. Configuration

Outlet names, the reboot delay, enabled interfaces and passwords are configured at installation by your Kehaar Certified Installer.

## 7. Troubleshooting

| Symptom | Resolution |
|---|---|
| The wrong server turned off. | Check the outlet names. Outlet names are set by the administrator (see Safety). |
| The server did not turn off. | Check that the server is plugged into the outlet you turned off. |
| The server did not turn back on. | Turn the outlet on. Some servers must also be told to power on after power is restored; see the server's documentation, not this one. |
| An outlet shows "Unknown". | The unit cannot determine the outlet's state. The outlet is on, or off. |
| Readings seem high. | Readings are accurate to within the stated accuracy. |
| You turned off the server the PDU's management network runs through. | Visit the rack. |

## 8. Warranty

This unit is warranted against defects in materials and workmanship for one year from the date of purchase, or until it is first used, whichever is sooner.

---

© 2019 Kehaar Power Systems. Kehaar, SwitchedRack and "Power Where You Need It" are trademarks of Kehaar Power Systems. Specifications subject to change, including after purchase.
