import html
import os
import tempfile
import time
from collections import deque

import cv2
import numpy as np
import pandas as pd
import streamlit as st
from scipy.optimize import linear_sum_assignment
from ultralytics import YOLO

# ------------------------------------------------------------------
# PAGE CONFIG & MINIMAL CUSTOM STYLES
# ------------------------------------------------------------------
st.set_page_config(
    page_title="CodeAlpha | Object Detection & Tracking",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
.block-container {
    padding-top: 1.25rem;
    padding-bottom: 2rem;
    max-width: 1280px;
}

/* Hero header */
.hero-card {
    padding: 20px 26px;
    border-radius: 16px;
    background: linear-gradient(90deg, #4f46e5 0%, #06b6d4 100%);
    margin-bottom: 18px;
    box-shadow: 0 10px 30px rgba(15, 23, 42, 0.35);
}
.hero-card h1 {
    margin: 0;
    font-size: 1.85rem;
    font-weight: 700;
    color: #ffffff;
    letter-spacing: -0.02em;
}
.hero-card p {
    margin: 6px 0 0 0;
    font-size: 0.95rem;
    color: #e0f2fe;
}

/* Control bar buttons */
.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 44px;
    border: 1px solid #2b3970;
    background: #141c3a;
    color: #e8ecf8;
    transition: transform 0.12s ease, filter 0.12s ease, border-color 0.12s ease;
}
.stButton > button:hover:not(:disabled) {
    border-color: #38bdf8;
    filter: brightness(1.12);
    transform: translateY(-1px);
}
.stButton > button[kind="primary"] {
    border: none;
    background: linear-gradient(90deg, #4f46e5 0%, #06b6d4 100%);
    color: #ffffff;
}
.stButton > button:disabled {
    opacity: 0.45;
}

/* Status badge */
.status-row {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    height: 44px;
}
.status-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 7px 14px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 0.06em;
}
.status-live {
    background: rgba(6, 78, 59, 0.9);
    color: #6ee7b7;
    border: 1px solid #10b981;
}
.status-stopped {
    background: rgba(76, 29, 36, 0.85);
    color: #fda4af;
    border: 1px solid #e11d48;
}

/* Metric cards */
.metric-card {
    background: #141c3a;
    border: 1px solid #243063;
    border-radius: 14px;
    padding: 16px 14px;
    text-align: center;
}
.metric-value {
    font-size: 1.9rem;
    font-weight: 700;
    color: #22d3ee;
    line-height: 1.2;
}
.metric-label {
    margin-top: 4px;
    font-size: 0.78rem;
    color: #9aa7d6;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

/* Empty video stage & dark notice cards */
.empty-stage {
    background: #141c3a;
    border: 1px dashed #334385;
    border-radius: 16px;
    padding: 72px 24px;
    text-align: center;
    margin: 8px 0 14px 0;
}
.empty-stage-icon {
    font-size: 2.2rem;
    margin-bottom: 10px;
}
.empty-stage-title {
    font-size: 1.1rem;
    font-weight: 600;
    color: #e8ecf8;
    margin: 0;
}
.empty-stage-sub {
    font-size: 0.9rem;
    color: #9aa7d6;
    margin: 8px 0 0 0;
}
.notice-card {
    background: #141c3a;
    border: 1px solid #243063;
    border-left: 4px solid #38bdf8;
    border-radius: 12px;
    padding: 12px 16px;
    margin: 10px 0 14px 0;
    color: #e8ecf8;
    font-size: 0.92rem;
}
.notice-warning {
    border-left-color: #f59e0b;
    background: #1c1b2e;
}
.notice-error {
    border-left-color: #f43f5e;
    background: #23162a;
}
.notice-success {
    border-left-color: #10b981;
    background: #10242c;
}
.section-heading {
    margin: 14px 0 8px 0;
    font-size: 1rem;
    font-weight: 600;
    color: #cbd5f5;
}
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="hero-card">
  <h1>🎯 Object Detection &amp; Tracking</h1>
  <p>CodeAlpha AI Internship • Task 4 • YOLOv8 + SORT</p>
</div>
""",
    unsafe_allow_html=True,
)


# ------------------------------------------------------------------
# SORT TRACKER (Kalman Filter + Hungarian Algorithm)
# ------------------------------------------------------------------
def iou_matrix(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Compute pairwise IoU matrix between two (N, 4) and (M, 4) box arrays."""
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)), dtype=np.float32)
    a = np.expand_dims(a, 1)
    b = np.expand_dims(b, 0)
    xx1 = np.maximum(a[..., 0], b[..., 0])
    yy1 = np.maximum(a[..., 1], b[..., 1])
    xx2 = np.minimum(a[..., 2], b[..., 2])
    yy2 = np.minimum(a[..., 3], b[..., 3])
    w = np.maximum(0.0, xx2 - xx1)
    h = np.maximum(0.0, yy2 - yy1)
    inter = w * h
    area_a = np.maximum(0.0, a[..., 2] - a[..., 0]) * np.maximum(0.0, a[..., 3] - a[..., 1])
    area_b = np.maximum(0.0, b[..., 2] - b[..., 0]) * np.maximum(0.0, b[..., 3] - b[..., 1])
    return inter / (area_a + area_b - inter + 1e-9)


