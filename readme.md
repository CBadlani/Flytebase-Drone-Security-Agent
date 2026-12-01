# Drone Security Analyst Agent

## Project Overview

The Drone Security Analyst Agent is a prototype designed to analyze drone-captured video footage and identify security-related activities around a monitored property.

The system uses computer vision and Google's Gemini Vision model to analyze extracted video frames, identify objects and activities, store frame-level information, and generate security alerts based on predefined rules.

## Key Features

- **Video Upload:** Upload recorded drone footage for analysis.
- **Frame Extraction:** Extract video frames at regular intervals using OpenCV.
- **AI-Based Frame Analysis:** Use Gemini Vision to identify objects, activities, locations, and potential security concerns.
- **Telemetry Simulation:** Associate frames with simulated drone time and location.
- **Security Alerts:** Generate alerts for selected security conditions, including person detection during midnight hours.
- **Frame Indexing:** Store analyzed frames and detected objects in an SQLite database.
- **Search:** Search indexed frames by detected objects.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| User Interface | Streamlit |
| AI Vision Model | Google Gemini |
| Video Processing | OpenCV |
| Image Processing | Pillow |
| Database | SQLite |
| Configuration | python-dotenv |

## Project Workflow

1. User uploads a drone video.
2. OpenCV extracts frames at regular intervals.
3. Extracted frames are sent to Gemini Vision for analysis.
4. AI identifies objects, activities, and security concerns.
5. Simulated telemetry time and location are associated with each frame.
6. Frame information is stored in SQLite.
7. The alert engine evaluates predefined security rules.
8. Users can view alerts and search indexed frames.

## Project Structure

```text
Drone-Security-Agent/
│
├── app.py
├── src/
│   ├── frame_extractor.py
│   ├── frame_analyzer.py
│   ├── database.py
│   └── alert_engine.py
│
├── data/
│   ├── uploads/
│   ├── frames/
│   └── security.db
│
├── tests/
├── docs/
├── .env
├── .gitignore
└── README.md
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone YOUR_PRIVATE_REPOSITORY_URL
cd Drone-Security-Agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install streamlit opencv-python google-genai python-dotenv pillow pytest
```

### 5. Configure the API key

Create a `.env` file in the project root:

```text
GEMINI_API_KEY=your_gemini_api_key
```

### 6. Run the application

```bash
streamlit run app.py
```

## Security Alert Rules

The prototype currently includes predefined rules such as:

- Weapon detection.
- Person detection during midnight hours (00:00–04:59).
- General security concerns identified during AI frame analysis.

## Database

SQLite stores frame-level information, including:

- Frame number
- Video timestamp
- Image path
- AI-generated description
- Detected objects
- Video ID

Security alerts are stored separately with their associated frame information.

## Limitations

- This is a prototype using uploaded video footage and simulated drone telemetry.
- It does not connect to or control a physical drone.
- AI-generated detections may be inaccurate and require human verification.
- Alert rules are predefined and are not a replacement for professional security monitoring.

## Future Improvements

- Real-time drone telemetry integration.
- Improved object tracking across multiple frames.
- Video summarization.
- Natural-language search and follow-up questions.
- More advanced security event detection.

## AI Usage

Google Gemini Vision is used for frame-level visual analysis. AI-generated descriptions are processed by Python logic to index detected objects and evaluate security alert rules.