# WinterGuard

Agentic winter safety guardian for elderly parents living alone in India, built for **WeMakeDevs Winter Hacks (Bharat Builds Tour — Event 03)** on AWS.

## Features
- **Patchy-Data Reasoning Engine (`backend/src/agent.py`)**: Computes a confidence-weighted risk level (`SAFE`, `CAUTION`, `CRITICAL`) by penalizing stale (>60 min) or distant (>8 km) stations and gracefully switching to backup sensors when a primary station goes offline.
- **Anti-Spam Alert Cooldown**: Suppresses duplicate alerts unless the risk level escalates.
- **Live Simulation / Chaos Panel (`frontend/src/components/ChaosPanel.jsx`)**: Inject edge cases (`normal`, `smog_spike`, `station_offline`, `cold_wave`) to test agent reasoning live.
- **AWS-Native Architecture**: AWS SAM (`template.yaml`), API Gateway, Lambda, DynamoDB, EventBridge (30-min scheduled checks), SNS alerts, and Strands Agents integration.

## Quick Start

### 1. Backend (Local Test)
```powershell
cd backend/src
python -c "from agent import evaluate_readings; import json; print(json.dumps(evaluate_readings([{'source_station':'Lodhi Rd','distance_km':2.1,'staleness_mins':195,'aqi':0,'temp_c':0,'status':'offline'},{'source_station':'Okhla','distance_km':11.2,'staleness_mins':95,'aqi':318,'temp_c':11,'status':'online'}], {'aqi_threshold':200,'temp_min_c':8}, None), indent=2))"
```

### 2. Backend (Deploy to AWS)
```powershell
cd backend
sam build
sam deploy --guided
```
Copy the `ApiUrl` output (without trailing slash) for the frontend.

### 3. Frontend
```powershell
cd frontend
npm install
# Create .env with: VITE_API_URL=<your-api-url>
npm run dev
```

To deploy live, connect the `frontend/` folder to **AWS Amplify Hosting**.