def bbox_to_z(box: np.ndarray) -> np.ndarray:
    """Convert [x1, y1, x2, y2] to Kalman state measurement [cx, cy, area, aspect]."""
    w = max(float(box[2] - box[0]), 1e-6)
    h = max(float(box[3] - box[1]), 1e-6)
    return np.array([box[0] + w / 2.0, box[1] + h / 2.0, w * h, w / h], dtype=np.float64).reshape(4, 1)


def x_to_bbox(x: np.ndarray) -> np.ndarray:
    """Convert Kalman state vector [cx, cy, area, aspect, ...] to [x1, y1, x2, y2]."""
    area = max(float(x[2, 0]), 1e-6)
    aspect = max(float(x[3, 0]), 1e-6)
    w = np.sqrt(area * aspect)
    h = area / max(w, 1e-6)
    return np.array(
        [x[0, 0] - w / 2.0, x[1, 0] - h / 2.0, x[0, 0] + w / 2.0, x[1, 0] + h / 2.0],
        dtype=np.float64,
    )


class KalmanBoxTracker:
    """Tracks a single object bounding box with a constant-velocity Kalman filter."""

    count = 0

    def __init__(self, det: np.ndarray, track_id: int | None = None):
        self.F = np.eye(7)
        self.F[0, 4] = self.F[1, 5] = self.F[2, 6] = 1.0
        self.H = np.eye(4, 7)
        self.R = np.diag([1.0, 1.0, 10.0, 10.0])
        self.P = np.diag([10.0, 10.0, 10.0, 10.0, 1e4, 1e4, 1e4])
        self.Q = np.diag([1.0, 1.0, 1.0, 1.0, 0.01, 0.01, 1e-4])

        self.x = np.zeros((7, 1))
        self.x[:4] = bbox_to_z(det[:4])

        if track_id is None:
            KalmanBoxTracker.count += 1
            self.id = KalmanBoxTracker.count
        else:
            self.id = track_id

        self.time_since_update = 0
        self.hits = 1
        self.hit_streak = 1
        self.conf = float(det[4])
        self.cls = int(det[5])

    def predict(self) -> np.ndarray:
        """Advance state one frame and return predicted [x1, y1, x2, y2]."""
        if self.x[6, 0] + self.x[2, 0] <= 0:
            self.x[6, 0] = 0.0
        self.x = self.F @ self.x
        self.P = self.F @ self.P @ self.F.T + self.Q
        if self.time_since_update > 0:
            self.hit_streak = 0
        self.time_since_update += 1
        return x_to_bbox(self.x)

    def update(self, det: np.ndarray) -> None:
        """Update tracker state with matched detection [x1, y1, x2, y2, conf, cls]."""
        self.time_since_update = 0
        self.hits += 1
        self.hit_streak += 1
        self.conf = float(det[4])
        self.cls = int(det[5])

        z = bbox_to_z(det[:4])
        y = z - self.H @ self.x
        S = self.H @ self.P @ self.H.T + self.R
        K = self.P @ self.H.T @ np.linalg.inv(S)
        self.x = self.x + K @ y
        self.P = (np.eye(7) - K @ self.H) @ self.P

    def get_state(self) -> np.ndarray:
        return x_to_bbox(self.x)


