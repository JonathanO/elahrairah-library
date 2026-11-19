# Efrafa Labs Agentic Blockchain™ — Administrator's Guide

Release 7.4 (Enterprise Edition). Document revision 31.

Thank you for choosing Efrafa Labs. This guide is for qualified administrators. Unqualified administrators should contact their Efrafa Labs Customer Success Partner.

## 1. Introduction

The Efrafa Labs Agentic Blockchain™ (the "Appliance") is a next-generation, AI-native, zero-trust security observability platform. It ingests your telemetry, reasons about it agentically, and anchors its conclusions to an immutable blockchain, so that your security posture is both intelligent and permanent.

### 1.1 Who should read this guide

Administrators responsible for the Appliance. If you are not responsible for the Appliance, you may still read this guide, but Efrafa Labs accepts no responsibility for what you learn.

### 1.2 Conventions

**Bold** text indicates something important. *Italic* text indicates something that is also important. Text in neither indicates the remainder of the guide.

## 2. Architecture

The Appliance consists of the Ingestion Layer, the Agentic Reasoning Fabric™, and the Chain. Telemetry enters through the Ingestion Layer, is reasoned about by the Fabric, and is recorded in the Chain. It then leaves through no layer, because it stays.

Figure 2.1 shows the architecture.

*Figure 2.1 has been removed from this release pending review.*

## 3. Supported inputs

The Appliance accepts syslog over:

| Protocol | Port | Notes |
|---|---|---|
| UDP | 514 | Supported. |
| TCP | 514 | Supported. |
| RELP | 2514 | Supported. |

Other protocols are not supported. Supported protocols are supported. The list of supported protocols may change with appliance updates (see 5.4); changes are described in the release notes, which are available on request to Premier Assurance customers.

## 4. Configuration

The Appliance is configured by Efrafa Labs. Customer configuration is not supported and voids the Efrafa Labs Assurance Programme™. There are no user-serviceable settings. Section 4.1 lists them.

### 4.1 Settings

None.

## 5. Operations

### 5.1 Starting the Appliance

The Appliance starts when it is powered on.

### 5.2 Stopping the Appliance

The Appliance should not be stopped. If the Appliance must be stopped, see 5.1, in reverse.

### 5.3 Index maintenance

To keep the Agentic Reasoning Fabric™ performant, the Appliance performs index maintenance from time to time. During index maintenance the Appliance may briefly pause ingestion. Senders must buffer accordingly. Efrafa Labs recommends buffering appropriately for your environment.

The maintenance schedule is managed by Efrafa Labs and may change with appliance updates.

### 5.4 Appliance updates

Appliance updates are applied automatically, for your protection. To apply an update, the Ingestion Layer restarts, and open connections are closed. Senders must reconnect accordingly. Updates are scheduled by Efrafa Labs at a time of low activity, as measured by Efrafa Labs.

### 5.5 Ingestion Fair Use

To protect the Agentic Reasoning Fabric™ for all customers, the Appliance may apply Ingestion Fair Use. Under Fair Use, senders are not refused or dropped: they are slowed. This is not a limit. It is fair.

### 5.6 Monitoring the Appliance

The Appliance monitors itself. See 5.6.

### 5.7 Efrafa Insight™

Efrafa Insight™ is an optional module, licensed separately, that lets authorised personnel view the telemetry the Appliance has collected. Where licensed, it is at `http://<appliance>/`, and the login is supplied with the licence.

Insight is read-only. Telemetry cannot be changed or deleted through Insight, or through anything else, because it is on the Chain.

| Field | Meaning |
|---|---|
| Search | Events containing every word you enter, in any case. |
| Host | Events from one sender. |
| Time | Events from the last 15 minutes, hour, 24 hours or 7 days. |

Results are shown newest first, up to 500. To see more results, see fewer results.

For automation, Insight offers a JSON API with the same parameters:

```
curl -u <login> 'http://<appliance>/api/search?q=error&host=web1&since=24h'
curl -u <login> 'http://<appliance>/api/hosts'
```

`since` and `until` also accept ISO 8601 times (`2026-01-31T09:00`). The API returns `results` (each with `time`, `host`, `tag` and `message`) and `truncated`. The Agentic Summary is not available through the API, for your protection.

### 5.8 Insight Alerts™

Where licensed, Insight Alerts posts to your team chat when the telemetry the Appliance ingests matches a rule. Each alert is reasoned about agentically and carries an Agentic Confidence score.

A rule fires when **count** matching events arrive within **window**, and is resolved when a whole window passes with fewer.

| Field | Meaning |
|---|---|
| Name | What the alert is called in the chat. |
| Match | Events containing every word, in any case, as in Search. |
| Host | Events from one sender, or from any. |
| Count, window | How many matching events, within how long: `30s`, `5m`, `2h`, at most `24h`. |

Rules are managed or custom. Managed rules are configured for you by your Efrafa Customer Success Partner and cannot be changed. Custom rules are yours: add and delete them on Insight's Alerts page, or through the API. They are kept in the Efrafa cloud, so they survive anything that happens to the Appliance, except the Efrafa cloud being unreachable, during which they cannot be changed.

```
curl -u <login> 'http://<appliance>/api/alerts'
curl -u <login> -X POST 'http://<appliance>/api/alerts' -d '{"name": "disk full", "match": "No space left", "count": 1, "window": "10m"}'
curl -u <login> -X DELETE 'http://<appliance>/api/alerts/disk%20full'
```

Alerts are computed from ingested telemetry. Telemetry that has not been ingested has not happened yet.

## 6. Troubleshooting

| Symptom | Resolution |
|---|---|
| The Appliance is not receiving logs. | Ensure logs are being sent to the Appliance. |
| Logs are arriving late. | Logs arriving late have still arrived. No action required. |
| Logs are missing. | Missing logs indicate a sender-side issue. Review sender buffering (see 5.3). |
| Senders are slow or unresponsive. | This is a sender-side issue. |
| The Appliance is unresponsive. | The Appliance may be performing index maintenance (see 5.3). Wait. |
| Ingestion is slow. | Ingestion Fair Use may apply (see 5.5). Ingestion is fair. |
| Connections to the Appliance are closed. | An appliance update may have been applied (see 5.4). Reconnect. |
| Connections to the Appliance are refused. | The protocol may no longer be supported (see 3). Use a supported protocol. |
| Something else. | Contact Efrafa Labs Customer Success. |

## 7. Frequently asked questions

**How long does index maintenance take?**
Briefly.

**How often does it run?**
From time to time.

**Can we schedule it outside business hours?**
The Appliance is always within business hours somewhere.

**Is there a fix for ingestion pauses?**
Yes. It is planned for the next major release.

**When is the next major release?**
After this one.

**Can our Fair Use allowance be increased?**
Fair Use is the same for every customer. Premier Assurance customers may apply for Premier Fair Use.

**Can we postpone an update?**
Updates protect you. Postponing protection is not supported.

## 8. Support

Efrafa Labs Customer Success is available to Premier Assurance customers 09:00–17:00 (Efrafa time). Please have your Appliance serial number, contract reference and a detailed description of the issue ready, and do not call.

---

© Efrafa Labs. All rights reserved, including those not yet invented. "Agentic Blockchain", "Agentic Reasoning Fabric" and "Assurance Programme" are trademarks of Efrafa Labs. This guide is provided "as is", and it is.
