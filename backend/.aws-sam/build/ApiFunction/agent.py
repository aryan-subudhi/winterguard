import os
import json

SYSTEM_PROMPT = """
You are WinterGuard, an autonomous winter safety guardian for elderly parents living alone in India.
Given nearby AQI/weather station readings (which may be stale, distant, or offline) and the parent's health thresholds:

1. Compute a weighted risk level (SAFE, CAUTION, or CRITICAL) and a confidence score (0-100).
   - Penalize readings older than 60 minutes or further than 8 km.
   - If the primary station is offline, explicitly note that you switched to a backup station or trend estimate.
2. Decide whether to send an alert RIGHT NOW based on alert cooldown (avoid alert fatigue).
3. Draft a calm, warm, crystal-clear message (max 2 sentences, simple English) telling the parent what to do right now AND the safest upcoming window for outdoor activity.

Return ONLY valid JSON:
{
  "risk_level": "SAFE | CAUTION | CRITICAL",
  "confidence": 0-100,
  "should_alert": true | false,
  "reasoning_steps": ["step 1", "step 2", "step 3"],
  "parent_message": "...",
  "caregiver_summary": "...",
  "recommended_window": "..."
}
"""

def _heuristic_fallback(readings, profile, last_decision):
    """Reliable weighted reasoning engine for patchy sensor data."""
    reasoning = []
    valid_readings = [r for r in readings if r.get("status") != "offline"]

    if not valid_readings:
        return {
            "risk_level": "CAUTION",
            "confidence": 30,
            "should_alert": False,
            "reasoning_steps": [
                "All nearby stations are currently offline or unreachable.",
                "Lowering confidence to 30% and withholding SMS alert to avoid false alarms."
            ],
            "parent_message": "Sensor updates are temporarily delayed. Please stay indoors if you see visible haze and check back shortly.",
            "caregiver_summary": "All sensors offline; monitoring paused for false-alarm protection.",
            "recommended_window": "Pending fresh station data"
        }

    total_weight = 0.0
    weighted_aqi = 0.0
    min_temp = 99.0
    confidence = 100

    for r in valid_readings:
        age = r.get("staleness_mins", 0)
        dist = r.get("distance_km", 1.0)
        w = 1.0 / (1.0 + (age / 60.0) + (dist / 10.0))
        weighted_aqi += r["aqi"] * w
        total_weight += w
        min_temp = min(min_temp, r.get("temp_c", 15))

        if age > 60:
            confidence -= 20
            reasoning.append(f"{r['source_station']} is stale ({age}m old) — down-weighted.")
        if dist > 8:
            confidence -= 10
            reasoning.append(f"{r['source_station']} is distant ({dist} km away) — down-weighted.")

    offline_count = len(readings) - len(valid_readings)
    if offline_count > 0:
        confidence -= 15 * offline_count
        reasoning.append(f"{offline_count} primary station(s) offline — switched to backup sensor(s).")

    avg_aqi = round(weighted_aqi / total_weight)
    confidence = max(25, min(98, confidence))
    aqi_thresh = profile.get("aqi_threshold", 200)
    temp_thresh = profile.get("temp_min_c", 8)

    if avg_aqi >= aqi_thresh + 120 or min_temp <= temp_thresh - 3:
        risk_level = "CRITICAL"
        window = "1:30 PM – 3:00 PM (peak warmth & dispersion)"
        parent_msg = f"Air quality is hazardous (AQI ~{avg_aqi}) and it's {min_temp}°C outside. Please keep windows closed and skip the morning walk; {window} looks safer."
    elif avg_aqi >= aqi_thresh or min_temp <= temp_thresh:
        risk_level = "CAUTION"
        window = "12:30 PM – 3:30 PM"
        parent_msg = f"Moderate-to-poor winter haze (AQI ~{avg_aqi}, {min_temp}°C). Consider a light indoor walk now, or step out between {window}."
    else:
        risk_level = "SAFE"
        window = "Now through 5:00 PM"
        parent_msg = f"Air and temperature look comfortable right now (AQI ~{avg_aqi}, {min_temp}°C). A short walk is safe."

    reasoning.append(f"Computed confidence-weighted AQI: {avg_aqi} | Min Temp: {min_temp}°C.")

    should_alert = False
    if risk_level in ("CAUTION", "CRITICAL"):
        last_risk = (last_decision or {}).get("risk_level")
        if last_risk != risk_level:
            should_alert = True
            reasoning.append(f"Risk escalated ({last_risk or 'NONE'} → {risk_level}) — triggering proactive SNS alert.")
        else:
            reasoning.append(f"Risk remains {risk_level} — alert suppressed by cooldown to prevent spam.")
    else:
        reasoning.append("Conditions are safe — no alert needed.")

    return {
        "risk_level": risk_level,
        "confidence": confidence,
        "should_alert": should_alert,
        "reasoning_steps": reasoning,
        "parent_message": parent_msg,
        "caregiver_summary": f"{risk_level} (AQI ~{avg_aqi}, {min_temp}°C) | Confidence: {confidence}%",
        "recommended_window": window
    }

def evaluate_readings(readings, profile, last_decision=None):
    """
    Runs the Strands Agent if USE_MOCK_LLM is false, otherwise uses the deterministic
    weighted reasoning fallback for zero-latency, zero-failure demos.
    """
    if os.getenv("USE_MOCK_LLM", "true").lower() == "false":
        try:
            from strands import Agent
            agent = Agent(system_prompt=SYSTEM_PROMPT)
            payload = json.dumps({
                "profile": profile,
                "readings": readings,
                "last_decision": last_decision
            })
            raw = str(agent(f"Evaluate this situation and return ONLY valid JSON:\n{payload}"))
            return json.loads(raw)
        except Exception as e:
            result = _heuristic_fallback(readings, profile, last_decision)
            result["reasoning_steps"].append(f"LLM fallback engaged ({type(e).__name__}).")
            return result

    return _heuristic_fallback(readings, profile, last_decision)