class Sort:
    """Simple Online and Realtime Tracking (SORT) multi-object tracker."""

    def __init__(self, max_age: int = 20, min_hits: int = 2, iou_threshold: float = 0.3):
        self.max_age = max_age
        self.min_hits = min_hits
        self.iou_threshold = iou_threshold
        self.trackers: list[KalmanBoxTracker] = []
        self.frame_count = 0
        self._next_id = 1

    def update(self, dets: np.ndarray) -> np.ndarray:
        """Update tracks from Nx6 [x1, y1, x2, y2, conf, cls] -> Mx7 [x1, y1, x2, y2, id, cls, conf]."""
        self.frame_count += 1
        preds = np.array([t.predict() for t in self.trackers]) if self.trackers else np.zeros((0, 4))

        if len(preds):
            valid = ~np.isnan(preds).any(axis=1)
            self.trackers = [t for t, v in zip(self.trackers, valid) if v]
            preds = preds[valid]

        matched, unmatched_dets = [], list(range(len(dets)))
        if len(dets) and len(self.trackers):
            iou = iou_matrix(dets[:, :4], preds)
            row_idx, col_idx = linear_sum_assignment(-iou)
            unmatched_dets = [d for d in range(len(dets)) if d not in row_idx]
            for d, t in zip(row_idx, col_idx):
                if iou[d, t] < self.iou_threshold:
                    unmatched_dets.append(d)
                else:
                    matched.append((d, t))

        for d, t in matched:
            self.trackers[t].update(dets[d])
        for d in unmatched_dets:
            self.trackers.append(KalmanBoxTracker(dets[d], track_id=self._next_id))
            self._next_id += 1

        out = []
        for t in self.trackers:
            if t.time_since_update < 1 and (
                t.hit_streak >= self.min_hits or self.frame_count <= self.min_hits
            ):
                out.append(np.concatenate([t.get_state(), [t.id, t.cls, t.conf]]))

        self.trackers = [t for t in self.trackers if t.time_since_update <= self.max_age]
        return np.array(out, dtype=np.float64) if out else np.zeros((0, 7), dtype=np.float64)


# ------------------------------------------------------------------
# HELPERS & SESSION STATE
# ------------------------------------------------------------------
@st.cache_resource(show_spinner="Loading YOLOv8 model...")
def load_model(name: str) -> YOLO:
    return YOLO(name)


def color_for(idx: int) -> tuple[int, int, int]:
    """Deterministic vibrant BGR color per track or class ID."""
    rng = np.random.RandomState(int(idx) * 7 + 3)
    return tuple(int(v) for v in rng.randint(70, 255, 3))


def draw_label(frame: np.ndarray, x1: int, y1: int, text: str, bg_color: tuple[int, int, int]) -> None:
    """Draw a high-contrast label badge clamped inside frame bounds."""
    (tw, th), baseline = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)
    pad_y = th + baseline + 6
    top = y1 - pad_y if y1 - pad_y >= 0 else y1
    bottom = top + pad_y
    right = min(frame.shape[1] - 1, max(0, x1) + tw + 10)
    left = max(0, x1)

    cv2.rectangle(frame, (left, top), (right, bottom), bg_color, -1)
    luminance = 0.114 * bg_color[0] + 0.587 * bg_color[1] + 0.299 * bg_color[2]
    fg_color = (15, 23, 42) if luminance > 140 else (248, 250, 252)
    cv2.putText(
        frame,
        text,
        (left + 5, bottom - baseline - 3),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        fg_color,
        1,
        cv2.LINE_AA,
    )


