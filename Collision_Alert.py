import cv2
import numpy as np
from ultralytics import YOLO
import time
import os

# =========================
# ⭐ SPEED CONTROL OPTIONS ⭐
# =========================

USE_CONSTANT_SPEED = True
CONSTANT_SPEED_FACTOR = 0.5

USE_DYNAMIC_SPEED = False
SPEED_NO_ALERT = 1.0
SPEED_WARNING = 0.5
SPEED_DANGER = 0.33
SPEED_EMERGENCY = 0.2

USE_FRAME_DUPLICATION = False
DUPLICATE_FRAMES = 2

# =========================
# CONFIGURATION
# =========================
MIN_OBJECT_AREA = 3000
MIN_MOVEMENT = 3
EDGE_MARGIN = 60
STARTUP_FRAMES = 2

# TTC Thresholds (in SECONDS)
EMERGENCY_TTC = 2.5
DANGER_TTC = 5.0
WARNING_TTC = 10.0

LATERAL_SPEED_THRESHOLD = 20

# SMOOTHING
TTC_SMOOTHING_FRAMES = 3

# ALERT PERSISTENCE
ALERT_HOLD_FRAMES = {
    "EMERGENCY":          60,
    "EMERGENCY BRAKE":    75,
    "DANGER":             40,
    "BACKWARD EMERGENCY": 60,
    "BACKWARD DANGER":    40,
    "BACKWARD RISK":      25,
    "WARNING":            25,
    "SIDE WARNING":       20,
    "SAFE":                0,
}
POST_COLLISION_LOCKOUT_FRAMES = 90

# EMERGENCY BRAKE DETECTION
EMERGENCY_BRAKE_MIN_PREV_SPEED = 10
EMERGENCY_BRAKE_AREA_DROP_RATIO = 0.82

# BACKWARD MOVEMENT
BACKWARD_DY_THRESHOLD = 8
BACKWARD_AREA_CHANGE_MIN = 500

# VISUAL SETTINGS
SHOW_GRID = True
SHOW_EXPLANATIONS = True
SHOW_CONFIDENCE = True
SHOW_SPEED_INDICATORS = True
SHOW_COLLISION_REASONS = True             #final output video length is reduced have to work on this
SHOW_PREDICTION_PATH = True
SHOW_SPEED_OVERLAY = True

# VIDEO SETTINGS
RESIZE_OUTPUT = False
OUTPUT_SCALE = 0.5

# =========================
# ⭐ CHANGE YOUR VIDEO PATH HERE
# =========================
VIDEO_PATH = r"C:\AI Based Collision Detection System\dataset\videos\testing\negative\001117.mp4"  # <-- CHANGE THIS

# =========================
# LOAD YOLO MODEL
# =========================
print("Loading YOLO model...")
model = YOLO("yolov8n.pt")
print("✓ Model loaded successfully\n")

video_name = os.path.splitext(os.path.basename(VIDEO_PATH))[0]
output_folder = r"C:\AI Based Collision Detection System\output_videos"
os.makedirs(output_folder, exist_ok=True)
OUTPUT_PATH = os.path.join(output_folder, f"{video_name}_fixed.avi")

cap = cv2.VideoCapture(VIDEO_PATH)

original_fps = cap.get(cv2.CAP_PROP_FPS)
original_fps = original_fps if original_fps > 0 else 30.0
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

if USE_FRAME_DUPLICATION:
    output_fps = original_fps
    speed_method = f"Frame Duplication ({DUPLICATE_FRAMES}x)"
elif USE_DYNAMIC_SPEED:
    output_fps = original_fps * SPEED_NO_ALERT
    speed_method = "Dynamic Speed (changes with alerts)"
else:
    output_fps = original_fps * CONSTANT_SPEED_FACTOR
    speed_method = f"Constant Speed ({1/CONSTANT_SPEED_FACTOR:.1f}x slower)"

if RESIZE_OUTPUT:
    output_width = int(width * OUTPUT_SCALE)
    output_height = int(height * OUTPUT_SCALE)
else:
    output_width = width
    output_height = height

