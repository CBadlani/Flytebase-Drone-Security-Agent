
import os
import sys
import json
from datetime import datetime, timedelta

from dotenv import load_dotenv
from google import genai
from PIL import Image

from .database import insert_frame
from .frame_extractor import extract_frames
from .alert_engine import generate_alerts


# Load API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file")


# Connect to Gemini
client = genai.Client(api_key=api_key)


def analyze_image(image_path):

    image = Image.open(image_path)

    prompt = """
    You are a professional drone security analyst.

    Analyze the image carefully and return ONLY valid JSON.

    Follow these rules:
    1. Identify all clearly visible relevant objects.
    2. Include people, cars, trucks, buses, motorcycles,
       bicycles, animals and other relevant objects.
    3. Only include objects that are actually visible.
    4. Never include objects mentioned as absent.
    5. Describe visible activities.
    6. Mention the location of objects in the scene.
    7. Identify possible security concerns.
    8. Do not guess or invent details.

    Return JSON in exactly this structure:

    {
        "objects": [
            {
                "name": "person",
                "count": 1,
                "description": "Person sitting indoors"
            }
        ],
        "activities": [
            "Person sitting"
        ],
        "location": "Center of the image",
        "security_concerns": []
    }
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[prompt, image]
    )

    try:
        raw_response = response.text.strip()

        if raw_response.startswith("```"):
            raw_response = raw_response.replace("```json", "", 1)
            raw_response = raw_response.replace("```", "", 1)
            raw_response = raw_response.rsplit("```", 1)[0]

        result = json.loads(raw_response.strip())

        return result

    except json.JSONDecodeError:
        raise ValueError("Gemini did not return valid JSON")


def calculate_telemetry_time(start_time, frame_timestamp):

    start = datetime.strptime(start_time, "%H:%M")

    frame_time = start + timedelta(seconds=frame_timestamp)

    return frame_time.strftime("%H:%M")


def analyze_multiple_frames(
    frames,
    video_id,
    telemetry_time="00:01",
    drone_location="Main Gate"
):

    for frame in frames:

        print(f"\nAnalyzing Frame {frame['frame_number']}...")
        print(f"Video Timestamp: {frame['timestamp']} seconds")

        # Calculate telemetry time for this frame
        frame_telemetry_time = calculate_telemetry_time(
            telemetry_time,
            frame["timestamp"]
        )

        print("Telemetry Time:", frame_telemetry_time)
        print("Drone Location:", drone_location)

        # Analyze frame using Gemini
        result = analyze_image(frame["image_path"])

        # Add simulated drone telemetry to analysis
        result["telemetry"] = {
            "time": frame_telemetry_time,
            "location": drone_location
        }

        # Extract detected objects
        detected_objects = extract_objects(result)

        # Save frame in database
        frame_id = insert_frame(
            frame_number=frame["frame_number"],
            timestamp=frame["timestamp"],
            image_path=frame["image_path"],
            description=json.dumps(result),
            detected_objects=detected_objects,
            video_id=video_id
        )

        print("Detected Objects:", detected_objects)
        print("Frame ID:", frame_id)

        # Generate security alerts
        alerts = generate_alerts(
            analysis=result,
            video_id=video_id,
            frame_id=frame_id,
            timestamp=frame["timestamp"],
            telemetry_time=frame_telemetry_time
        )

        if alerts:
            for alert in alerts:
                print("SECURITY ALERT:", alert)
        else:
            print("No security alerts.")


def extract_objects(analysis):

    objects = analysis.get("objects", [])

    detected = []

    for obj in objects:

        name = obj.get("name")

        if name:
            detected.append(name.capitalize())

    return ", ".join(detected) if detected else "None"


if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("Please provide a video path.")
        sys.exit(1)

    video_path = sys.argv[1]

    frames = extract_frames(
        video_path,
        "data/frames",
        interval=5
    )

    print(f"\nTotal frames extracted: {len(frames)}")

    analyze_multiple_frames(
        frames,
        video_id="cli_test",
        telemetry_time="00:01",
        drone_location="Main Gate"
    )

    print("\nAll frames analyzed successfully!")