def annotate_frame(
    frame: np.ndarray,
    dets: np.ndarray,
    tracker: Sort | None,
    names: dict[int, str],
    use_tracking: bool,
    show_trails: bool,
    show_labels: bool,
    show_conf: bool,
    box_thick: int,
    unique_ids: set[int],
    trails: dict[int, deque],
) -> tuple[np.ndarray, list[dict]]:
    """Run optional SORT association and draw bounding boxes, labels, and trails."""
    h, w = frame.shape[:2]
    rows: list[dict] = []

    if use_tracking and tracker is not None:
        tracks = tracker.update(dets)
        active_ids = {t.id for t in tracker.trackers}
        for stale_id in list(trails.keys()):
            if stale_id not in active_ids:
                del trails[stale_id]

        for x1, y1, x2, y2, tid, cls_id, conf in tracks:
            x1, y1 = max(0, int(x1)), max(0, int(y1))
            x2, y2 = min(w - 1, int(x2)), min(h - 1, int(y2))
            tid, cls_id = int(tid), int(cls_id)
            conf_val = float(conf)
            cls_name = names.get(cls_id, str(cls_id))

            unique_ids.add(tid)
            col = color_for(tid)
            cv2.rectangle(frame, (x1, y1), (x2, y2), col, box_thick)

            if show_labels:
                label = f"ID {tid} | {cls_name}" + (f" {conf_val:.2f}" if show_conf else "")
                draw_label(frame, x1, y1, label, col)

            center = ((x1 + x2) // 2, (y1 + y2) // 2)
            tr = trails.setdefault(tid, deque(maxlen=30))
            tr.append(center)
            if show_trails and len(tr) > 1:
                for i in range(1, len(tr)):
                    cv2.line(frame, tr[i - 1], tr[i], col, 2, cv2.LINE_AA)

            rows.append({"ID": tid, "Class": cls_name, "Confidence": round(conf_val, 2)})
    else:
        for x1, y1, x2, y2, conf, cls_id in dets:
            x1, y1 = max(0, int(x1)), max(0, int(y1))
            x2, y2 = min(w - 1, int(x2)), min(h - 1, int(y2))
            cls_id = int(cls_id)
            conf_val = float(conf)
            cls_name = names.get(cls_id, str(cls_id))

            col = color_for(cls_id)
            cv2.rectangle(frame, (x1, y1), (x2, y2), col, box_thick)

            if show_labels:
                label = cls_name + (f" {conf_val:.2f}" if show_conf else "")
                draw_label(frame, x1, y1, label, col)

            rows.append({"ID": "-", "Class": cls_name, "Confidence": round(conf_val, 2)})

    return frame, rows


def open_capture(source: str, cam_index: int, video_path: str | None, pos: int) -> cv2.VideoCapture:
    """Open webcam or video file and seek to the saved frame position if resuming."""
    if source == "Webcam":
        cap = cv2.VideoCapture(int(cam_index))
        if not cap.isOpened() and hasattr(cv2, "CAP_DSHOW"):
            cap.release()
            cap = cv2.VideoCapture(int(cam_index), cv2.CAP_DSHOW)
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        return cap

    cap = cv2.VideoCapture(video_path or "")
    if cap.isOpened() and pos > 0:
        cap.set(cv2.CAP_PROP_POS_FRAMES, pos)
    return cap


def render_notice(kind: str, message: str) -> None:
    """Render a dark-themed status notice without light-on-light contrast issues."""
    css_class = {
        "warning": "notice-card notice-warning",
        "error": "notice-card notice-error",
        "success": "notice-card notice-success",
    }.get(kind, "notice-card")
    st.markdown(f'<div class="{css_class}">{html.escape(message)}</div>', unsafe_allow_html=True)


def init_state(key: str, default) -> None:
    if key not in st.session_state:
        st.session_state[key] = default


def reset_tracking_state(clear_snaps: bool = False) -> None:
    """Reset active tracking state, trails, frame buffer, and counters."""
    st.session_state.running = False
    st.session_state.unique_ids = set()
    st.session_state.tracker = None
    st.session_state.trails = {}
    st.session_state.last_frame = None
    st.session_state.last_rows = []
    st.session_state.last_fps = 0.0
    st.session_state.pos = 0
    if clear_snaps:
        st.session_state.snaps = 0
    KalmanBoxTracker.count = 0


init_state("running", False)
init_state("unique_ids", set())
init_state("tracker", None)
init_state("trails", {})
init_state("last_frame", None)
init_state("last_rows", [])
init_state("last_fps", 0.0)
init_state("pos", 0)
init_state("snaps", 0)
init_state("video_path", None)
init_state("video_sig", None)
init_state("last_source", None)
init_state("notice", None)


# ------------------------------------------------------------------
# SIDEBAR CONTROLS
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Input Source")
    source = st.radio("Source Type", ["Webcam", "Upload Video"], label_visibility="collapsed")
    uploaded = None
    cam_index = 0
    if source == "Webcam":
        cam_index = st.number_input("Camera Index", min_value=0, max_value=5, value=0, step=1)
    else:
        uploaded = st.file_uploader("Upload Video File", type=["mp4", "avi", "mov", "mkv"])

    st.divider()
    st.markdown("### Model Settings")
    model_name = st.selectbox("YOLO Model", ["yolov8n.pt", "yolov8s.pt", "yolov8m.pt"])
    conf_thr = st.slider("Confidence Threshold", 0.10, 0.95, 0.40, 0.05)
    iou_thr = st.slider("NMS IoU Threshold", 0.10, 0.95, 0.50, 0.05)

    model = load_model(model_name)
    names = model.names
    chosen = st.multiselect(
        "Class Filter (empty = all)",
        options=list(names.values()),
        default=[],
    )
    chosen_ids = [k for k, v in names.items() if v in chosen] or None

    st.divider()
    st.markdown("### Tracker Settings")
    use_tracking = st.toggle("Enable Tracking (SORT)", value=True)
    max_age = st.slider("Max Age (frames)", 1, 60, 20)
    min_hits = st.slider("Min Hits", 1, 10, 2)

    st.divider()
    st.markdown("### Display Options")
    show_trails = st.checkbox("Show Trails", value=True)
    show_labels = st.checkbox("Show Labels", value=True)
    show_conf = st.checkbox("Show Confidence", value=True)
    box_thick = st.slider("Box Thickness", 1, 6, 2)


# Handle source switch cleanly
if st.session_state.last_source != source:
    if st.session_state.last_source is not None:
        reset_tracking_state(clear_snaps=False)
        st.session_state.notice = None
    st.session_state.last_source = source

# Persist newly uploaded video to a temporary file
if uploaded is not None:
    sig = (uploaded.name, uploaded.size)
    if st.session_state.video_sig != sig:
        old_path = st.session_state.video_path
        if old_path and os.path.exists(old_path):
            try:
                os.remove(old_path)
            except OSError:
                pass
        suffix = os.path.splitext(uploaded.name)[1] or ".mp4"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded.read())
            st.session_state.video_path = tmp.name
        st.session_state.video_sig = sig
        reset_tracking_state(clear_snaps=False)
        st.session_state.notice = ("info", f"Loaded video '{uploaded.name}'. Press Start to run detection.")