print(f"Input Video Info:")
print(f"  Original FPS: {original_fps}")
print(f"  Output FPS: {output_fps}")
print(f"  Speed Method: {speed_method}")
print(f"  Resolution: {width}x{height}")
print(f"  Total Frames: {total_frames}")
print(f"  Input Duration: {total_frames/original_fps:.2f} seconds")
if not USE_DYNAMIC_SPEED:
    print(f"  Output Duration: {total_frames/output_fps:.2f} seconds")
print()

# =========================
# VIDEO WRITER SETUP
# =========================
print("Setting up video writer...")
fourcc = cv2.VideoWriter_fourcc(*'MJPG')
out = cv2.VideoWriter(OUTPUT_PATH, fourcc, output_fps, (output_width, output_height))

if not out.isOpened():
    print("MJPG failed, trying XVID...")
    fourcc = cv2.VideoWriter_fourcc(*'XVID')
    out = cv2.VideoWriter(OUTPUT_PATH, fourcc, output_fps, (output_width, output_height))
    if not out.isOpened():
        print("❌ FATAL ERROR: Cannot create video writer")
        exit()
    else:
        print("✓ Using XVID codec")
else:
    print("✓ Using MJPG codec")

print(f"\n✓ Output will be saved to: {OUTPUT_PATH}")
print("\n" + "="*60)
print("Starting collision detection processing...")
print("="*60 + "\n")


# =========================
# IoU-based Tracker
# =========================

class Track:
    def __init__(self, tid, bbox, label, area, center, conf):
        self.id          = tid
        self.bbox        = bbox
        self.label       = label
        self.area        = area
        self.center      = center
        self.confidence  = conf
        self.lost        = 0
        self.prev_center = None
        self.prev_area   = None
        self.prev_dist   = 0.0
        self.was_threat  = False
        self.ttc_history = []

    def update(self, bbox, area, center, conf):
        self.prev_center = self.center
        self.prev_area   = self.area
        self.bbox        = bbox
        self.area        = area
        self.center      = center
        self.confidence  = conf
        self.lost        = 0


def compute_iou(boxA, boxB):
    xA = max(boxA[0], boxB[0]); yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2]); yB = min(boxA[3], boxB[3])
    inter = max(0, xB - xA) * max(0, yB - yA)
    if inter == 0:
        return 0.0
    aA = (boxA[2]-boxA[0]) * (boxA[3]-boxA[1])
    aB = (boxB[2]-boxB[0]) * (boxB[3]-boxB[1])
    return inter / (aA + aB - inter + 1e-6)


class IoUTracker:
    IOU_THRESHOLD = 0.20
    MAX_LOST      = 8

    def __init__(self):
        self.tracks = {}
        self._next  = 0

    def update(self, detections):
        for t in self.tracks.values():
            t.lost += 1

        matched_tids = set()
        for bbox, label, area, center, conf in detections:
            best_iou, best_tid = self.IOU_THRESHOLD, None
            for tid, trk in self.tracks.items():
                if tid in matched_tids or trk.label != label:
                    continue
                score = compute_iou(trk.bbox, bbox)
                if score > best_iou:
                    best_iou, best_tid = score, tid

            if best_tid is not None:
                self.tracks[best_tid].update(bbox, area, center, conf)
                matched_tids.add(best_tid)
            else:
                self._next += 1
                self.tracks[self._next] = Track(self._next, bbox, label, area, center, conf)

        for tid in [t for t, trk in self.tracks.items() if trk.lost > self.MAX_LOST]:
            del self.tracks[tid]

        return [t for t in self.tracks.values() if t.lost == 0]


# =========================
# HELPER FUNCTIONS
# =========================

def get_zone(cx, cy, frame_width, frame_height):
    center_x = frame_width // 2
    center_y = frame_height // 2
    zone_w = frame_width // 4
    zone_h = frame_height // 4

    if cx < center_x - zone_w:
        h_zone = "LEFT"
    elif cx > center_x + zone_w:
        h_zone = "RIGHT"
    else:
        h_zone = "CENTER"

    if cy < center_y - zone_h:
        v_zone = "TOP"
    elif cy > center_y + zone_h:
        v_zone = "BOTTOM"
    else:
        v_zone = "MIDDLE"

    if h_zone == "CENTER" and v_zone == "MIDDLE":
        return "FRONT"
    elif v_zone == "TOP":
        return f"{h_zone}-FRONT"
    elif v_zone == "BOTTOM":
        return f"{h_zone}-BACK"
    else:
        return h_zone


