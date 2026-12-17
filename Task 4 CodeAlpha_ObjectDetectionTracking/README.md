# CodeAlpha_ObjectDetectionTracking

Real-time **Object Detection & Tracking** dashboard built with **YOLOv8**, **SORT (Kalman Filter + Hungarian Algorithm)**, **OpenCV**, and **Streamlit** for the CodeAlpha AI Internship (Task 4).

## Features
- Real-time detection via **Webcam** or **Uploaded Video** (`mp4`, `avi`, `mov`, `mkv`)
- **YOLOv8** (`yolov8n.pt`, `yolov8s.pt`, `yolov8m.pt`) with configurable confidence, NMS IoU, and class filtering
- **SORT** multi-object tracking with unique IDs, motion trails, `Max Age`, and `Min Hits` controls
- Live metrics (`FPS`, `Objects Now`, `Unique IDs`, `Snapshots`), active detections table, snapshot export to `./snapshots`, resume-on-stop video playback, and full reset

## Project Structure
- `app.py` — Streamlit dashboard, YOLOv8 inference, and SORT tracker
- `.streamlit/config.toml` — Dark theme and minimal toolbar configuration
- `requirements.txt` — Python dependencies

## Setup & Run (Windows)

```powershell
cd CodeAlpha_ObjectDetectionTracking
.\venv\Scripts\Activate.ps1
python -m streamlit run app.py
```

> **Note:** On Windows environments where `streamlit.exe` is blocked by Application Control, always launch the app with `python -m streamlit run app.py`.