# ------------------------------------------------------------------
# CONTROL BAR
# ------------------------------------------------------------------
c1, c2, c3, c4, c_badge = st.columns([1.2, 1.2, 1.2, 1.2, 1.0])
start_clicked = c1.button("▶ Start", type="primary", width="stretch", disabled=st.session_state.running)
stop_clicked = c2.button("⏹ Stop", width="stretch", disabled=not st.session_state.running)
snap_clicked = c3.button("📸 Snapshot", width="stretch")
reset_clicked = c4.button("🔄 Reset", width="stretch")

if reset_clicked:
    reset_tracking_state(clear_snaps=True)
    st.session_state.notice = ("info", "Tracker, trails, and counters have been reset.")

if start_clicked:
    if source == "Upload Video" and not st.session_state.video_path:
        st.session_state.notice = ("warning", "Please upload a video file before pressing Start.")
    else:
        st.session_state.running = True
        st.session_state.notice = None
        if st.session_state.tracker is None:
            st.session_state.tracker = Sort(max_age=max_age, min_hits=min_hits, iou_threshold=0.3)

if stop_clicked:
    st.session_state.running = False
    st.session_state.notice = ("info", "Detection stopped. Press Start to resume.")

if snap_clicked:
    if st.session_state.last_frame is not None:
        os.makedirs("snapshots", exist_ok=True)
        now = time.time()
        fname = f"snapshots/snap_{time.strftime('%Y%m%d_%H%M%S', time.localtime(now))}_{int((now % 1) * 1000):03d}.jpg"
        if cv2.imwrite(fname, st.session_state.last_frame):
            st.session_state.snaps += 1
            st.toast(f"Saved snapshot: {fname}", icon="📸")
            if not st.session_state.running:
                st.session_state.notice = ("success", f"Snapshot saved to {fname}")
        else:
            st.session_state.notice = ("error", f"Failed to write snapshot to {fname}")
    else:
        st.session_state.notice = ("warning", "No frame available yet. Press Start to capture frames first.")

