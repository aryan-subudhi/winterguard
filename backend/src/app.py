import os
import json
import boto3
from datetime import datetime, timezone
from decimal import Decimal
from boto3.dynamodb.conditions import Key
from agent import evaluate_readings

dynamodb = boto3.resource("dynamodb")
sns = boto3.client("sns")
table = dynamodb.Table(os.environ.get("TABLE_NAME", "WinterGuardState"))
TOPIC_ARN = os.environ.get("ALERT_TOPIC_ARN", "")

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
    "Content-Type": "application/json",
}

def _json_default(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError

def _resp(status, body):
    return {
        "statusCode": status,
        "headers": CORS_HEADERS,
        "body": json.dumps(body, default=_json_default),
    }

def _now_iso():
    return datetime.now(timezone.utc).isoformat()

def _seed_demo_readings(mode="normal"):
    """Generates realistic multi-station readings for live demos and chaos testing."""
    presets = {
        "normal": [
            {"source_station": "Lodhi Road CPCB", "distance_km": 2.1, "staleness_mins": 12, "aqi": 145, "temp_c": 14, "status": "online"},
            {"source_station": "RK Puram DPCC", "distance_km": 5.4, "staleness_mins": 18, "aqi": 162, "temp_c": 13, "status": "online"},
        ],
        "smog_spike": [
            {"source_station": "Lodhi Road CPCB", "distance_km": 2.1, "staleness_mins": 8, "aqi": 412, "temp_c": 9, "status": "online"},
            {"source_station": "RK Puram DPCC", "distance_km": 5.4, "staleness_mins": 22, "aqi": 388, "temp_c": 10, "status": "online"},
        ],
        "station_offline": [
            {"source_station": "Lodhi Road CPCB", "distance_km": 2.1, "staleness_mins": 195, "aqi": 0, "temp_c": 0, "status": "offline"},
            {"source_station": "Okhla Industrial", "distance_km": 11.2, "staleness_mins": 95, "aqi": 318, "temp_c": 11, "status": "online"},
        ],
        "cold_wave": [
            {"source_station": "Lodhi Road CPCB", "distance_km": 2.1, "staleness_mins": 10, "aqi": 240, "temp_c": 4, "status": "online"},
            {"source_station": "RK Puram DPCC", "distance_km": 5.4, "staleness_mins": 15, "aqi": 225, "temp_c": 5, "status": "online"},
        ],
    }
    return presets.get(mode, presets["normal"])

def _get_last_decision(user_id):
    res = table.query(
        KeyConditionExpression=Key("pk").eq(f"USER#{user_id}") & Key("sk").begins_with("DECISION#"),
        ScanIndexForward=False,
        Limit=1,
    )
    items = res.get("Items", [])
    return items[0] if items else None

def _run_evaluation(user_id, readings):
    profile = {
        "name": "Papa (Ramesh)",
        "city": "New Delhi",
        "aqi_threshold": 200,
        "temp_min_c": 8,
    }
    last = _get_last_decision(user_id)
    decision = evaluate_readings(readings, profile, last)
    ts = _now_iso()

    item = {
        "pk": f"USER#{user_id}",
        "sk": f"DECISION#{ts}",
        "timestamp": ts,
        **decision,
        "readings": readings,
    }
    table.put_item(Item=json.loads(json.dumps(item), parse_float=Decimal))

    if decision.get("should_alert") and TOPIC_ARN:
        try:
            sns.publish(
                TopicArn=TOPIC_ARN,
                Subject=f"WinterGuard [{decision['risk_level']}]",
                Message=decision["parent_message"],
            )
        except Exception:
            pass

    return item

def lambda_handler(event, context):
    method = event.get("httpMethod", "")
    path = event.get("path", "")
    params = event.get("queryStringParameters") or {}
    user_id = params.get("userId", "demo")

    if method == "OPTIONS":
        return _resp(200, {"ok": True})

    if path == "/dashboard" and method == "GET":
        last = _get_last_decision(user_id)
        if not last:
            last = _run_evaluation(user_id, _seed_demo_readings("normal"))
        return _resp(200, {"user_id": user_id, "latest_decision": last})

    if path == "/history" and method == "GET":
        res = table.query(
            KeyConditionExpression=Key("pk").eq(f"USER#{user_id}") & Key("sk").begins_with("DECISION#"),
            ScanIndexForward=False,
            Limit=10,
        )
        return _resp(200, {"history": res.get("Items", [])})

    if path == "/simulate" and method == "POST":
        body = json.loads(event.get("body") or "{}")
        mode = body.get("mode", "normal")
        readings = _seed_demo_readings(mode)
        decision = _run_evaluation(user_id, readings)
        return _resp(200, {"mode": mode, "decision": decision})

    if path == "/evaluate" and method == "POST":
        body = json.loads(event.get("body") or "{}")
        readings = body.get("readings") or _seed_demo_readings("normal")
        decision = _run_evaluation(user_id, readings)
        return _resp(200, {"decision": decision})

    return _resp(404, {"error": f"Route not found: {method} {path}"})
