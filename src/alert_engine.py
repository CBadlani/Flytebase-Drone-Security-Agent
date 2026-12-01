
# import json
# from datetime import datetime

# from src.database import insert_alert


# def generate_alerts(analysis, video_id, frame_id, timestamp, telemetry_time=None):

#     alerts = []

#     # Convert Gemini JSON string into Python dictionary
#     if isinstance(analysis, str):
#         analysis = json.loads(analysis)

#     objects = analysis.get("objects", [])
#     security_concerns = analysis.get("security_concerns", [])

#     detected_objects = [
#         obj.get("name", "").lower()
#         for obj in objects
#     ]

#     # RULE 1: Weapon detection
#     weapons = [
#         "firearm",
#         "rifle",
#         "gun",
#         "pistol",
#         "weapon"
#     ]

#     detected_weapons = [
#         weapon for weapon in weapons
#         if weapon in detected_objects
#     ]

#     if detected_weapons:

#         alerts.append({
#             "alert_type": "Weapon Detected",
#             "message": f"Weapon detected: {', '.join(detected_weapons)}",
#             "severity": "High"
#         })

#     # RULE 2: Person detected at midnight
#     if telemetry_time:

#         try:
#             event_time = datetime.strptime(
#                 telemetry_time, "%H:%M"
#             ).time()

#             person_detected = "person" in detected_objects

#             if person_detected and (
#                 event_time.hour >= 0 and event_time.hour < 5
#             ):

#                 alerts.append({
#                     "alert_type": "Person Detected at Night",
#                     "message": f"Person detected at {telemetry_time}",
#                     "severity": "High"
#                 })

#         except ValueError:
#             print("Invalid telemetry time format. Use HH:MM.")

#     # RULE 3: Other security concerns
#     if security_concerns:

#         alerts.append({
#             "alert_type": "Security Concern",
#             "message": "; ".join(security_concerns),
#             "severity": "Medium"
#         })

#     # Save alerts in SQLite
#     for alert in alerts:

#         insert_alert(
#             video_id=video_id,
#             frame_id=frame_id,
#             timestamp=timestamp,
#             alert_type=alert["alert_type"],
#             message=alert["message"],
#             severity=alert["severity"]
#         )

#     return alerts



import json
from datetime import datetime

from src.database import insert_alert


def generate_alerts(
    analysis,
    video_id,
    frame_id,
    timestamp,
    telemetry_time=None
):

    alerts = []

    if isinstance(analysis, str):
        analysis = json.loads(analysis)

    objects = analysis.get("objects", [])
    security_concerns = analysis.get("security_concerns", [])

    detected_objects = [
        obj.get("name", "").lower()
        for obj in objects
    ]

    # Get drone location from telemetry
    telemetry = analysis.get("telemetry", {})
    drone_location = telemetry.get("location", "Unknown Location")

    # RULE 1: Weapon Detection
    weapons = ["firearm", "rifle", "gun", "pistol", "weapon"]

    detected_weapons = [
        weapon for weapon in weapons
        if weapon in detected_objects
    ]

    if detected_weapons:
        alerts.append({
            "alert_type": "Weapon Detected",
            "message": f"Weapon detected: {', '.join(detected_weapons)}",
            "severity": "High"
        })

    # RULE 2: Person Detected at Night
    if telemetry_time:

        try:
            event_time = datetime.strptime(
                telemetry_time,
                "%H:%M"
            ).time()

            person_detected = "person" in detected_objects

            if person_detected and event_time.hour < 5:

                alerts.append({
                    "alert_type": "Person Detected at Night",
                    "message": (
                        f"Person detected at {drone_location} "
                        f"at {telemetry_time}"
                    ),
                    "severity": "High"
                })

        except ValueError:
            print("Invalid telemetry time format. Use HH:MM.")

    # RULE 3: General Security Concern
    if security_concerns:

        alerts.append({
            "alert_type": "Security Concern",
            "message": "; ".join(security_concerns),
            "severity": "Medium"
        })

    # Save alerts in database
    for alert in alerts:

        insert_alert(
            video_id=video_id,
            frame_id=frame_id,
            timestamp=timestamp,
            alert_type=alert["alert_type"],
            message=alert["message"],
            severity=alert["severity"]
        )

    return alerts