def calculate_threat(prev_pos, curr_pos, prev_area, curr_area, fps):
    prev_cx, prev_cy = prev_pos
    curr_cx, curr_cy = curr_pos

    dx = curr_cx - prev_cx
    dy = curr_cy - prev_cy
    distance_moved = np.sqrt(dx**2 + dy**2)

    area_change = curr_area - prev_area

    if area_change > 0:
        ttc_area_frames = curr_area / (area_change + 1e-5)
        ttc_area = ttc_area_frames / max(fps, 1)
    else:
        ttc_area = 9999.0

    approx_collision_dist = np.sqrt(curr_area) * 0.5
    if distance_moved > 0:
        ttc_vel = (approx_collision_dist / distance_moved) / max(fps, 1)
    else:
        ttc_vel = 9999.0

    ttc = max(0.1, min(ttc_area, ttc_vel))
    lateral_speed = abs(dx)
    return ttc, distance_moved, lateral_speed, dx, dy


def is_at_edge(x1, y1, x2, y2, width, height, margin):
    return (x1 < margin or x2 > width - margin or
            y1 < margin or y2 > height - margin)


def get_collision_reason(ttc, dist_moved, lateral_speed, zone, area_change):
    reasons = []
    if ttc < EMERGENCY_TTC:
        reasons.append(f"Rapid approach (TTC:{ttc:.1f}s)")
    elif ttc < DANGER_TTC:
        reasons.append(f"Fast approach (TTC:{ttc:.1f}s)")
    elif ttc < WARNING_TTC:
        reasons.append(f"Approaching (TTC:{ttc:.1f}s)")
    if lateral_speed > LATERAL_SPEED_THRESHOLD:
        reasons.append(f"Lateral movement ({lateral_speed:.0f}px/frame)")
    if dist_moved > 15:
        reasons.append(f"High speed ({dist_moved:.0f}px/frame)")
    if area_change > 800:
        reasons.append(f"Getting closer (+{area_change:.0f}px²)")
    if zone in ["LEFT", "RIGHT"]:
        reasons.append(f"Side zone risk")
    return reasons if reasons else ["Moving object"]


def get_dynamic_speed(highest_threat_state):
    if highest_threat_state in ["EMERGENCY", "EMERGENCY BRAKE"]:
        return SPEED_EMERGENCY
    elif highest_threat_state == "DANGER":
        return SPEED_DANGER
    elif highest_threat_state in ["WARNING", "SIDE WARNING", "BACKWARD RISK"]:
        return SPEED_WARNING
    else:
        return SPEED_NO_ALERT


def draw_prediction_path(frame, curr_pos, dx, dy, color, steps=5):
    if abs(dx) < 2 and abs(dy) < 2:
        return
    cx, cy = curr_pos
    for i in range(1, steps + 1):
        pred_x = int(cx + dx * i * 3)
        pred_y = int(cy + dy * i * 3)
        if 0 <= pred_x < width and 0 <= pred_y < height:
            radius = max(2, 8 - i)
            alpha = max(0.1, 1.0 - (i * 0.15))
            overlay = frame.copy()
            cv2.circle(overlay, (pred_x, pred_y), radius, color, -1)
            cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)


