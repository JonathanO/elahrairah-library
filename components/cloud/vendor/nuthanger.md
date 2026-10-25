# Nuthanger Cloud — Compute User Guide

Nuthanger Cloud: the world's first vibe-coded cloud™. This guide covers Nuthanger Compute instances in the Nuthanger Cloud Console and the Nuthanger Compute API.

### Built different

Nuthanger is the world's first cloud written entirely by AI. No legacy code. No legacy engineers. Every line of the platform was generated from a single prompt and shipped the same afternoon, and it has never been held back by code review. When something goes wrong, Nuthanger regenerates the affected component from scratch, so every fix is a fresh start.

Our engineers don't read the code. They don't need to.

## 1. Concepts

An **instance** is a virtual server in the Nuthanger Cloud. Instances run in **zones**, which are in **regions**. A region is a geographic area. A zone is an area within a region. Your instances are in your zone, which is in your region.

Each instance has an **instance ID** (`i-0` followed by sixteen hexadecimal digits) and a **name**. Either may be used wherever an instance is expected. Names are not unique, except where they are.

### 1.1 Instance states

| State | Meaning |
|---|---|
| `running` | The instance is running. You are being billed. |
| `stopped` | The instance is stopped. You are being billed for storage. |

Instances pass through other states (`pending`, `stopping`) on the way. These are not shown, as they are brief.

## 2. The console

Sign in with your account's user name and password.

**Instances** lists your instances and their state. From here you can:

- **Start** a stopped instance.
- **Stop** a running instance. The instance is asked to shut down, as if its power button had been pressed. An instance that does not respond to the request continues running; this is by design.
- **Force stop** a running instance. The instance is stopped immediately, as if its power had been removed. Unsaved data is lost. Nuthanger recommends trying Stop first, and waiting.
- View its **console output**, if enabled.
- **Connect** to its serial console, if enabled.

**Events** lists recent API and console activity in your account, newest first.

**Settings** lists the account features available on your plan, and whether each is enabled.

## 3. Console output

Console output is the text the instance has written to its serial console since it started: boot messages, kernel messages, and anything else. It is the first place to look when an instance will not boot, or has booted but cannot be reached.

Console output is a point-in-time snapshot. For later output, look again.

## 4. Serial console

The serial console connects you to the instance's serial port, as if you were standing next to it with a cable. It works when the network does not.

- The serial console must be enabled for your account (Settings). It is disabled by default, for your security.
- You need an operating system user with a password to log in. Instances launched from Nuthanger images do not have one, for your security.
- Press Enter if the screen is blank.
- Only you can see your session. Anyone else connected to the same instance can also see your session.

## 5. The Compute API

All console actions are available through the API, at the console's address, with the same credentials (HTTP basic authentication).

| Request | Action |
|---|---|
| `GET /api/instances` | Describe instances. |
| `POST /api/instances/<id>/start` | Start an instance. |
| `POST /api/instances/<id>/stop` | Stop an instance (graceful). |
| `POST /api/instances/<id>/force-stop` | Stop an instance (forced). |
| `GET /api/instances/<id>/console-output` | Get console output. Requires console output to be enabled. |

Errors are returned as `{"error": {"code": ..., "message": ...}}`. Common codes:

| Code | Meaning |
|---|---|
| `InvalidInstanceID.NotFound` | The instance does not exist, or is not yours, or both. |
| `UnsupportedOperation` | The operation is not enabled for your account. |
| `InternalError` | An internal error has occurred. Retry with exponential backoff. If the problem persists, retry with more exponential backoff. If it still persists, the affected component has been regenerated; retry. |

## 6. Troubleshooting

| Symptom | Resolution |
|---|---|
| The instance is running but unreachable. | Check its console output. Connect to its serial console. |
| The instance will not stop. | It may be ignoring the shutdown request. Wait, or force stop it. |
| The instance stopped by itself. | See the Events page. If no event is shown, the instance stopped itself. |
| The console says a feature is not enabled. | Enable it in Settings, if your plan includes it. If it does not appear in Settings, your plan does not include it. |

## 7. Shared responsibility

Nuthanger is responsible for the security **of** the cloud. You are responsible for security **in** the cloud. Nuthanger is responsible for deciding which is which.

---

© Nuthanger Cloud Services. Nuthanger, Nuthanger Cloud and "the world's first vibe-coded cloud" are trademarks of Nuthanger Cloud Services. This guide was also vibe-coded. Prices exclude everything.
