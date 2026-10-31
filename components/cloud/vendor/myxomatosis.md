# Myxomatosis Virtual Machines documentation

Myxomatosis Cloud for Enterprise. Applies to: Myxomatosis Virtual Machines (formerly Myxomatosis Compute, formerly Myxomatosis Hosted Servers, formerly Myxomatosis Online Server Plan 2). This article was machine translated from the English original, which was machine translated from this article.

Myxomatosis is the cloud your organisation already has. It came with your email, your office software and your directory, and once one team is on it, the rest soon follow. Workloads move in easily. There is no supported way to move them out, which Myxomatosis calls customer retention. Myxomatosis: Spreads across your enterprise™.

## Overview

A **virtual machine** (VM) is a server in a Myxomatosis **region**, in an availability **zone**, in a **resource group**, in a **subscription**, under a **tenant**, governed by an **enterprise agreement**. You will need all of these. Most of them are created for you, and none of them can be renamed.

Each VM has a **name** and a **VM ID** (a GUID). Either can be used wherever a VM is expected. The full **resource ID** is longer, and is shown where it is least convenient.

### Power states

| Status | Meaning | Billing |
|---|---|---|
| Running | The VM is running. | Compute and storage. |
| Stopped (deallocated) | The VM is stopped and its hardware released. | Storage. |
| Stopped | The VM was shut down from inside the operating system, and is still allocated. | Compute and storage. |

Myxomatosis recommends stopping VMs from the portal, not from inside the operating system. A VM shut down from inside is stopped, but not in a way that helps you.

## The Myxomatosis Portal

Sign in with your organisation account. If you don't have one, ask your administrator. If you are the administrator, ask Myxomatosis.

**Virtual machines** lists the VMs in your subscription. From here you can:

- **Start** a VM.
- **Stop** a VM. The operating system is asked to shut down, after which the VM is deallocated. If the operating system does not shut down, the VM is not stopped. This is expected.
- **Power off (skip shutdown)** a VM. The VM is stopped without asking the operating system. Data not yet written to disk is lost. This option is provided for emergencies, which Myxomatosis customers should not have.
- Open **Boot diagnostics**, if enabled.
- Open **Serial console**, if enabled.

**Events** is the subscription's activity log: who did what, from where, and whether it was allowed.

**Settings** lists the preview features your subscription can register for. Registering a feature can take up to 24 hours. Unregistering a feature is not supported, except where it is.

## Boot diagnostics

Boot diagnostics shows the output of the VM's serial port since it last started. Use it when a VM won't boot, or has booted but you can't reach it, which Myxomatosis support will tell you is the same thing.

## Serial console

The serial console connects to the VM's serial port from the portal, without the network. To use it:

- Boot diagnostics must be enabled. Serial console must be enabled. Both must be enabled for the subscription by an administrator with the Myxomatosis Serial Console Operator role, which is assigned by an administrator with the Myxomatosis Role Assignment Administrator role.
- The VM needs a local user with a password. VMs created from Myxomatosis Marketplace images do not have one, in line with security best practice.
- If you see a blank screen, press Enter.

## Myxomatosis Kubernetes Service

Myxomatosis Kubernetes Service (MKS) is a managed Kubernetes offering in which Myxomatosis manages the control plane on your behalf, at no additional cost, except where it does not apply.

**Kubernetes services** shows your cluster's name, status, Kubernetes version and API server address, and the control plane configuration that Myxomatosis has selected for you.

- The control plane is in a Myxomatosis-managed subscription. It is not shown in Virtual machines and is not a node. You cannot sign in to it. This is a security feature.
- The control plane configuration is read-only. Requests to change it may be raised with Myxomatosis support, at your support plan's response time.
- Control plane logs are sent nowhere until you create a diagnostic setting (Settings). They are then shown with each component.
- Myxomatosis keeps the control plane and its add-ons up to date. Upgrades are rolled out in stages, in an order Myxomatosis does not publish.

## REST API

Every portal action is also available through the Myxomatosis Resource Manager REST API, at the portal's address, with the same credentials (HTTP basic authentication). The Myxomatosis Resource Manager API is the only supported way to manage Myxomatosis resources, apart from the portal, the CLI, the other CLI, PowerShell, the SDKs and the classic API, which is retired but still works.

| Request | Operation |
|---|---|
| `GET /api/instances` | List VMs. Returns `{"value": [...]}`; each VM's power state is in `properties.instanceView.statuses`. |
| `POST /api/instances/<vm>/start` | Start a VM. |
| `POST /api/instances/<vm>/stop` | Stop and deallocate a VM. |
| `POST /api/instances/<vm>/force-stop` | Power off a VM, skipping shutdown. |
| `GET /api/instances/<vm>/console-output` | Get boot diagnostics. |
| `GET /api/kubernetes` | Get the managed cluster: name, status, version, endpoint and control plane configuration. |
| `GET /api/kubernetes/logs/<component>` | Read control plane logs for one component (`kube-apiserver`, `kube-controller-manager`, `kube-scheduler`, `etcd`). Needs the diagnostic setting. |

Operations are asynchronous and return `{"status": "InProgress"}`. To find out whether they succeeded, look.

Errors are returned as `{"error": {"code": ..., "message": ...}}`:

| Code | Meaning |
|---|---|
| `ResourceNotFound` | The VM was not found in this subscription. It may be in another subscription. |
| `OperationNotAllowed` | The operation is not allowed by policy, by your role, or by your subscription's plan. Myxomatosis does not say which. |
| `InternalServerError` | Myxomatosis encountered an internal error. Retry. Check the Myxomatosis status page, which will show that everything is fine. |

## Troubleshooting

| Problem | Resolution |
|---|---|
| The VM is running but I can't connect. | Check Boot diagnostics. Use the serial console. Check the network security group, the route table, the firewall, the other firewall, and policy. |
| Stop didn't stop the VM. | The operating system didn't shut down. Wait, or power off (skip shutdown). |
| The VM is stopped and I didn't stop it. | Check the activity log (Events). If no one stopped it, it was stopped by no one. |
| The cluster behaves in ways its workloads don't explain. | Check the control plane configuration and its logs (Kubernetes services). |
| A feature isn't listed in Settings. | It isn't available to your subscription. Contact your Myxomatosis account team, who will contact you. |

## Shared responsibility

In the Myxomatosis shared responsibility model, responsibility for your workloads is shared between you and Myxomatosis. Myxomatosis takes responsibility for sharing it.

---

© Myxomatosis Corporation. Myxomatosis, Myxomatosis Portal and "Spreads across your enterprise" are trademarks of Myxomatosis Corporation. Myxomatosis is a registered trademark in all regions, and some zones. Your use of Myxomatosis is subject to the Myxomatosis Enterprise Agreement, the Myxomatosis Online Subscription Agreement and the Myxomatosis Product Terms, in that order, except where they conflict, in which case the order changes. Was this page helpful? Yes / No / It depends on your licence.
