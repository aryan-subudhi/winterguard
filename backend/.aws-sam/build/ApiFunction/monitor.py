from app import _run_evaluation, _seed_demo_readings

def lambda_handler(event, context):
    """Scheduled EventBridge monitor that evaluates winter conditions every 30 minutes."""
    readings = _seed_demo_readings("normal")
    decision = _run_evaluation("demo", readings)
    return {
        "status": "ok",
        "risk_level": decision.get("risk_level"),
        "should_alert": decision.get("should_alert"),
    }