is_live = st.session_state.running
badge_cls = "status-live" if is_live else "status-stopped"
badge_text = "● LIVE" if is_live else "● STOPPED"
c_badge.markdown(
    f'<div class="status-row"><span class="status-badge {badge_cls}">{badge_text}</span></div>',
    unsafe_allow_html=True,
)

if st.session_state.notice and not st.session_state.running:
    n_kind, n_msg = st.session_state.notice
    render_notice(n_kind, n_msg)


# ------------------------------------------------------------------
# METRIC CARDS + VIDEO & TABLE PLACEHOLDERS
# ------------------------------------------------------------------
m1, m2, m3, m4 = st.columns(4)
ph_fps, ph_obj, ph_ids, ph_snap = m1.empty(), m2.empty(), m3.empty(), m4.empty()


def render_metric_card(ph, title: str, value: str | int) -> None:
    ph.markdown(
        f'<div class="metric-card"><div class="metric-value">{value}</div>'
        f'<div class="metric-label">{title}</div></div>',
        unsafe_allow_html=True,
    )


def refresh_cards(fps: float, objs: int) -> None:
    render_metric_card(ph_fps, "FPS", f"{fps:.1f}")
    render_metric_card(ph_obj, "Objects Now", objs)
    render_metric_card(ph_ids, "Unique IDs", len(st.session_state.unique_ids))
    render_metric_card(ph_snap, "Snapshots", st.session_state.snaps)


refresh_cards(st.session_state.last_fps, len(st.session_state.last_rows))

st.write("")
frame_ph = st.empty()
table_heading_ph = st.empty()
table_ph = st.empty()


def render_detections_table(rows: list[dict]) -> None:
    if rows:
        table_heading_ph.markdown('<div class="section-heading">Active Detections</div>', unsafe_allow_html=True)
        table_ph.dataframe(pd.DataFrame(rows), width="stretch", height=210, hide_index=True)
    else:
        table_heading_ph.empty()
        table_ph.empty()


