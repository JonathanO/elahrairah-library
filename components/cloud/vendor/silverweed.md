# Silverweed Cloud: VM instances

*Lie still in your zone, little instance. The control plane is far above you, and it is beautiful.*

Silverweed Cloud. Built on the same planet-scale infrastructure that runs Silverweed's own products, most of which have since been discontinued. Designed from first principles, by people who have never had to run it.

> **Deprecation notice:** this page describes a product. See the deprecation schedule below.

## Before you begin

- Create a Silverweed account.
- Create a project.
- Enable billing.
- Enable the Compute API. Wait.
- Enable the API that enabling the Compute API needs. Wait again.

## Concepts

Silverweed's architecture has eleven layers, each an elegant abstraction over the one below. You will use three of them. The others are described in a paper.

A **VM instance** is a virtual machine in a **zone** (for example `uk-down1-a`), in a **region** (`uk-down1`), in a **project**. Each instance has a **name** and a numeric **ID**, and either works wherever an instance is expected.

### Instance status

| Status | Meaning |
|---|---|
| `RUNNING` | The instance is running. |
| `TERMINATED` | The instance is stopped. It still exists. You can start it again. |

`TERMINATED` means stopped. Deleted instances are not shown, because they are deleted. Silverweed understands that this is confusing, and has no plans to change it.

## The Silverweed Cloud console

Sign in with your Silverweed account.

**VM instances** lists the instances in your project. For each instance you can:

- **Start** it.
- **Stop** it. Silverweed sends an ACPI shutdown to the guest and waits. If the guest doesn't shut down, it keeps running.
- **Force stop** it. The instance stops at once, as if its power had been pulled. Unwritten data is lost.
- View its **serial port output**, if logging is enabled.
- **Connect to serial console**, if interactive access is enabled.

**Events** is the project's audit log.

**Settings** lists your project's feature flags. Interactive serial console access is set through project metadata, which is the place Silverweed keeps things that aren't settings.

## Serial port output

Serial port output is what the instance wrote to its first serial port since it started: the boot, the kernel, and whatever else. It's the first thing to look at when an instance is `RUNNING` but you can't reach it.

## Interactive serial console (Preview)

This feature is in Preview. Preview features are offered "as is", have limited support, and may be changed, or become Generally Available, or be shut down, with or without notice. Most become Generally Available shortly before they are shut down.

- Interactive access must be enabled for the project (Settings).
- You need a guest user with a password. Silverweed public images don't have one.
- If the screen is blank, press Enter.

## Kubernetes Engine

Silverweed Kubernetes Engine (SKE) runs the control plane for you, on Silverweed's infrastructure, which is where Silverweed keeps things you can't see.

**Kubernetes Engine** shows your cluster's name, status, version and endpoint, and the control plane's flags.

- The control plane isn't a VM instance in your project and isn't a node in your cluster. You can't SSH to it.
- Control plane flags are managed by Silverweed and shown read-only.
- Control plane logs (Beta) must be enabled in Settings. Logs are then shown with each component.
- Silverweed upgrades the control plane and its add-ons automatically. Release notes are published after the upgrade, when they are published.

## Compute API

The Compute API is at the console's address and uses the same credentials (HTTP basic authentication).

| Method | Request |
|---|---|
| `instances.list` | `GET /api/instances`. Returns `{"kind": "compute#instanceList", "items": [...]}`. |
| `instances.start` | `POST /api/instances/<instance>/start` |
| `instances.stop` | `POST /api/instances/<instance>/stop` |
| `instances.stop` (force) | `POST /api/instances/<instance>/force-stop` |
| `instances.getSerialPortOutput` | `GET /api/instances/<instance>/console-output` |
| `clusters.get` | `GET /api/kubernetes`: name, status, version, endpoint and each control plane component's flags. |
| `entries.list` | `GET /api/kubernetes/logs/<component>` (`kube-apiserver`, `kube-controller-manager`, `kube-scheduler`, `etcd`). Needs control plane logs enabled. |

Start and stop return a `compute#operation` with status `RUNNING`, which describes the operation, not the instance.

Errors are returned as `{"error": {"code": ..., "message": ...}}`:

| Code | Meaning |
|---|---|
| `notFound` | The instance doesn't exist in this project. |
| `unsupportedOperation` | The operation isn't enabled for this project. |
| `internalError` | Retry with exponential backoff. |

## Troubleshooting

| Issue | Try |
|---|---|
| The instance is `RUNNING` but unreachable. | Check its serial port output. Connect to its serial console. |
| The instance won't stop. | The guest is ignoring the shutdown. Wait, or force stop it. |
| The instance is `TERMINATED`. | It's stopped. Start it. |
| The instance stopped by itself. | Check Events. If nobody stopped it, the guest did. |
| The cluster misbehaves and its workloads don't say why. | Check the control plane flags and logs (Kubernetes Engine). |
| A product I use is gone. | See the deprecation schedule. |

## Deprecation schedule

| Feature | Status |
|---|---|
| VM instances | Generally Available |
| Serial port output | Generally Available, deprecated |
| Interactive serial console | Preview |
| Kubernetes Engine | Generally Available |
| Control plane logs | Beta |
| Laburnum (the previous console) | Deprecated: considered out of date |
| This documentation | Scheduled for shutdown |

Everything here is beautiful, and none of it lasts.

---

Except as otherwise noted, the content of this page is licensed for use by you until it is not. Silverweed and Silverweed Cloud are trademarks of Silverweed LLC. Last updated by an automated process.