def draw_speed_indicator(frame, current_speed_factor):
    if not SHOW_SPEED_OVERLAY:
        return
    speed_x = 30
    speed_y = height - 50
    overlay = frame.copy()
    cv2.rectangle(overlay, (speed_x - 10, speed_y - 30),
                  (speed_x + 200, speed_y + 10), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
    if current_speed_factor < 1.0:
        speed_text = f"Speed: {1/current_speed_factor:.1f}x SLOWER"
        color = (0, 255, 255)
    elif current_speed_factor > 1.0:
        speed_text = f"Speed: {current_speed_factor:.1f}x FASTER"
        color = (255, 255, 0)
    else:
        speed_text = "Speed: NORMAL"
        color = (0, 255, 0)
    cv2.putText(frame, speed_text, (speed_x, speed_y),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)


def draw_info_panel(frame, alerts, detected_count, processing_fps, frame_id, current_speed, persisted_alerts):
    panel_width = 360
    panel_x = width - panel_width - 10
    panel_y = 120

    overlay = frame.copy()
    cv2.rectangle(overlay, (panel_x, panel_y),
                  (width - 10, panel_y + 490), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

    cv2.putText(frame, "COLLISION DETECTION v2 FIXED", (panel_x + 10, panel_y + 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

    y_offset = panel_y + 50

    if USE_DYNAMIC_SPEED:
        speed_display = f"DYNAMIC: {1/current_speed:.1f}x"
    elif USE_FRAME_DUPLICATION:
        speed_display = f"DUP: {DUPLICATE_FRAMES}x"
    else:
        speed_display = f"SPEED: {1/CONSTANT_SPEED_FACTOR:.1f}x"

    cv2.putText(frame, speed_display, (panel_x + 10, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 200, 0), 2)
    y_offset += 25

    cv2.putText(frame, f"Objects Tracked: {detected_count}",
                (panel_x + 10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    y_offset += 25

    cv2.putText(frame, f"Processing: {processing_fps:.1f} FPS",
                (panel_x + 10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
    y_offset += 35

    cv2.putText(frame, "Alert Thresholds:", (panel_x + 10, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
    y_offset += 22

    cv2.putText(frame, f"EMERGENCY: TTC < {EMERGENCY_TTC}s",
                (panel_x + 10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
    y_offset += 18
    cv2.putText(frame, f"EMRG BRAKE: Sudden stop detected",
                (panel_x + 10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 80, 255), 1)
    y_offset += 18
    cv2.putText(frame, f"DANGER: TTC < {DANGER_TTC}s",
                (panel_x + 10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 165, 255), 1)
    y_offset += 18
    cv2.putText(frame, f"WARNING: TTC < {WARNING_TTC}s",
                (panel_x + 10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
    y_offset += 18
    cv2.putText(frame, f"BACKWARD: Reverse approach",
                (panel_x + 10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 0, 255), 1)
    y_offset += 30

    cv2.putText(frame, "Active Threats:", (panel_x + 10, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
    y_offset += 22

    display_alerts = alerts if alerts else []
    persisted_display = [v for v in persisted_alerts.values() if v['hold_frames_left'] > 0]
    all_display = display_alerts + [a for a in persisted_display if a not in display_alerts]

    if len(all_display) == 0:
        cv2.putText(frame, "None - All Clear", (panel_x + 10, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)
    else:
        for i, alert in enumerate(all_display[:4]):
            is_persisted = alert not in display_alerts
            suffix = " [HELD]" if is_persisted else ""
            alert_text = f"{i+1}. {alert['label']} {alert['zone']}{suffix}"
            color = alert['color'] if not is_persisted else (150, 150, 150)
            cv2.putText(frame, alert_text, (panel_x + 10, y_offset),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.38, color, 1)
            y_offset += 16
            detail_text = f"   {alert['state']} (TTC:{alert['ttc']:.1f}s)"
            cv2.putText(frame, detail_text, (panel_x + 10, y_offset),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.33, (200, 200, 200), 1)
            y_offset += 16
            if 'reasons' in alert and alert['reasons']:
                cv2.putText(frame, f"   • {alert['reasons'][0]}", (panel_x + 10, y_offset),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.28, (180, 180, 180), 1)
                y_offset += 16

    y_offset += 10
    cv2.putText(frame, "Color Legend:", (panel_x + 10, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
    y_offset += 22

    colors_legend = [
        ((0, 255, 0),   "Safe / Detected"),
        ((0, 255, 255), "Warning / Backward Risk"),
        ((0, 165, 255), "Danger"),
        ((0, 0, 255),   "Emergency!"),
        ((0, 50, 255),  "Emergency Brake!"),
        ((150, 0, 255), "Backward Emergency"),
    ]
    for color, label in colors_legend:
        cv2.rectangle(frame, (panel_x + 10, y_offset - 10),
                      (panel_x + 28, y_offset + 4), color, -1)
        cv2.putText(frame, label, (panel_x + 38, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.36, (200, 200, 200), 1)
        y_offset += 18


def draw_movement_arrow(frame, prev_pos, curr_pos, color, thickness=3):
    if prev_pos is None or curr_pos is None:
        return
    distance = np.sqrt((curr_pos[0]-prev_pos[0])**2 + (curr_pos[1]-prev_pos[1])**2)
    if distance > 5:
        cv2.arrowedLine(frame, prev_pos, curr_pos, color, thickness, tipLength=0.4)


def draw_emergency_brake_flash(frame, frame_id):
    if frame_id % 6 < 3:
        h, w = frame.shape[:2]
        cv2.rectangle(frame, (0, 0), (w - 1, h - 1), (0, 0, 255), 20)
        text = "!! EMERGENCY BRAKE !!"
        font_scale = 1.6
        thickness = 4
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_DUPLEX, font_scale, thickness)[0]
        text_x = (w - text_size[0]) // 2
        text_y = h // 2
        cv2.putText(frame, text, (text_x + 3, text_y + 3),
                    cv2.FONT_HERSHEY_DUPLEX, font_scale, (0, 0, 0), thickness + 2)
        cv2.putText(frame, text, (text_x, text_y),
                    cv2.FONT_HERSHEY_DUPLEX, font_scale, (0, 50, 255), thickness)


# =========================
# ALERT PERSISTENCE TRACKER
# =========================
class AlertPersistenceTracker:
    PRIORITY = {
        "EMERGENCY BRAKE":    7,
        "EMERGENCY":          6,
        "BACKWARD EMERGENCY": 5,
        "DANGER":             4,
        "BACKWARD DANGER":    3,
        "WARNING":            2,
        "BACKWARD RISK":      2,
        "SIDE WARNING":       1,
        "SAFE":               0,
    }
    COLLISION_STATES = {"EMERGENCY", "EMERGENCY BRAKE", "BACKWARD EMERGENCY", "DANGER", "BACKWARD DANGER"}

    def __init__(self):
        self.held_alerts = {}
        self.post_collision_lockout = 0
        self.global_highest_state = "SAFE"
        self.global_hold_frames = 0

    def update(self, live_alerts):
        for key in list(self.held_alerts.keys()):
            self.held_alerts[key]['hold_frames_left'] -= 1
            if self.held_alerts[key]['hold_frames_left'] <= 0:
                del self.held_alerts[key]

        for alert in live_alerts:
            key = f"{alert['label']}_{alert['zone']}_{alert.get('track_id', 0)}"
            hold = ALERT_HOLD_FRAMES.get(alert['state'], 15)
            self.held_alerts[key] = {**alert, 'hold_frames_left': hold}
            if alert['state'] in self.COLLISION_STATES:
                self.post_collision_lockout = max(
                    self.post_collision_lockout,
                    POST_COLLISION_LOCKOUT_FRAMES
                )

        if self.post_collision_lockout > 0:
            self.post_collision_lockout -= 1

        all_active = list(self.held_alerts.values())
        if all_active:
            best = max(all_active, key=lambda a: self.PRIORITY.get(a['state'], 0))
            self.global_highest_state = best['state']
        elif self.post_collision_lockout > 0:
            pass
        else:
            self.global_highest_state = "SAFE"

        return all_active

    def get_display_state(self, live_highest):
        live_prio = self.PRIORITY.get(live_highest, 0) if live_highest else 0
        held_prio = self.PRIORITY.get(self.global_highest_state, 0)
        best_state = live_highest if live_prio >= held_prio else self.global_highest_state
        if best_state == "SAFE" and self.post_collision_lockout > 0:
            return self.global_highest_state
        return best_state


# =========================
# MAIN PROCESSING LOOP
# =========================

tracker = IoUTracker()

ttc_history = {}
frame_id = 0
processed_frames = 0
written_frames = 0
start_time = time.time()

total_alerts = 0
emergency_count = 0
emergency_brake_count = 0
danger_count = 0
warning_count = 0
backward_count = 0

current_speed_factor = CONSTANT_SPEED_FACTOR if USE_CONSTANT_SPEED else SPEED_NO_ALERT
has_emergency_brake_this_frame = False

persistence = AlertPersistenceTracker()

STATE_COLORS = {
    "EMERGENCY BRAKE":    (0, 50, 255),
    "EMERGENCY":          (0, 0, 255),
    "BACKWARD EMERGENCY": (150, 0, 255),
    "DANGER":             (0, 165, 255),
    "BACKWARD DANGER":    (180, 80, 255),
    "BACKWARD RISK":      (0, 255, 200),
    "WARNING":            (0, 255, 255),
    "SIDE WARNING":       (0, 255, 255),
    "SAFE":               (0, 255, 0),
}

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break
    if frame is None or frame.size == 0:
        print(f"Invalid frame at {frame_id}, skipping...")
        continue

    results = model(frame, conf=0.40, verbose=False)
    boxes = results[0].boxes

    detections = []
    for box in boxes:
        cls_id = int(box.cls[0])
        label = model.names[cls_id]
        confidence = float(box.conf[0])

        if label not in ["car", "truck", "bus", "motorcycle", "person"]:
            continue

        x1, y1, x2, y2 = map(int, box.xyxy[0])
        area = (x2 - x1) * (y2 - y1)
        if area < MIN_OBJECT_AREA:
            continue

        cx = (x1 + x2) // 2
        cy = (y1 + y2) // 2
        detections.append(((x1, y1, x2, y2), label, area, (cx, cy), confidence))

    active_tracks = tracker.update(detections)

    alerts = []
    highest_threat = None
    highest_threat_score = 0
    detected_count = len(active_tracks)
    has_emergency_brake_this_frame = False

    for trk in active_tracks:
        x1, y1, x2, y2 = trk.bbox
        cx, cy = trk.center
        area = trk.area
        label = trk.label
        zone = get_zone(cx, cy, width, height)

        box_color = (0, 255, 0)
        cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
        cv2.putText(frame, f"{label} #{trk.id}", (x1, y1 - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.47, box_color, 2)
        cv2.putText(frame, f"[{zone}]", (x1, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, box_color, 1)
        if SHOW_CONFIDENCE:
            cv2.putText(frame, f"{trk.confidence:.2f}", (x1, y2 + 15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

        if frame_id < STARTUP_FRAMES or trk.prev_center is None:
            continue

        prev_center = trk.prev_center
        prev_area   = trk.prev_area

        ttc, dist_moved, lateral_speed, dx, dy = calculate_threat(
            prev_center, (cx, cy), prev_area, area, original_fps
        )

        if dist_moved < MIN_MOVEMENT:
            trk.prev_dist = dist_moved
            continue

        if trk.id not in ttc_history:
            ttc_history[trk.id] = []
        ttc_history[trk.id].append(ttc)
        if len(ttc_history[trk.id]) > TTC_SMOOTHING_FRAMES:
            ttc_history[trk.id].pop(0)
        smoothed_ttc = float(np.mean(ttc_history[trk.id]))

        alert_state  = "SAFE"
        alert_color  = (0, 255, 0)
        threat_score = 0
        area_change  = area - prev_area

        collision_reasons = get_collision_reason(
            smoothed_ttc, dist_moved, lateral_speed, zone, area_change
        )

        area_ratio  = area / (prev_area + 1e-5)
        sudden_stop = (
            trk.prev_dist >= EMERGENCY_BRAKE_MIN_PREV_SPEED and
            dist_moved < trk.prev_dist * 0.3
        )
        area_shrink = area_ratio < EMERGENCY_BRAKE_AREA_DROP_RATIO

        if (sudden_stop or area_shrink) and trk.was_threat:
            alert_state  = "EMERGENCY BRAKE"
            alert_color  = STATE_COLORS["EMERGENCY BRAKE"]
            threat_score = 105
            has_emergency_brake_this_frame = True
            emergency_brake_count += 1
            collision_reasons.insert(0, "Sudden brake / rapid deceleration!")

        if alert_state == "SAFE":
            is_reversing = dy > BACKWARD_DY_THRESHOLD and area_change > BACKWARD_AREA_CHANGE_MIN
            if is_reversing:
                backward_count += 1
                collision_reasons.insert(0, "Vehicle reversing toward ego car")
                if smoothed_ttc < DANGER_TTC:
                    alert_state  = "BACKWARD EMERGENCY"
                    alert_color  = STATE_COLORS["BACKWARD EMERGENCY"]
                    threat_score = 95
                elif smoothed_ttc < WARNING_TTC:
                    alert_state  = "BACKWARD DANGER"
                    alert_color  = STATE_COLORS["BACKWARD DANGER"]
                    threat_score = 75
                else:
                    alert_state  = "BACKWARD RISK"
                    alert_color  = STATE_COLORS["BACKWARD RISK"]
                    threat_score = 55

        if alert_state == "SAFE":
            if smoothed_ttc < EMERGENCY_TTC:
                alert_state  = "EMERGENCY"
                alert_color  = STATE_COLORS["EMERGENCY"]
                threat_score = 100
                emergency_count += 1
            elif smoothed_ttc < DANGER_TTC:
                alert_state  = "DANGER"
                alert_color  = STATE_COLORS["DANGER"]
                threat_score = 70
                danger_count += 1
            elif smoothed_ttc < WARNING_TTC:
                alert_state  = "WARNING"
                alert_color  = STATE_COLORS["WARNING"]
                threat_score = 40
                warning_count += 1

        if lateral_speed > LATERAL_SPEED_THRESHOLD and zone in ["LEFT", "RIGHT"]:
            if threat_score < 40:
                alert_state  = "SIDE WARNING"
                alert_color  = STATE_COLORS["SIDE WARNING"]
                threat_score = max(threat_score, 35)

        if is_at_edge(x1, y1, x2, y2, width, height, EDGE_MARGIN) and area < 15000:
            threat_score *= 0.5

        trk.was_threat = alert_state != "SAFE"
        trk.prev_dist  = dist_moved

        if alert_state != "SAFE":
            alerts.append({
                'track_id':       trk.id,
                'bbox':           (x1, y1, x2, y2),
                'state':          alert_state,
                'color':          alert_color,
                'ttc':            smoothed_ttc,
                'label':          label,
                'zone':           zone,
                'threat_score':   threat_score,
                'distance_moved': dist_moved,
                'prev_center':    prev_center,
                'curr_center':    (cx, cy),
                'dx':             dx,
                'dy':             dy,
                'reasons':        collision_reasons
            })
            total_alerts += 1

            if threat_score > highest_threat_score:
                highest_threat_score = threat_score
                highest_threat = alerts[-1]

        if SHOW_SPEED_INDICATORS and dist_moved > 5:
            arrow_color     = alert_color if alert_state != "SAFE" else (100, 100, 255)
            arrow_thickness = 4 if threat_score > 50 else 2
            draw_movement_arrow(frame, prev_center, (cx, cy), arrow_color, arrow_thickness)

    merged_alerts = persistence.update(alerts)
    live_highest_state = highest_threat['state'] if highest_threat else "SAFE"
    display_state = persistence.get_display_state(live_highest_state)

    if USE_DYNAMIC_SPEED:
        current_speed_factor = get_dynamic_speed(display_state)

    for alert in alerts:
        x1, y1, x2, y2 = alert['bbox']
        box_thickness = 6 if alert['threat_score'] > 50 else 4
        cv2.rectangle(frame, (x1, y1), (x2, y2), alert['color'], box_thickness)

        if alert['state'] == "EMERGENCY BRAKE" and frame_id % 4 < 2:
            cv2.rectangle(frame, (x1 - 5, y1 - 5), (x2 + 5, y2 + 5), (255, 255, 255), 2)

        cv2.putText(frame, f"{alert['label']} - {alert['state']}", (x1, y1 - 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, alert['color'], 2)
        cv2.putText(frame, f"TTC: {alert['ttc']:.1f}s | Move: {alert['distance_moved']:.0f}px",
                    (x1, y1 - 35), cv2.FONT_HERSHEY_SIMPLEX, 0.45, alert['color'], 1)
        if SHOW_COLLISION_REASONS and alert['reasons']:
            cv2.putText(frame, f"Reason: {alert['reasons'][0]}", (x1, y1 - 15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        if SHOW_PREDICTION_PATH:
            draw_prediction_path(frame, alert['curr_center'],
                                 alert['dx'], alert['dy'], alert['color'])

    if has_emergency_brake_this_frame:
        draw_emergency_brake_flash(frame, frame_id)

    if display_state != "SAFE":
        main_alert = f"ALERT: {display_state}"
        main_color = STATE_COLORS.get(display_state, (0, 0, 255))
        if persistence.post_collision_lockout > 0 and live_highest_state == "SAFE":
            lockout_secs = persistence.post_collision_lockout / original_fps
            main_alert += f"  [HOLD {lockout_secs:.1f}s]"
    else:
        main_alert = "STATUS: ALL CLEAR"
        main_color = (0, 255, 0)

    alert_bg = frame.copy()
    cv2.rectangle(alert_bg, (20, 20), (700, 80), (0, 0, 0), -1)
    cv2.addWeighted(alert_bg, 0.6, frame, 0.4, 0, frame)
    cv2.putText(frame, main_alert, (30, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 1.1, main_color, 3)

    cv2.putText(frame, f"Tracking: {detected_count}", (30, 100),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    if processed_frames > 0:
        elapsed_time = time.time() - start_time
        processing_fps = processed_frames / elapsed_time
        cv2.putText(frame, f"FPS: {processing_fps:.1f}", (width - 150, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    else:
        processing_fps = 0

    if SHOW_GRID:
        grid_color = (80, 80, 80)
        cv2.line(frame, (width//4, 0), (width//4, height), grid_color, 1)
        cv2.line(frame, (3*width//4, 0), (3*width//4, height), grid_color, 1)
        cv2.line(frame, (0, height//4), (width, height//4), grid_color, 1)
        cv2.line(frame, (0, 3*height//4), (width, 3*height//4), grid_color, 1)
        cv2.putText(frame, "LEFT",  (width//8, height//2), cv2.FONT_HERSHEY_SIMPLEX, 0.5, grid_color, 1)
        cv2.putText(frame, "FRONT", (width//2 - 40, height//2), cv2.FONT_HERSHEY_SIMPLEX, 0.5, grid_color, 1)
        cv2.putText(frame, "RIGHT", (7*width//8 - 40, height//2), cv2.FONT_HERSHEY_SIMPLEX, 0.5, grid_color, 1)

    if SHOW_EXPLANATIONS:
        draw_info_panel(frame, alerts, detected_count, processing_fps,
                        frame_id, current_speed_factor, persistence.held_alerts)

    draw_speed_indicator(frame, current_speed_factor)

    if RESIZE_OUTPUT:
        frame = cv2.resize(frame, (output_width, output_height))

    if USE_FRAME_DUPLICATION:
        for _ in range(DUPLICATE_FRAMES):
            out.write(frame)
            written_frames += 1
    else:
        out.write(frame)
        written_frames += 1

    processed_frames += 1
    frame_id += 1

    if frame_id % 10 == 0 or frame_id == total_frames:
        print(f"Progress: {frame_id}/{total_frames} frames ({100*frame_id/total_frames:.1f}%)")

cap.release()
out.release()

# =========================
# FINAL STATISTICS
# =========================
elapsed_time = time.time() - start_time

print("\n" + "="*60)
print("✓ Processing Complete!")
print("="*60)
print(f"  Input frames:      {total_frames}")
print(f"  Processed frames:  {processed_frames}")
print(f"  Written frames:    {written_frames}")
print(f"  Input duration:    {total_frames/original_fps:.2f}s")
print(f"  Output duration:   {written_frames/output_fps:.2f}s")
print(f"\nDetection Statistics:")
print(f"  Total alerts:        {total_alerts}")
print(f"  Emergency:           {emergency_count}")
print(f"  Emergency Brake:     {emergency_brake_count}")
print(f"  Danger:              {danger_count}")
print(f"  Warning:             {warning_count}")
print(f"  Backward events:     {backward_count}")
print(f"\nProcessing: {processed_frames/elapsed_time:.2f} FPS avg")
print(f"\n✓ Output saved to: {OUTPUT_PATH}")
print("="*60)