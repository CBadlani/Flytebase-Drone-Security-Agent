
import streamlit as st
from pathlib import Path
import uuid
import json

from src.frame_extractor import extract_frames
from src.frame_analyzer import analyze_multiple_frames
from src.database import (
    create_database,
    get_all_alerts,
    search_frames
)


def display_description(description):
    try:
        details = json.loads(description) if isinstance(description, str) else description

        st.write("**Activities:**", ", ".join(details.get("activities", [])))
        st.write("**Location:**", details.get("location", "Not specified"))
        st.write("**Security Concerns:**")

        for concern in details.get("security_concerns", []):
            st.write("- ", concern)

    except (json.JSONDecodeError, AttributeError, TypeError):
        st.write("**Description:**", description)


# INITIALIZE DATABASE

create_database()


# PAGE CONFIGURATION

st.set_page_config(
    page_title="Drone Security Agent",
    page_icon="🚁",
    layout="wide"
)

st.title("🚁 Drone Security Analyst Agent")

st.write("Upload an image or video for security analysis.")


# VIDEO UPLOAD SECTION

uploaded_file = st.file_uploader(
    "Upload Image or Video",
    type=["jpg", "jpeg", "png", "mp4", "avi", "mov"]
)

if uploaded_file is not None:

    st.success("File uploaded successfully!")

    if uploaded_file.type.startswith("image"):

        st.image(uploaded_file, caption="Uploaded Image")

    elif uploaded_file.type.startswith("video"):

        st.video(uploaded_file)

        if st.button("Analyze Video"):

            upload_folder = Path("data/uploads")
            upload_folder.mkdir(parents=True, exist_ok=True)

            video_id = uuid.uuid4().hex[:8]

            video_path = upload_folder / f"{video_id}_{uploaded_file.name}"
            video_path.write_bytes(uploaded_file.getbuffer())

            try:

                frames_folder = Path("data/frames") / video_id

                frames = extract_frames(
                    video_path,
                    frames_folder,
                    interval=5
                )

                st.success(f"{len(frames)} frames extracted!")

                # SIMULATED DRONE TELEMETRY

                st.subheader("🚁 Simulated Drone Telemetry")

                telemetry_time = st.text_input(
                    "Drone Start Time (HH:MM)",
                    value="00:01"
                )

                drone_location = st.text_input(
                    "Drone Location",
                    value="Main Gate"
                )

                with st.spinner("Gemini is analyzing video frames..."):

                    analyze_multiple_frames(
                        frames,
                        video_id,
                        telemetry_time=telemetry_time,
                        drone_location=drone_location
                    )

                st.success("Video analysis completed successfully!")

                st.write("**Drone Time:**", telemetry_time)
                st.write("**Drone Location:**", drone_location)

                for frame in frames:

                    st.image(
                        frame["image_path"],
                        caption=f"Timestamp: {frame['timestamp']} seconds",
                        width=350
                    )

                st.write("Video ID:", video_id)

            except Exception as e:

                st.error(f"Analysis failed: {e}")


# GET DATABASE RECORDS

frames = search_frames()
alerts = get_all_alerts()


# SECURITY DASHBOARD

st.divider()

st.header("🛡️ Security Alerts Dashboard")


high_alerts = [
    alert for alert in alerts
    if alert[6] == "High"
]

medium_alerts = [
    alert for alert in alerts
    if alert[6] == "Medium"
]


# DASHBOARD METRICS

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Frames", len(frames))
col2.metric("Total Alerts", len(alerts))
col3.metric("High Alerts", len(high_alerts))
col4.metric("Medium Alerts", len(medium_alerts))


# DISPLAY SECURITY ALERTS

st.subheader("Recent Security Alerts")

if alerts:

    for alert in reversed(alerts):

        alert_id = alert[0]
        video_id = alert[1]
        frame_id = alert[2]
        timestamp = alert[3]
        alert_type = alert[4]
        message = alert[5]
        severity = alert[6]

        with st.expander(
            f"{severity} | {alert_type} | {timestamp} sec"
        ):

            st.write("**Alert ID:**", alert_id)
            st.write("**Video ID:**", video_id)
            st.write("**Frame ID:**", frame_id)
            st.write("**Timestamp:**", timestamp, "seconds")
            st.write("**Alert Type:**", alert_type)
            st.write("**Message:**", message)
            st.write("**Severity:**", severity)

            matching_frame = next(
                (
                    frame for frame in frames
                    if frame[0] == frame_id
                ),
                None
            )

            if matching_frame:

                image_path = matching_frame[3]

                if image_path and Path(image_path).exists():

                    st.image(
                        image_path,
                        caption="Related Video Frame",
                        width=350
                    )

                else:

                    st.warning("Related frame image not found.")

else:

    st.info("No security alerts generated yet.")


# FRAME SEARCH SECTION

st.divider()

st.header("🔍 Search Video Frames")

search_object = st.text_input(
    "Search by Object",
    placeholder="Example: Person, Truck, Car"
)

col1, col2 = st.columns(2)

with col1:

    start_time = st.number_input(
        "Start Time (seconds)",
        min_value=0.0,
        value=0.0
    )

with col2:

    end_time = st.number_input(
        "End Time (seconds)",
        min_value=0.0,
        value=100.0
    )


if st.button("Search Frames"):

    if start_time > end_time:

        st.error("Start time cannot be greater than end time.")

    else:

        results = search_frames(
            object_name=search_object.strip() or None,
            start_time=start_time,
            end_time=end_time
        )

        st.write(f"Found {len(results)} matching frames.")

        if results:

            for frame in results:

                frame_id = frame[0]
                frame_number = frame[1]
                timestamp = frame[2]
                image_path = frame[3]
                description = frame[4]
                detected_objects = frame[5]
                video_id = frame[6]

                with st.expander(
                    f"Frame {frame_number} | {timestamp} seconds"
                ):

                    st.write("**Frame ID:**", frame_id)
                    st.write("**Video ID:**", video_id)
                    st.write("**Timestamp:**", timestamp, "seconds")
                    st.write("**Detected Objects:**", detected_objects)
                    display_description(description)

                    if image_path and Path(image_path).exists():

                        st.image(
                            image_path,
                            caption=f"Frame {frame_number}",
                            width=400
                        )

                    else:

                        st.warning("Frame image file not found.")

        else:

            st.warning("No matching frames found.")


# DETECTED FRAMES SECTION

st.divider()

st.subheader("📹 Indexed Video Frames")

if frames:

    for frame in reversed(frames):

        frame_id = frame[0]
        frame_number = frame[1]
        timestamp = frame[2]
        image_path = frame[3]
        description = frame[4]
        detected_objects = frame[5]
        video_id = frame[6]

        with st.expander(
            f"Frame {frame_number} | {timestamp} seconds"
        ):

            st.write("**Frame ID:**", frame_id)
            st.write("**Video ID:**", video_id)
            st.write("**Timestamp:**", timestamp, "seconds")
            st.write("**Detected Objects:**", detected_objects)
            display_description(description)

            if image_path and Path(image_path).exists():

                st.image(
                    image_path,
                    caption=f"Indexed Frame {frame_number}",
                    width=400
                )

            else:

                st.warning("Frame image file not found.")

else:

    st.info("No video frames indexed yet.")