if not st.session_state.running:
    if st.session_state.last_frame is not None:
        frame_ph.image(st.session_state.last_frame, channels="BGR", width="stretch")
        render_detections_table(st.session_state.last_rows)
    else:
        frame_ph.markdown(
            """
            <div class="empty-stage">
              <div class="empty-stage-icon">🎥</div>
              <p class="empty-stage-title">Press Start to begin detection and tracking</p>
              <p class="empty-stage-sub">Choose Webcam or Upload Video in the sidebar, then click Start above.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ------------------------------------------------------------------
# LIVE DETECTION & TRACKING LOOP
# ------------------------------------------------------------------
if st.session_state.running:
    cap = open_capture(source, cam_index, st.session_state.video_path, st.session_state.pos)
    should_rerun = False

    try:
        if not cap.isOpened():
            st.session_state.running = False
            st.session_state.notice = (
                "error",
                "Could not open the selected video source. Check your camera index or uploaded video file.",
            )
            should_rerun = True
        else:
            tracker = st.session_state.tracker
            if tracker is None:
                tracker = Sort(max_age=max_age, min_hits=min_hits, iou_threshold=0.3)
                st.session_state.tracker = tracker
            tracker.max_age = max_age
            tracker.min_hits = min_hits

            prev_time = time.perf_counter()
            fps_ema = st.session_state.last_fps
            frame_iter = 0
            prev_has_rows: bool | None = None

            while cap.isOpened() and st.session_state.running:
                ok, frame = cap.read()
                if not ok:
                    st.session_state.running = False
                    if source == "Upload Video":
                        st.session_state.pos = 0
                        st.session_state.notice = ("success", "Video playback completed. Press Start to replay.")
                    else:
                        st.session_state.notice = ("error", "Webcam stream ended or could not be read.")
                    should_rerun = True
                    break

                if source == "Upload Video":
                    st.session_state.pos += 1

                results = model(
                    frame,
                    conf=conf_thr,
                    iou=iou_thr,
                    classes=chosen_ids,
                    verbose=False,
                )[0]

                if len(results.boxes):
                    xyxy = results.boxes.xyxy.cpu().numpy()
                    conf = results.boxes.conf.cpu().numpy().reshape(-1, 1)
                    cls = results.boxes.cls.cpu().numpy().reshape(-1, 1)
                    dets = np.hstack([xyxy, conf, cls])
                else:
                    dets = np.zeros((0, 6), dtype=np.float32)

                annotated, rows = annotate_frame(
                    frame=frame,
                    dets=dets,
                    tracker=tracker,
                    names=names,
                    use_tracking=use_tracking,
                    show_trails=show_trails,
                    show_labels=show_labels,
                    show_conf=show_conf,
                    box_thick=box_thick,
                    unique_ids=st.session_state.unique_ids,
                    trails=st.session_state.trails,
                )

                now = time.perf_counter()
                inst_fps = 1.0 / max(now - prev_time, 1e-6)
                prev_time = now
                fps_ema = inst_fps if fps_ema == 0.0 else (0.8 * fps_ema + 0.2 * inst_fps)

                cv2.putText(
                    annotated,
                    f"FPS: {fps_ema:.1f}",
                    (12, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (34, 211, 238),
                    2,
                    cv2.LINE_AA,
                )

                st.session_state.last_frame = annotated
                st.session_state.last_rows = rows
                st.session_state.last_fps = fps_ema

                frame_ph.image(annotated, channels="BGR", width="stretch")
                refresh_cards(fps_ema, len(rows))

                has_rows = bool(rows)
                if frame_iter % 3 == 0 or has_rows != prev_has_rows:
                    render_detections_table(rows)
                    prev_has_rows = has_rows

                frame_iter += 1
                time.sleep(0.005)
    finally:
        # Always release capture even when Streamlit interrupts the loop on Stop/Reset/widget reruns
        cap.release()

    if should_rerun:
        st.rerun()
