# 🎯 CodeAlpha_ObjectDetectionTracking

A real-time **Object Detection and Tracking** dashboard built for the **CodeAlpha Artificial Intelligence Internship – Task 4**.

It uses a pre-trained **YOLOv8** model for detection and a **SORT** tracker (Kalman Filter + Hungarian Algorithm) to give every object a unique ID, with the output displayed live through a **Streamlit** interface.

## ✨ Features

- Input from **Webcam** or **uploaded video** (`mp4`, `avi`, `mov`, `mkv`) using OpenCV
- Pre-trained YOLOv8 models: `yolov8n`, `yolov8s`, `yolov8m`
- Per-frame detection with bounding boxes, class labels and confidence scores
- **SORT tracking** with unique tracking IDs and motion trails
- Adjustable settings: confidence threshold, NMS IoU, class filter, Max Age, Min Hits, box thickness
- Live metrics: FPS, objects in frame, unique IDs, snapshots
- Active detections table
- Snapshot export to `./snapshots`
- Start / Stop / Resume / Reset controls

## 🛠️ Technologies Used

- Python
- Ultralytics YOLOv8
- OpenCV
- NumPy, SciPy, Pandas
- Streamlit

## 📁 Project Structure

```
CodeAlpha_ObjectDetectionTracking/
├── app.py                 # Streamlit dashboard, YOLOv8 inference, SORT tracker
├── requirements.txt
├── yolov8n.pt             # Pre-trained YOLOv8 nano weights
├── .streamlit/config.toml # Theme configuration
└── README.md
```

## 🚀 Installation and Run

1. Clone the repository:
   ```bash
   git clone https://github.com/<your-username>/CodeAlpha_ObjectDetectionTracking.git
   cd CodeAlpha_ObjectDetectionTracking
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # Linux / macOS
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the app:
   ```bash
   streamlit run app.py
   ```
5. In the sidebar, choose **Webcam** or **Upload Video**, adjust settings and click **Start**.

## ⚙️ How It Works

1. A frame is read from the webcam or video file using OpenCV.
2. YOLOv8 detects objects and returns boxes, classes and confidence scores.
3. Detections are passed to the SORT tracker. A Kalman Filter predicts each object's next position and the Hungarian Algorithm matches detections to existing tracks using IoU.
4. Boxes, labels and tracking IDs are drawn on the frame and shown in real time.

## 🎛️ Tracker Parameters

| Parameter | Meaning |
|-----------|---------|
| Max Age | Frames a lost track is kept before it is deleted |
| Min Hits | Detections needed before a track is confirmed |
| IoU Threshold | Minimum overlap to match a detection with a track |

## 👤 Author

**Your Name**
CodeAlpha AI Internship – Task 4
LinkedIn: <your-linkedin-link>
