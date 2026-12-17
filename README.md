# WinterGuard

**An agentic winter safety guardian for elderly parents living alone—built to handle severe smog, cold waves, and patchy sensor data.**

Built for **Winter Hacks (Bharat Builds Tour)**.

- **Live Demo:** https://winterguard.amplify.app
- **API Base URL:** `https://agkycfkpxd.execute-api.ap-south-1.amazonaws.com/Prod`
- **Region:** `ap-south-1` (Mumbai)

---

## The Problem

Elderly parents living alone in North India face acute winter risks—sudden PM2.5 smog spikes and rapid temperature drops (cold waves). Existing weather/AQI apps fail families in three ways:
1. **Alert Fatigue:** Constant threshold pings cause families to mute notifications.
2. **Blindness to Bad Data:** Government and local monitoring stations frequently go stale or offline, leading to false "all clear" signals or panic.
3. **Passive Dashboards:** Families shouldn't have to remember to check an app every morning; an agent should monitor, reason, and escalate only when needed.

## How WinterGuard Works

WinterGuard runs an autonomous monitoring loop on AWS using **Strands Agents** to evaluate environmental conditions, score data reliability, suppress duplicate alerts, and send clear, parent-friendly advisories via **Amazon SNS**.

### Key Features
- **Weighted Confidence Scoring:** When primary AQI/weather sensors return stale, patchy, or offline readings, the agent lowers its confidence score (e.g., dropping to `55%` on primary station outage) and flags data uncertainty explicitly instead of guessing.
- **Alert Hysteresis & Anti-Spam Cooldown:** Prevents notification storms by suppressing repeat alerts while risk remains in the same state during the cooldown window.
- **Explainable Reasoning Log:** Every evaluation logs why the agent chose a risk level (`NORMAL`, `WARNING`, `CRITICAL`), what confidence score it assigned, and whether an SNS alert was dispatched or suppressed.
- **Live Chaos Panel (Demo Simulator):** Allows instant simulation of real-world edge cases directly from the dashboard:
  - `normal` — Baseline winter conditions
  - `smog_spike` — Severe AQI spike (e.g., AQI 412)
  - `station_offline` — Primary monitoring station outage (confidence degradation)
  - `cold_wave` — Rapid temperature drop (e.g., 4°C)

---

## Architecture

```text
┌───────────────────────────┐       HTTPS       ┌──────────────────────────┐
│  React + Tailwind (Vite)  │ ────────────────► │   Amazon API Gateway     │
│      AWS Amplify          │                   │    (REST API / Prod)     │
└───────────────────────────┘                   └────────────┬─────────────┘
                                                             │
┌───────────────────────────┐                                ▼
│   Amazon EventBridge      │                   ┌──────────────────────────┐
│   (Every 30 Minutes)      │ ────────────────► │   AWS Lambda (Python)    │
└───────────────────────────┘                   │  app.py / monitor.py     │
                                                │   + Strands Agents       │
                                                │       (agent.py)         │
                                                └───────┬──────────┬───────┘
                                                        │          │
                                      Read / Write State│          │Publish Alerts
                                                        ▼          ▼
                                                ┌──────────────┐ ┌──────────────┐
                                                │   Amazon     │ │   Amazon     │
                                                │  DynamoDB    │ │     SNS      │
                                                │(WinterGuard  │ │(WinterGuard  │
                                                │   State)     │ │   Alerts)    │
                                                └──────────────┘ └──────────────┘
