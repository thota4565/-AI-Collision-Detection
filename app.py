# import streamlit as st     #version 1
# import cv2
# import numpy as np
# import time
# import os
# import tempfile
# import threading
# from pathlib import Path

# # ─────────────────────────────────────────────
# # PAGE CONFIG
# # ─────────────────────────────────────────────
# st.set_page_config(
#     page_title="AI Collision Detection",
#     page_icon="🚗",
#     layout="wide",
#     initial_sidebar_state="expanded"
# )

# st.markdown("""
# <style>
#     .main-title { font-size: 2.2rem; font-weight: 700; color: #FF4444; text-align: center; margin-bottom: 0.2rem; }
#     .sub-title  { font-size: 1rem; color: #888; text-align: center; margin-bottom: 2rem; }
#     .stat-box   { background: #1e1e1e; border-radius: 10px; padding: 1rem; text-align: center; border: 1px solid #333; }
#     .stat-num   { font-size: 2rem; font-weight: 700; }
#     .stat-label { font-size: 0.8rem; color: #aaa; }
#     .alert-emergency { color: #FF2222; font-weight: bold; }
#     .alert-danger    { color: #FF8800; font-weight: bold; }
#     .alert-warning   { color: #FFFF00; font-weight: bold; }
#     .alert-safe      { color: #00FF88; font-weight: bold; }
#     div[data-testid="stButton"] > button {
#         width: 100%; height: 3rem; font-size: 1.1rem; font-weight: 600;
#         background: linear-gradient(135deg, #FF4444, #CC0000);
#         color: white; border: none; border-radius: 8px;
#     }
#     div[data-testid="stButton"] > button:hover { background: linear-gradient(135deg, #FF6666, #EE2222); }
# </style>
# """, unsafe_allow_html=True)

# # ─────────────────────────────────────────────
# # TITLE
# # ─────────────────────────────────────────────
# st.markdown('<div class="main-title">🚗 AI-Based Collision Detection System</div>', unsafe_allow_html=True)
# st.markdown('<div class="sub-title">Upload a dashcam video and detect potential collision threats in real-time</div>', unsafe_allow_html=True)

# # ─────────────────────────────────────────────
# # SIDEBAR SETTINGS
# # ─────────────────────────────────────────────
# with st.sidebar:
#     st.header("⚙️ Detection Settings")

#     st.subheader("TTC Thresholds (seconds)")
#     emergency_ttc = st.slider("🔴 Emergency TTC",  1.0, 5.0,  2.5, 0.5)
#     danger_ttc    = st.slider("🟠 Danger TTC",     2.0, 10.0, 5.0, 0.5)
#     warning_ttc   = st.slider("🟡 Warning TTC",    5.0, 20.0, 10.0, 1.0)

#     st.subheader("Detection Filters")
#     min_object_area = st.number_input("Min Object Area (px²)", 500, 10000, 3000, 500)
#     min_movement    = st.number_input("Min Movement (px)",     1,   20,    3,    1)

#     st.subheader("Speed Control")
#     speed_factor = st.slider("Output Speed (1x = normal, 2x = half speed)", 0.25, 1.0, 0.5, 0.25)
#     speed_label  = f"{1/speed_factor:.1f}x slower" if speed_factor < 1 else "Normal"
#     st.caption(f"Output will be: **{speed_label}**")

#     st.subheader("Object Classes")
#     detect_cars   = st.checkbox("🚗 Cars",         True)
#     detect_trucks = st.checkbox("🚛 Trucks",        True)
#     detect_buses  = st.checkbox("🚌 Buses",         True)
#     detect_motos  = st.checkbox("🏍️ Motorcycles",  True)
#     detect_people = st.checkbox("🚶 Persons",       True)

#     st.subheader("Visual Options")
#     show_grid     = st.checkbox("Show Zone Grid",      True)
#     show_ttc      = st.checkbox("Show TTC Labels",     True)
#     show_paths    = st.checkbox("Show Prediction Path", True)
#     show_arrows   = st.checkbox("Show Movement Arrows", True)

# # ─────────────────────────────────────────────
# # BUILD ALLOWED LABELS
# # ─────────────────────────────────────────────
# allowed_labels = []
# if detect_cars:   allowed_labels.append("car")
# if detect_trucks: allowed_labels.append("truck")
# if detect_buses:  allowed_labels.append("bus")
# if detect_motos:  allowed_labels.append("motorcycle")
# if detect_people: allowed_labels.append("person")

# # ─────────────────────────────────────────────
# # FILE UPLOAD
# # ─────────────────────────────────────────────
# col_upload, col_preview = st.columns([1, 1])

# with col_upload:
#     st.subheader("📂 Upload Video")
#     uploaded_file = st.file_uploader(
#         "Choose a dashcam video file",
#         type=["mp4", "avi", "mov", "mkv"],
#         help="Supported: MP4, AVI, MOV, MKV"
#     )

#     if uploaded_file:
#         file_size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
#         st.success(f"✅ **{uploaded_file.name}** ({file_size_mb:.1f} MB)")

#         # Save to temp file
#         tfile = tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix)
#         tfile.write(uploaded_file.read())
#         tfile.flush()
#         input_path = tfile.name

#         # Get video info
#         cap_info = cv2.VideoCapture(input_path)
#         fps_info    = cap_info.get(cv2.CAP_PROP_FPS)
#         frames_info = int(cap_info.get(cv2.CAP_PROP_FRAME_COUNT))
#         w_info      = int(cap_info.get(cv2.CAP_PROP_FRAME_WIDTH))
#         h_info      = int(cap_info.get(cv2.CAP_PROP_FRAME_HEIGHT))
#         cap_info.release()

#         duration = frames_info / fps_info if fps_info > 0 else 0

#         st.markdown(f"""
#         | Property | Value |
#         |----------|-------|
#         | Resolution | {w_info}×{h_info} |
#         | FPS | {fps_info:.1f} |
#         | Duration | {duration:.1f}s |
#         | Total Frames | {frames_info} |
#         """)

# with col_preview:
#     st.subheader("🎬 Preview")
#     if uploaded_file:
#         st.video(input_path)
#     else:
#         st.info("👆 Upload a video to preview it here")

# # ─────────────────────────────────────────────
# # RUN BUTTON
# # ─────────────────────────────────────────────
# st.divider()

# if uploaded_file:
#     run_col, _ = st.columns([1, 2])
#     with run_col:
#         run_clicked = st.button("🚀 Run Collision Detection", type="primary")
# else:
#     st.warning("⚠️ Please upload a video file first.")
#     run_clicked = False

# # ─────────────────────────────────────────────
# # DETECTION LOGIC
# # ─────────────────────────────────────────────
# if run_clicked and uploaded_file:

#     # ── Lazy import so app loads fast even without GPU ──
#     try:
#         from ultralytics import YOLO
#     except ImportError:
#         st.error("❌ `ultralytics` not installed. Run: `pip install ultralytics`")
#         st.stop()

#     # ── Helper classes & functions ──────────────────────

#     class Track:
#         def __init__(self, tid, bbox, label, area, center, conf):
#             self.id          = tid
#             self.bbox        = bbox
#             self.label       = label
#             self.area        = area
#             self.center      = center
#             self.confidence  = conf
#             self.lost        = 0
#             self.prev_center = None
#             self.prev_area   = None
#             self.prev_dist   = 0.0
#             self.was_threat  = False
#             self.ttc_history = []

#         def update(self, bbox, area, center, conf):
#             self.prev_center = self.center
#             self.prev_area   = self.area
#             self.bbox        = bbox
#             self.area        = area
#             self.center      = center
#             self.confidence  = conf
#             self.lost        = 0

#     def compute_iou(boxA, boxB):
#         xA = max(boxA[0], boxB[0]); yA = max(boxA[1], boxB[1])
#         xB = min(boxA[2], boxB[2]); yB = min(boxA[3], boxB[3])
#         inter = max(0, xB - xA) * max(0, yB - yA)
#         if inter == 0:
#             return 0.0
#         aA = (boxA[2]-boxA[0]) * (boxA[3]-boxA[1])
#         aB = (boxB[2]-boxB[0]) * (boxB[3]-boxB[1])
#         return inter / (aA + aB - inter + 1e-6)

#     class IoUTracker:
#         IOU_THRESHOLD = 0.20
#         MAX_LOST      = 8

#         def __init__(self):
#             self.tracks = {}
#             self._next  = 0

#         def update(self, detections):
#             for t in self.tracks.values():
#                 t.lost += 1
#             matched_tids = set()
#             for bbox, label, area, center, conf in detections:
#                 best_iou, best_tid = self.IOU_THRESHOLD, None
#                 for tid, trk in self.tracks.items():
#                     if tid in matched_tids or trk.label != label:
#                         continue
#                     score = compute_iou(trk.bbox, bbox)
#                     if score > best_iou:
#                         best_iou, best_tid = score, tid
#                 if best_tid is not None:
#                     self.tracks[best_tid].update(bbox, area, center, conf)
#                     matched_tids.add(best_tid)
#                 else:
#                     self._next += 1
#                     self.tracks[self._next] = Track(self._next, bbox, label, area, center, conf)
#             for tid in [t for t, trk in self.tracks.items() if trk.lost > self.MAX_LOST]:
#                 del self.tracks[tid]
#             return [t for t in self.tracks.values() if t.lost == 0]

#     def get_zone(cx, cy, fw, fh):
#         cx2 = fw // 2; cy2 = fh // 2
#         zw  = fw // 4; zh  = fh // 4
#         h_z = "LEFT" if cx < cx2 - zw else ("RIGHT" if cx > cx2 + zw else "CENTER")
#         v_z = "TOP"  if cy < cy2 - zh else ("BOTTOM" if cy > cy2 + zh else "MIDDLE")
#         if h_z == "CENTER" and v_z == "MIDDLE": return "FRONT"
#         if v_z == "TOP":    return f"{h_z}-FRONT"
#         if v_z == "BOTTOM": return f"{h_z}-BACK"
#         return h_z

#     def calculate_threat(prev_pos, curr_pos, prev_area, curr_area, fps):
#         dx = curr_pos[0] - prev_pos[0]
#         dy = curr_pos[1] - prev_pos[1]
#         dist = np.sqrt(dx**2 + dy**2)
#         area_change = curr_area - prev_area
#         if area_change > 0:
#             ttc_area = (curr_area / (area_change + 1e-5)) / max(fps, 1)
#         else:
#             ttc_area = 9999.0
#         approx = np.sqrt(curr_area) * 0.5
#         ttc_vel = (approx / dist) / max(fps, 1) if dist > 0 else 9999.0
#         ttc = max(0.1, min(ttc_area, ttc_vel))
#         return ttc, dist, abs(dx), dx, dy

#     def is_at_edge(x1, y1, x2, y2, w, h, margin=60):
#         return x1 < margin or x2 > w - margin or y1 < margin or y2 > h - margin

#     def draw_prediction_path(frame, curr_pos, dx, dy, color, fw, fh, steps=5):
#         if abs(dx) < 2 and abs(dy) < 2:
#             return
#         cx, cy = curr_pos
#         for i in range(1, steps + 1):
#             px = int(cx + dx * i * 3); py = int(cy + dy * i * 3)
#             if 0 <= px < fw and 0 <= py < fh:
#                 r = max(2, 8 - i)
#                 alpha = max(0.1, 1.0 - (i * 0.15))
#                 overlay = frame.copy()
#                 cv2.circle(overlay, (px, py), r, color, -1)
#                 cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

#     STATE_COLORS = {
#         "EMERGENCY BRAKE":    (0,  50, 255),
#         "EMERGENCY":          (0,   0, 255),
#         "BACKWARD EMERGENCY": (150, 0, 255),
#         "DANGER":             (0, 165, 255),
#         "BACKWARD DANGER":    (180,80, 255),
#         "BACKWARD RISK":      (0, 255, 200),
#         "WARNING":            (0, 255, 255),
#         "SIDE WARNING":       (0, 255, 255),
#         "SAFE":               (0, 255,   0),
#     }

#     LATERAL_SPEED_THRESHOLD  = 20
#     TTC_SMOOTHING_FRAMES     = 3
#     EMERGENCY_BRAKE_MIN_PREV = 10
#     BACKWARD_DY_THRESHOLD    = 8
#     BACKWARD_AREA_MIN        = 500
#     STARTUP_FRAMES           = 2
#     EDGE_MARGIN              = 60

#     # ── Progress UI ──────────────────────────────────────
#     st.subheader("⚡ Processing")
#     progress_bar  = st.progress(0)
#     status_text   = st.empty()
#     live_frame_ph = st.empty()

#     # ── Stats placeholders ────────────────────────────────
#     st.subheader("📊 Live Statistics")
#     s_col1, s_col2, s_col3, s_col4, s_col5 = st.columns(5)
#     stat_emergency     = s_col1.empty()
#     stat_danger        = s_col2.empty()
#     stat_warning       = s_col3.empty()
#     stat_emrg_brake    = s_col4.empty()
#     stat_backward      = s_col5.empty()

#     def render_stat(ph, value, label, color):
#         ph.markdown(f"""
#         <div class="stat-box">
#             <div class="stat-num" style="color:{color}">{value}</div>
#             <div class="stat-label">{label}</div>
#         </div>""", unsafe_allow_html=True)

#     # ── Load model ────────────────────────────────────────
#     status_text.info("🔄 Loading YOLO model...")
#     model = YOLO("yolov8n.pt")

#     # ── Setup video I/O ───────────────────────────────────
#     cap    = cv2.VideoCapture(input_path)
#     fps    = cap.get(cv2.CAP_PROP_FPS) or 30.0
#     width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#     total  = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

#     out_path = tempfile.mktemp(suffix="_collision.avi")
#     output_fps = fps * speed_factor
#     fourcc = cv2.VideoWriter_fourcc(*'MJPG')
#     out_writer = cv2.VideoWriter(out_path, fourcc, output_fps, (width, height))
#     if not out_writer.isOpened():
#         fourcc = cv2.VideoWriter_fourcc(*'XVID')
#         out_writer = cv2.VideoWriter(out_path, fourcc, output_fps, (width, height))

#     tracker   = IoUTracker()
#     ttc_hist  = {}
#     frame_id  = 0
#     t_alerts  = 0
#     e_count   = 0
#     eb_count  = 0
#     d_count   = 0
#     w_count   = 0
#     b_count   = 0
#     start_t   = time.time()

#     status_text.info("🚀 Running detection...")

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret:
#             break
#         if frame is None or frame.size == 0:
#             frame_id += 1
#             continue

#         results = model(frame, conf=0.40, verbose=False)
#         boxes   = results[0].boxes

#         detections = []
#         for box in boxes:
#             cls_id = int(box.cls[0])
#             label  = model.names[cls_id]
#             conf   = float(box.conf[0])
#             if label not in allowed_labels:
#                 continue
#             x1, y1, x2, y2 = map(int, box.xyxy[0])
#             area = (x2 - x1) * (y2 - y1)
#             if area < min_object_area:
#                 continue
#             cx = (x1 + x2) // 2; cy = (y1 + y2) // 2
#             detections.append(((x1, y1, x2, y2), label, area, (cx, cy), conf))

#         active_tracks = tracker.update(detections)
#         alerts        = []
#         highest       = None
#         highest_score = 0
#         has_emrg_brake = False

#         # Draw grid
#         if show_grid:
#             gc = (80, 80, 80)
#             cv2.line(frame, (width//4, 0),        (width//4, height),       gc, 1)
#             cv2.line(frame, (3*width//4, 0),      (3*width//4, height),     gc, 1)
#             cv2.line(frame, (0, height//4),       (width, height//4),       gc, 1)
#             cv2.line(frame, (0, 3*height//4),     (width, 3*height//4),     gc, 1)
#             cv2.putText(frame, "LEFT",  (width//8, height//2),       cv2.FONT_HERSHEY_SIMPLEX, 0.5, gc, 1)
#             cv2.putText(frame, "FRONT", (width//2 - 40, height//2),  cv2.FONT_HERSHEY_SIMPLEX, 0.5, gc, 1)
#             cv2.putText(frame, "RIGHT", (7*width//8 - 40, height//2),cv2.FONT_HERSHEY_SIMPLEX, 0.5, gc, 1)

#         for trk in active_tracks:
#             x1, y1, x2, y2 = trk.bbox
#             cx, cy = trk.center
#             area   = trk.area
#             label  = trk.label
#             zone   = get_zone(cx, cy, width, height)

#             cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
#             cv2.putText(frame, f"{label} #{trk.id}", (x1, y1 - 10),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.47, (0, 255, 0), 2)

#             if frame_id < STARTUP_FRAMES or trk.prev_center is None:
#                 continue

#             ttc, dist_moved, lateral_speed, dx, dy = calculate_threat(
#                 trk.prev_center, (cx, cy), trk.prev_area, area, fps
#             )

#             if dist_moved < min_movement:
#                 trk.prev_dist = dist_moved
#                 continue

#             if trk.id not in ttc_hist:
#                 ttc_hist[trk.id] = []
#             ttc_hist[trk.id].append(ttc)
#             if len(ttc_hist[trk.id]) > TTC_SMOOTHING_FRAMES:
#                 ttc_hist[trk.id].pop(0)
#             s_ttc = float(np.mean(ttc_hist[trk.id]))

#             alert_state  = "SAFE"
#             alert_color  = (0, 255, 0)
#             threat_score = 0
#             area_change  = area - trk.prev_area

#             area_ratio  = area / (trk.prev_area + 1e-5)
#             sudden_stop = (trk.prev_dist >= EMERGENCY_BRAKE_MIN_PREV and
#                            dist_moved < trk.prev_dist * 0.3)
#             area_shrink = area_ratio < 0.82

#             if (sudden_stop or area_shrink) and trk.was_threat:
#                 alert_state  = "EMERGENCY BRAKE"
#                 alert_color  = STATE_COLORS["EMERGENCY BRAKE"]
#                 threat_score = 105
#                 has_emrg_brake = True
#                 eb_count += 1

#             if alert_state == "SAFE":
#                 is_rev = dy > BACKWARD_DY_THRESHOLD and area_change > BACKWARD_AREA_MIN
#                 if is_rev:
#                     b_count += 1
#                     if s_ttc < danger_ttc:
#                         alert_state  = "BACKWARD EMERGENCY"
#                         alert_color  = STATE_COLORS["BACKWARD EMERGENCY"]
#                         threat_score = 95
#                     elif s_ttc < warning_ttc:
#                         alert_state  = "BACKWARD DANGER"
#                         alert_color  = STATE_COLORS["BACKWARD DANGER"]
#                         threat_score = 75
#                     else:
#                         alert_state  = "BACKWARD RISK"
#                         alert_color  = STATE_COLORS["BACKWARD RISK"]
#                         threat_score = 55

#             if alert_state == "SAFE":
#                 if s_ttc < emergency_ttc:
#                     alert_state  = "EMERGENCY"
#                     alert_color  = STATE_COLORS["EMERGENCY"]
#                     threat_score = 100
#                     e_count += 1
#                 elif s_ttc < danger_ttc:
#                     alert_state  = "DANGER"
#                     alert_color  = STATE_COLORS["DANGER"]
#                     threat_score = 70
#                     d_count += 1
#                 elif s_ttc < warning_ttc:
#                     alert_state  = "WARNING"
#                     alert_color  = STATE_COLORS["WARNING"]
#                     threat_score = 40
#                     w_count += 1

#             if lateral_speed > LATERAL_SPEED_THRESHOLD and zone in ["LEFT", "RIGHT"]:
#                 if threat_score < 40:
#                     alert_state  = "SIDE WARNING"
#                     alert_color  = STATE_COLORS["SIDE WARNING"]
#                     threat_score = max(threat_score, 35)

#             if is_at_edge(x1, y1, x2, y2, width, height, EDGE_MARGIN) and area < 15000:
#                 threat_score *= 0.5

#             trk.was_threat = alert_state != "SAFE"
#             trk.prev_dist  = dist_moved

#             if alert_state != "SAFE":
#                 t_alerts += 1
#                 alerts.append({
#                     'bbox':   (x1, y1, x2, y2),
#                     'state':  alert_state,
#                     'color':  alert_color,
#                     'ttc':    s_ttc,
#                     'label':  label,
#                     'zone':   zone,
#                     'score':  threat_score,
#                     'dist':   dist_moved,
#                     'prev':   trk.prev_center,
#                     'curr':   (cx, cy),
#                     'dx':     dx, 'dy': dy,
#                 })
#                 if threat_score > highest_score:
#                     highest_score = threat_score
#                     highest = alerts[-1]

#             # Movement arrows
#             if show_arrows and trk.prev_center and dist_moved > 5:
#                 arr_col = alert_color if alert_state != "SAFE" else (100, 100, 255)
#                 cv2.arrowedLine(frame, trk.prev_center, (cx, cy), arr_col, 2, tipLength=0.4)

#         # Draw alerts on frame
#         for a in alerts:
#             x1, y1, x2, y2 = a['bbox']
#             thick = 6 if a['score'] > 50 else 4
#             cv2.rectangle(frame, (x1, y1), (x2, y2), a['color'], thick)
#             cv2.putText(frame, f"{a['label']} - {a['state']}", (x1, y1 - 40),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.55, a['color'], 2)
#             if show_ttc:
#                 cv2.putText(frame, f"TTC: {a['ttc']:.1f}s", (x1, y1 - 20),
#                             cv2.FONT_HERSHEY_SIMPLEX, 0.42, a['color'], 1)
#             if show_paths:
#                 draw_prediction_path(frame, a['curr'], a['dx'], a['dy'], a['color'], width, height)

#         # Emergency brake flash
#         if has_emrg_brake and frame_id % 6 < 3:
#             cv2.rectangle(frame, (0, 0), (width - 1, height - 1), (0, 0, 255), 20)
#             text = "!! EMERGENCY BRAKE !!"
#             ts   = cv2.getTextSize(text, cv2.FONT_HERSHEY_DUPLEX, 1.6, 4)[0]
#             cv2.putText(frame, text, ((width - ts[0])//2, height//2),
#                         cv2.FONT_HERSHEY_DUPLEX, 1.6, (0, 50, 255), 4)

#         # Main status banner
#         if highest:
#             main_txt   = f"⚠ ALERT: {highest['state']}"
#             main_color = STATE_COLORS.get(highest['state'], (0, 0, 255))
#         else:
#             main_txt   = "✓ ALL CLEAR"
#             main_color = (0, 255, 0)

#         overlay = frame.copy()
#         cv2.rectangle(overlay, (20, 20), (680, 75), (0, 0, 0), -1)
#         cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
#         cv2.putText(frame, main_txt, (30, 60),
#                     cv2.FONT_HERSHEY_SIMPLEX, 1.1, main_color, 3)

#         # Frame info
#         elapsed = time.time() - start_t
#         pfps = (frame_id + 1) / elapsed if elapsed > 0 else 0
#         cv2.putText(frame, f"Frame: {frame_id}/{total}  Proc: {pfps:.1f} FPS",
#                     (30, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

#         out_writer.write(frame)
#         frame_id += 1

#         # Update UI every 10 frames
#         if frame_id % 10 == 0 or frame_id == total:
#             pct = frame_id / max(total, 1)
#             progress_bar.progress(min(pct, 1.0))
#             status_text.info(f"Processing frame {frame_id}/{total}  ({pct*100:.1f}%)")

#             # Show live frame (resize for speed)
#             disp = cv2.resize(frame, (min(width, 720), min(height, 405)))
#             disp_rgb = cv2.cvtColor(disp, cv2.COLOR_BGR2RGB)
#             live_frame_ph.image(disp_rgb, caption=f"Live preview — frame {frame_id}", use_container_width=True)

#             render_stat(stat_emergency,  e_count,  "🔴 Emergency",       "#FF2222")
#             render_stat(stat_danger,     d_count,  "🟠 Danger",           "#FF8800")
#             render_stat(stat_warning,    w_count,  "🟡 Warning",          "#FFFF00")
#             render_stat(stat_emrg_brake, eb_count, "🛑 Emerg. Brake",     "#FF4400")
#             render_stat(stat_backward,   b_count,  "🔵 Backward Events",  "#00AAFF")

#     cap.release()
#     out_writer.release()

#     progress_bar.progress(1.0)
#     status_text.success("✅ Detection complete!")

#     # ── Convert to MP4 for browser playback ──────────────
#     mp4_path = out_path.replace(".avi", ".mp4")
#     os.system(f'ffmpeg -y -i "{out_path}" -vcodec libx264 -acodec aac "{mp4_path}" 2>/dev/null')

#     final_path = mp4_path if os.path.exists(mp4_path) and os.path.getsize(mp4_path) > 1000 else out_path

#     # ── Final summary ─────────────────────────────────────
#     st.divider()
#     st.subheader("🏁 Detection Summary")

#     c1, c2, c3, c4, c5 = st.columns(5)
#     c1.metric("🔴 Emergency",      e_count)
#     c2.metric("🟠 Danger",         d_count)
#     c3.metric("🟡 Warning",        w_count)
#     c4.metric("🛑 Emerg. Brake",   eb_count)
#     c5.metric("🔵 Backward",       b_count)

#     st.markdown(f"""
#     | Metric | Value |
#     |--------|-------|
#     | Total frames processed | {frame_id} |
#     | Total alert events | {t_alerts} |
#     | Processing speed | {frame_id / (time.time() - start_t):.1f} FPS avg |
#     | Output video duration | {frame_id / (output_fps if output_fps > 0 else fps):.1f}s |
#     """)

#     # ── Download & playback ───────────────────────────────
#     st.subheader("📥 Output Video")
#     st.video(final_path)

#     with open(final_path, "rb") as f:
#         ext  = "mp4" if final_path.endswith(".mp4") else "avi"
#         name = f"{Path(uploaded_file.name).stem}_collision_detected.{ext}"
#         st.download_button(
#             label=f"⬇️ Download Processed Video ({ext.upper()})",
#             data=f,
#             file_name=name,
#             mime=f"video/{ext}",
#             use_container_width=True
#         )

#version 2 

# import streamlit as st
# import cv2
# import numpy as np
# import time
# import os
# import tempfile
# from pathlib import Path

# # ─────────────────────────────────────────────
# # PAGE CONFIG
# # ─────────────────────────────────────────────
# st.set_page_config(
#     page_title="AI Collision Detection",
#     page_icon="🚗",
#     layout="wide",
#     initial_sidebar_state="expanded"
# )

# st.markdown("""
# <style>
#     .main-title { font-size: 2.2rem; font-weight: 700; color: #FF4444; text-align: center; margin-bottom: 0.2rem; }
#     .sub-title  { font-size: 1rem; color: #888; text-align: center; margin-bottom: 2rem; }
#     .stat-box   { background: #1e1e1e; border-radius: 10px; padding: 1rem; text-align: center; border: 1px solid #333; }
#     .stat-num   { font-size: 2rem; font-weight: 700; }
#     .stat-label { font-size: 0.8rem; color: #aaa; }
#     div[data-testid="stButton"] > button {
#         width: 100%; height: 3rem; font-size: 1.1rem; font-weight: 600;
#         background: linear-gradient(135deg, #FF4444, #CC0000);
#         color: white; border: none; border-radius: 8px;
#     }
# </style>
# """, unsafe_allow_html=True)

# st.markdown('<div class="main-title">🚗 AI-Based Collision Detection System</div>', unsafe_allow_html=True)
# st.markdown('<div class="sub-title">Upload a dashcam video and detect potential collision threats in real-time</div>', unsafe_allow_html=True)

# # ─────────────────────────────────────────────
# # SIDEBAR SETTINGS
# # ─────────────────────────────────────────────
# with st.sidebar:
#     st.header("⚙️ Detection Settings")

#     st.subheader("TTC Thresholds (seconds)")
#     emergency_ttc = st.slider("🔴 Emergency TTC",  1.0, 5.0,  2.5, 0.5)
#     danger_ttc    = st.slider("🟠 Danger TTC",     2.0, 10.0, 5.0, 0.5)
#     warning_ttc   = st.slider("🟡 Warning TTC",    5.0, 20.0, 10.0, 1.0)

#     st.subheader("Detection Filters")
#     min_object_area = st.number_input("Min Object Area (px²)", 500, 10000, 3000, 500)
#     min_movement    = st.number_input("Min Movement (px)",     1,   20,    3,    1)

#     st.subheader("Speed Control")
#     speed_factor = st.slider("Output Speed (1x = normal)", 0.25, 1.0, 0.5, 0.25)
#     st.caption(f"Output will be: **{1/speed_factor:.1f}x slower**")

#     st.subheader("Object Classes")
#     detect_cars   = st.checkbox("🚗 Cars",        True)
#     detect_trucks = st.checkbox("🚛 Trucks",       True)
#     detect_buses  = st.checkbox("🚌 Buses",        True)
#     detect_motos  = st.checkbox("🏍️ Motorcycles", True)
#     detect_people = st.checkbox("🚶 Persons",      True)

#     st.subheader("Visual Options")
#     show_grid   = st.checkbox("Show Zone Grid",       True)
#     show_ttc    = st.checkbox("Show TTC Labels",      True)
#     show_paths  = st.checkbox("Show Prediction Path", True)
#     show_arrows = st.checkbox("Show Movement Arrows", True)
#     show_panel  = st.checkbox("Show Info Panel",      True)

# # ─────────────────────────────────────────────
# # ALLOWED LABELS
# # ─────────────────────────────────────────────
# allowed_labels = []
# if detect_cars:   allowed_labels.append("car")
# if detect_trucks: allowed_labels.append("truck")
# if detect_buses:  allowed_labels.append("bus")
# if detect_motos:  allowed_labels.append("motorcycle")
# if detect_people: allowed_labels.append("person")

# # ─────────────────────────────────────────────
# # STATE COLORS  (BGR)
# # ─────────────────────────────────────────────
# STATE_COLORS = {
#     "EMERGENCY BRAKE":    (0,  50, 255),
#     "EMERGENCY":          (0,   0, 255),
#     "BACKWARD EMERGENCY": (150, 0, 255),
#     "DANGER":             (0, 165, 255),
#     "BACKWARD DANGER":    (180,80, 255),
#     "BACKWARD RISK":      (0, 255, 200),
#     "WARNING":            (0, 255, 255),
#     "SIDE WARNING":       (0, 255, 255),
#     "SAFE":               (0, 255,   0),
# }

# # ─────────────────────────────────────────────
# # FILE UPLOAD
# # ─────────────────────────────────────────────
# col_upload, col_preview = st.columns([1, 1])

# with col_upload:
#     st.subheader("📂 Upload Video")
#     uploaded_file = st.file_uploader(
#         "Choose a dashcam video file",
#         type=["mp4", "avi", "mov", "mkv"],
#         help="Supported: MP4, AVI, MOV, MKV"
#     )

#     if uploaded_file:
#         file_size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
#         st.success(f"✅ **{uploaded_file.name}** ({file_size_mb:.1f} MB)")

#         tfile = tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix)
#         tfile.write(uploaded_file.read())
#         tfile.flush()
#         input_path = tfile.name

#         cap_info    = cv2.VideoCapture(input_path)
#         fps_info    = cap_info.get(cv2.CAP_PROP_FPS)
#         frames_info = int(cap_info.get(cv2.CAP_PROP_FRAME_COUNT))
#         w_info      = int(cap_info.get(cv2.CAP_PROP_FRAME_WIDTH))
#         h_info      = int(cap_info.get(cv2.CAP_PROP_FRAME_HEIGHT))
#         cap_info.release()
#         duration = frames_info / fps_info if fps_info > 0 else 0

#         st.markdown(f"""
#         | Property | Value |
#         |----------|-------|
#         | Resolution | {w_info}×{h_info} |
#         | FPS | {fps_info:.1f} |
#         | Duration | {duration:.1f}s |
#         | Total Frames | {frames_info} |
#         """)

# with col_preview:
#     st.subheader("🎬 Original Preview")
#     if uploaded_file:
#         st.video(input_path)
#     else:
#         st.info("👆 Upload a video to preview it here")

# # ─────────────────────────────────────────────
# # RUN BUTTON
# # ─────────────────────────────────────────────
# st.divider()
# if uploaded_file:
#     run_col, _ = st.columns([1, 2])
#     with run_col:
#         run_clicked = st.button("🚀 Run Collision Detection", type="primary")
# else:
#     st.warning("⚠️ Please upload a video file first.")
#     run_clicked = False

# # ─────────────────────────────────────────────
# # HELPER: draw the right-side info panel (like Image 2)
# # ─────────────────────────────────────────────
# def draw_info_panel(frame, alerts, detected_count, proc_fps,
#                     speed_factor, e_ttc, d_ttc, w_ttc):
#     h, w = frame.shape[:2]
#     panel_w = 310
#     px = w - panel_w - 8
#     py = 10

#     overlay = frame.copy()
#     cv2.rectangle(overlay, (px, py), (w - 8, py + 530), (0, 0, 0), -1)
#     cv2.addWeighted(overlay, 0.65, frame, 0.35, 0, frame)

#     y = py + 28
#     cv2.putText(frame, "COLLISION DETECTION", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
#     y += 22
#     slow_label = f"SLOW-MO: {1/speed_factor:.1f}x" if speed_factor < 1 else "NORMAL SPEED"
#     cv2.putText(frame, slow_label, (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 2)
#     y += 28

#     cv2.putText(frame, f"Objects Tracked: {detected_count}", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
#     y += 20
#     cv2.putText(frame, f"Processing: {proc_fps:.1f} FPS", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
#     y += 28

#     cv2.putText(frame, "Alert Thresholds:", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
#     y += 20
#     cv2.putText(frame, f"EMERGENCY: TTC < {e_ttc}s", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
#     y += 17
#     cv2.putText(frame, f"DANGER:    TTC < {d_ttc}s", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 165, 255), 1)
#     y += 17
#     cv2.putText(frame, f"WARNING:   TTC < {w_ttc}s", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
#     y += 28

#     cv2.putText(frame, "Active Threats:", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
#     y += 20
#     if not alerts:
#         cv2.putText(frame, "None - All Clear", (px + 8, y),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 0), 1)
#         y += 18
#     else:
#         for i, a in enumerate(alerts[:4]):
#             cv2.putText(frame, f"{i+1}. {a['label']} {a['zone']}", (px + 8, y),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.42, a['color'], 1)
#             y += 16
#             cv2.putText(frame, f"   {a['state']} (TTC:{a['ttc']:.1f}s)", (px + 8, y),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 200), 1)
#             y += 18
#     y += 8

#     cv2.putText(frame, "Visual Elements:", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
#     y += 18
#     for txt in ["-> Arrow: Movement direction",
#                 "o  Dots:  Predicted path",
#                 "[] Thick box: High threat"]:
#         cv2.putText(frame, txt, (px + 8, y),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.35, (180, 180, 180), 1)
#         y += 15
#     y += 10

#     cv2.putText(frame, "Color Legend:", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
#     y += 18
#     legend = [
#         ((0, 255,   0), "Safe / Detected"),
#         ((0, 255, 255), "Warning"),
#         ((0, 165, 255), "Danger"),
#         ((0,   0, 255), "Emergency!"),
#         ((0,  50, 255), "Emergency Brake!"),
#         ((150, 0, 255), "Backward Emergency"),
#     ]
#     for color, lbl in legend:
#         cv2.rectangle(frame, (px + 8, y - 10), (px + 24, y + 4), color, -1)
#         cv2.putText(frame, lbl, (px + 32, y),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 200), 1)
#         y += 17


# # ─────────────────────────────────────────────
# # HELPER: prediction dots
# # ─────────────────────────────────────────────
# def draw_prediction_path(frame, curr_pos, dx, dy, color, fw, fh, steps=5):
#     if abs(dx) < 2 and abs(dy) < 2:
#         return
#     cx, cy = curr_pos
#     for i in range(1, steps + 1):
#         px2 = int(cx + dx * i * 3)
#         py2 = int(cy + dy * i * 3)
#         if 0 <= px2 < fw and 0 <= py2 < fh:
#             r     = max(2, 8 - i)
#             alpha = max(0.1, 1.0 - i * 0.15)
#             ov    = frame.copy()
#             cv2.circle(ov, (px2, py2), r, color, -1)
#             cv2.addWeighted(ov, alpha, frame, 1 - alpha, 0, frame)


# # ─────────────────────────────────────────────
# # DETECTION LOOP
# # ─────────────────────────────────────────────
# if run_clicked and uploaded_file:

#     try:
#         from ultralytics import YOLO
#     except ImportError:
#         st.error("❌ `ultralytics` not installed. Run: `pip install ultralytics`")
#         st.stop()

#     class Track:
#         def __init__(self, tid, bbox, label, area, center, conf):
#             self.id = tid; self.bbox = bbox; self.label = label
#             self.area = area; self.center = center; self.confidence = conf
#             self.lost = 0; self.prev_center = None; self.prev_area = None
#             self.prev_dist = 0.0; self.was_threat = False

#         def update(self, bbox, area, center, conf):
#             self.prev_center = self.center; self.prev_area = self.area
#             self.bbox = bbox; self.area = area; self.center = center
#             self.confidence = conf; self.lost = 0

#     def compute_iou(A, B):
#         xA = max(A[0], B[0]); yA = max(A[1], B[1])
#         xB = min(A[2], B[2]); yB = min(A[3], B[3])
#         inter = max(0, xB-xA) * max(0, yB-yA)
#         if inter == 0: return 0.0
#         return inter / ((A[2]-A[0])*(A[3]-A[1]) + (B[2]-B[0])*(B[3]-B[1]) - inter + 1e-6)

#     class IoUTracker:
#         def __init__(self):
#             self.tracks = {}; self._next = 0

#         def update(self, dets):
#             for t in self.tracks.values(): t.lost += 1
#             matched = set()
#             for bbox, label, area, center, conf in dets:
#                 best_iou, best_tid = 0.20, None
#                 for tid, trk in self.tracks.items():
#                     if tid in matched or trk.label != label: continue
#                     s = compute_iou(trk.bbox, bbox)
#                     if s > best_iou: best_iou, best_tid = s, tid
#                 if best_tid:
#                     self.tracks[best_tid].update(bbox, area, center, conf)
#                     matched.add(best_tid)
#                 else:
#                     self._next += 1
#                     self.tracks[self._next] = Track(self._next, bbox, label, area, center, conf)
#             for tid in [t for t, tr in self.tracks.items() if tr.lost > 8]:
#                 del self.tracks[tid]
#             return [t for t in self.tracks.values() if t.lost == 0]

#     def get_zone(cx, cy, fw, fh):
#         cx2 = fw//2; cy2 = fh//2; zw = fw//4; zh = fh//4
#         h_z = "LEFT" if cx < cx2-zw else ("RIGHT" if cx > cx2+zw else "CENTER")
#         v_z = "TOP"  if cy < cy2-zh else ("BOTTOM" if cy > cy2+zh else "MIDDLE")
#         if h_z == "CENTER" and v_z == "MIDDLE": return "FRONT"
#         if v_z == "TOP":    return f"{h_z}-FRONT"
#         if v_z == "BOTTOM": return f"{h_z}-BACK"
#         return h_z

#     def calculate_threat(pp, cp, pa, ca, fps):
#         dx = cp[0]-pp[0]; dy = cp[1]-pp[1]
#         dist = np.sqrt(dx**2+dy**2)
#         ac = ca - pa
#         ttc_a = (ca/(ac+1e-5))/max(fps,1) if ac > 0 else 9999.0
#         ttc_v = (np.sqrt(ca)*0.5/dist)/max(fps,1) if dist > 0 else 9999.0
#         return max(0.1, min(ttc_a, ttc_v)), dist, abs(dx), dx, dy

#     # ── UI placeholders ───────────────────────────────────
#     st.subheader("⚡ Live Detection Preview")
#     live_ph    = st.empty()
#     prog_bar   = st.progress(0)
#     status_txt = st.empty()

#     st.subheader("📊 Live Statistics")
#     sc1, sc2, sc3, sc4, sc5 = st.columns(5)
#     s_emrg = sc1.empty(); s_dngr = sc2.empty()
#     s_warn = sc3.empty(); s_ebrk = sc4.empty(); s_back = sc5.empty()

#     def rstat(ph, v, lbl, col):
#         ph.markdown(
#             f'<div class="stat-box">'
#             f'<div class="stat-num" style="color:{col}">{v}</div>'
#             f'<div class="stat-label">{lbl}</div></div>',
#             unsafe_allow_html=True
#         )

#     status_txt.info("🔄 Loading YOLO model...")
#     model = YOLO("yolov8n.pt")

#     cap    = cv2.VideoCapture(input_path)
#     fps    = cap.get(cv2.CAP_PROP_FPS) or 30.0
#     width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#     total  = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

#     out_path   = tempfile.mktemp(suffix="_collision.avi")
#     output_fps = fps * speed_factor
#     out_wr     = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*'MJPG'),
#                                  output_fps, (width, height))
#     if not out_wr.isOpened():
#         out_wr = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*'XVID'),
#                                  output_fps, (width, height))

#     tracker  = IoUTracker()
#     ttc_hist = {}
#     frame_id = 0
#     e_cnt = eb_cnt = d_cnt = w_cnt = b_cnt = t_alerts = 0
#     start_t = time.time()

#     status_txt.info("🚀 Running detection — watch the live preview below!")

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret: break
#         if frame is None or frame.size == 0:
#             frame_id += 1; continue

#         results = model(frame, conf=0.40, verbose=False)
#         dets = []
#         for box in results[0].boxes:
#             cls_id = int(box.cls[0])
#             lbl    = model.names[cls_id]
#             conf   = float(box.conf[0])
#             if lbl not in allowed_labels: continue
#             x1, y1, x2, y2 = map(int, box.xyxy[0])
#             area = (x2-x1)*(y2-y1)
#             if area < min_object_area: continue
#             cx = (x1+x2)//2; cy = (y1+y2)//2
#             dets.append(((x1,y1,x2,y2), lbl, area, (cx,cy), conf))

#         active = tracker.update(dets)
#         alerts = []; highest = None; highest_score = 0; has_ebrk = False

#         if show_grid:
#             gc = (80, 80, 80)
#             cv2.line(frame,(width//4,0),(width//4,height),gc,1)
#             cv2.line(frame,(3*width//4,0),(3*width//4,height),gc,1)
#             cv2.line(frame,(0,height//4),(width,height//4),gc,1)
#             cv2.line(frame,(0,3*height//4),(width,3*height//4),gc,1)
#             cv2.putText(frame,"LEFT",(width//8,height//2),cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)
#             cv2.putText(frame,"FRONT",(width//2-40,height//2),cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)
#             cv2.putText(frame,"RIGHT",(7*width//8-40,height//2),cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)

#         for trk in active:
#             x1,y1,x2,y2 = trk.bbox; cx,cy = trk.center
#             area = trk.area; lbl = trk.label
#             zone = get_zone(cx, cy, width, height)

#             cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)
#             cv2.putText(frame,f"{lbl} #{trk.id}",(x1,y1-20),
#                         cv2.FONT_HERSHEY_SIMPLEX,0.47,(0,255,0),2)
#             cv2.putText(frame,f"[{zone}]",(x1,y1-5),
#                         cv2.FONT_HERSHEY_SIMPLEX,0.38,(0,255,0),1)
#             cv2.putText(frame,f"{trk.confidence:.2f}",(x1,y2+15),
#                         cv2.FONT_HERSHEY_SIMPLEX,0.38,(255,255,255),1)

#             if frame_id < 2 or trk.prev_center is None:
#                 continue

#             ttc, dist, lat, dx, dy = calculate_threat(
#                 trk.prev_center,(cx,cy), trk.prev_area, area, fps)

#             if dist < min_movement:
#                 trk.prev_dist = dist; continue

#             if trk.id not in ttc_hist: ttc_hist[trk.id] = []
#             ttc_hist[trk.id].append(ttc)
#             if len(ttc_hist[trk.id]) > 3: ttc_hist[trk.id].pop(0)
#             s_ttc = float(np.mean(ttc_hist[trk.id]))

#             state = "SAFE"; color = (0,255,0); score = 0
#             ac    = area - trk.prev_area
#             ar    = area / (trk.prev_area + 1e-5)

#             if (trk.prev_dist >= 10 and dist < trk.prev_dist*0.3 or ar < 0.82) and trk.was_threat:
#                 state = "EMERGENCY BRAKE"; color = STATE_COLORS["EMERGENCY BRAKE"]
#                 score = 105; has_ebrk = True; eb_cnt += 1

#             if state == "SAFE" and dy > 8 and ac > 500:
#                 b_cnt += 1
#                 if s_ttc < danger_ttc:
#                     state="BACKWARD EMERGENCY"; color=STATE_COLORS["BACKWARD EMERGENCY"]; score=95
#                 elif s_ttc < warning_ttc:
#                     state="BACKWARD DANGER";    color=STATE_COLORS["BACKWARD DANGER"];    score=75
#                 else:
#                     state="BACKWARD RISK";      color=STATE_COLORS["BACKWARD RISK"];      score=55

#             if state == "SAFE":
#                 if s_ttc < emergency_ttc:
#                     state="EMERGENCY"; color=STATE_COLORS["EMERGENCY"]; score=100; e_cnt+=1
#                 elif s_ttc < danger_ttc:
#                     state="DANGER";    color=STATE_COLORS["DANGER"];    score=70;  d_cnt+=1
#                 elif s_ttc < warning_ttc:
#                     state="WARNING";   color=STATE_COLORS["WARNING"];   score=40;  w_cnt+=1

#             if lat > 20 and zone in ["LEFT","RIGHT"] and score < 40:
#                 state="SIDE WARNING"; color=STATE_COLORS["SIDE WARNING"]; score=max(score,35)

#             if (x1<60 or x2>width-60 or y1<60 or y2>height-60) and area<15000:
#                 score *= 0.5

#             trk.was_threat = state != "SAFE"
#             trk.prev_dist  = dist

#             if state != "SAFE":
#                 t_alerts += 1
#                 a = dict(bbox=(x1,y1,x2,y2), state=state, color=color,
#                          ttc=s_ttc, label=lbl, zone=zone, score=score,
#                          dist=dist, curr=(cx,cy), dx=dx, dy=dy)
#                 alerts.append(a)
#                 if score > highest_score:
#                     highest_score = score; highest = a

#             if show_arrows and trk.prev_center and dist > 5:
#                 arr_col = color if state != "SAFE" else (100,100,255)
#                 cv2.arrowedLine(frame, trk.prev_center,(cx,cy),arr_col,2,tipLength=0.4)

#         for a in alerts:
#             x1,y1,x2,y2 = a['bbox']
#             thick = 6 if a['score']>50 else 4
#             cv2.rectangle(frame,(x1,y1),(x2,y2),a['color'],thick)
#             cv2.putText(frame,f"{a['label']} — {a['state']}",(x1,y1-40),
#                         cv2.FONT_HERSHEY_SIMPLEX,0.6,a['color'],2)
#             if show_ttc:
#                 cv2.putText(frame,f"TTC: {a['ttc']:.1f}s | Move: {a['dist']:.0f}px",
#                             (x1,y1-20),cv2.FONT_HERSHEY_SIMPLEX,0.42,a['color'],1)
#             if show_paths:
#                 draw_prediction_path(frame,a['curr'],a['dx'],a['dy'],
#                                      a['color'],width,height)

#         if has_ebrk and frame_id % 6 < 3:
#             cv2.rectangle(frame,(0,0),(width-1,height-1),(0,0,255),20)
#             txt = "!! EMERGENCY BRAKE !!"
#             ts  = cv2.getTextSize(txt,cv2.FONT_HERSHEY_DUPLEX,1.6,4)[0]
#             cv2.putText(frame,txt,((width-ts[0])//2,height//2),
#                         cv2.FONT_HERSHEY_DUPLEX,1.6,(0,50,255),4)

#         if highest:
#             main_txt   = f"ALERT: {highest['zone']} {highest['state']}"
#             main_color = STATE_COLORS.get(highest['state'],(0,0,255))
#         else:
#             main_txt   = "STATUS: ALL CLEAR"
#             main_color = (0,255,0)

#         ov = frame.copy()
#         cv2.rectangle(ov,(0,0),(760,90),(0,0,0),-1)
#         cv2.addWeighted(ov,0.55,frame,0.45,0,frame)
#         cv2.putText(frame,main_txt,(20,60),cv2.FONT_HERSHEY_SIMPLEX,1.2,main_color,3)

#         elapsed = time.time()-start_t
#         pfps = (frame_id+1)/elapsed if elapsed > 0 else 0
#         cv2.putText(frame,f"Tracking: {len(active)}",(20,100),
#                     cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),2)
#         cv2.putText(frame,f"FPS: {pfps:.1f}",(width-160,35),
#                     cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,255),2)

#         if show_panel:
#             draw_info_panel(frame, alerts, len(active), pfps,
#                             speed_factor, emergency_ttc, danger_ttc, warning_ttc)

#         out_wr.write(frame)
#         frame_id += 1

#         if frame_id % 5 == 0 or frame_id == total:
#             pct = frame_id / max(total, 1)
#             prog_bar.progress(min(pct, 1.0))
#             status_txt.info(f"⚙️ Processing frame {frame_id}/{total}  ({pct*100:.1f}%)")

#             disp = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#             live_ph.image(disp,
#                           caption=f"Frame {frame_id}/{total} — {main_txt}",
#                           use_container_width=True)

#             rstat(s_emrg, e_cnt,  "🔴 Emergency",      "#FF2222")
#             rstat(s_dngr, d_cnt,  "🟠 Danger",          "#FF8800")
#             rstat(s_warn, w_cnt,  "🟡 Warning",          "#FFFF00")
#             rstat(s_ebrk, eb_cnt, "🛑 Emerg. Brake",     "#FF4400")
#             rstat(s_back, b_cnt,  "🔵 Backward Events",  "#00AAFF")

#     cap.release()
#     out_wr.release()

#     prog_bar.progress(1.0)
#     status_txt.success("✅ Detection complete!")

#     mp4_path = out_path.replace(".avi", ".mp4")
#     os.system(f'ffmpeg -y -i "{out_path}" -vcodec libx264 "{mp4_path}" 2>/dev/null')
#     final_path = mp4_path if os.path.exists(mp4_path) and os.path.getsize(mp4_path) > 1000 else out_path

#     st.divider()
#     st.subheader("🏁 Detection Summary")
#     c1,c2,c3,c4,c5 = st.columns(5)
#     c1.metric("🔴 Emergency",    e_cnt)
#     c2.metric("🟠 Danger",       d_cnt)
#     c3.metric("🟡 Warning",      w_cnt)
#     c4.metric("🛑 Emerg. Brake", eb_cnt)
#     c5.metric("🔵 Backward",     b_cnt)

#     st.markdown(f"""
#     | Metric | Value |
#     |--------|-------|
#     | Frames processed | {frame_id} |
#     | Total alert events | {t_alerts} |
#     | Avg processing speed | {frame_id/(time.time()-start_t):.1f} FPS |
#     | Output duration | {frame_id/(output_fps if output_fps > 0 else fps):.1f}s |
#     """)

#     st.subheader("📥 Output Video (with all overlays)")
#     st.video(final_path)

#     with open(final_path, "rb") as f:
#         ext = "mp4" if final_path.endswith(".mp4") else "avi"
#         st.download_button(
#             label=f"⬇️ Download Processed Video ({ext.upper()})",
#             data=f,
#             file_name=f"{Path(uploaded_file.name).stem}_collision.{ext}",
#             mime=f"video/{ext}",
#             use_container_width=True
#         )



#version 3 
# import streamlit as st
# import cv2
# import numpy as np
# import time
# import os
# import tempfile
# from pathlib import Path

# st.set_page_config(
#     page_title="AI Collision Detection",
#     page_icon="🚗",
#     layout="wide"
# )

# st.markdown("""
# <style>
#     .main-title { font-size: 2.2rem; font-weight: 700; color: #FF4444; text-align: center; margin-bottom: 0.2rem; }
#     .sub-title  { font-size: 1rem; color: #888; text-align: center; margin-bottom: 2rem; }
#     .metric-card {
#         background: #1a1a1a; border-radius: 12px; padding: 1.1rem 0.5rem;
#         text-align: center; border: 1px solid #2a2a2a;
#     }
#     .metric-val   { font-size: 2.4rem; font-weight: 800; line-height: 1; }
#     .metric-label { font-size: 0.78rem; color: #aaa; margin-top: 4px; }
#     .threat-row {
#         background: #111; border-left: 4px solid;
#         border-radius: 6px; padding: 0.5rem 0.8rem;
#         margin-bottom: 6px; font-size: 0.85rem;
#     }
#     div[data-testid="stButton"] > button {
#         width: 100%; height: 3.2rem; font-size: 1.2rem; font-weight: 700;
#         background: linear-gradient(135deg, #FF4444, #CC0000);
#         color: white; border: none; border-radius: 8px;
#     }
#     div[data-testid="stButton"] > button:hover {
#         background: linear-gradient(135deg, #FF6666, #EE2222);
#     }
# </style>
# """, unsafe_allow_html=True)

# st.markdown('<div class="main-title">🚗 AI-Based Collision Detection System</div>', unsafe_allow_html=True)
# st.markdown('<div class="sub-title">Upload a dashcam video and detect potential collision threats</div>', unsafe_allow_html=True)

# # ─────────────────────────────────────────────
# # CONSTANTS
# # ─────────────────────────────────────────────
# EMERGENCY_TTC   = 2.5
# DANGER_TTC      = 5.0
# WARNING_TTC     = 10.0
# MIN_OBJECT_AREA = 3000
# MIN_MOVEMENT    = 3
# SPEED_FACTOR    = 0.5

# STATE_COLORS = {
#     "EMERGENCY BRAKE":    (0,  50, 255),
#     "EMERGENCY":          (0,   0, 255),
#     "BACKWARD EMERGENCY": (150, 0, 255),
#     "DANGER":             (0, 165, 255),
#     "BACKWARD DANGER":    (180,80, 255),
#     "BACKWARD RISK":      (0, 255, 200),
#     "WARNING":            (0, 255, 255),
#     "SIDE WARNING":       (0, 255, 255),
#     "SAFE":               (0, 255,   0),
# }

# STATE_HTML_COLORS = {
#     "EMERGENCY":          "#FF2222",
#     "EMERGENCY BRAKE":    "#FF4400",
#     "DANGER":             "#FF8800",
#     "BACKWARD EMERGENCY": "#AA00FF",
#     "BACKWARD DANGER":    "#CC55FF",
#     "BACKWARD RISK":      "#00FFCC",
#     "WARNING":            "#FFFF00",
#     "SIDE WARNING":       "#FFFF00",
#     "SAFE":               "#00FF88",
# }

# # ─────────────────────────────────────────────
# # STEP 1 — UPLOAD VIDEO
# # ─────────────────────────────────────────────
# st.subheader("📂 Step 1: Upload Video")
# uploaded_file = st.file_uploader(
#     "Choose a dashcam video file",
#     type=["mp4", "avi", "mov", "mkv"],
#     help="Supported formats: MP4, AVI, MOV, MKV"
# )

# input_path = None
# if uploaded_file:
#     file_size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
#     st.success(f"✅ **{uploaded_file.name}** ({file_size_mb:.1f} MB) uploaded successfully")
#     tfile = tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix)
#     tfile.write(uploaded_file.read())
#     tfile.flush()
#     input_path = tfile.name
#     st.video(input_path)

# # ─────────────────────────────────────────────
# # STEP 2 — RUN BUTTON
# # ─────────────────────────────────────────────
# st.divider()
# st.subheader("🚀 Step 2: Run Collision Detection")

# if not uploaded_file:
#     st.warning("⚠️ Please upload a video file first (Step 1).")
#     run_clicked = False
# else:
#     run_clicked = st.button("🚀 Run Collision Detection", type="primary")

# # ─────────────────────────────────────────────
# # HELPER: Right-side info panel INSIDE video
# # ─────────────────────────────────────────────
# def draw_info_panel(frame, alerts, detected_count, proc_fps):
#     h, w = frame.shape[:2]
#     px = w - 318
#     py = 10

#     overlay = frame.copy()
#     cv2.rectangle(overlay, (px, py), (w - 8, py + 530), (0, 0, 0), -1)
#     cv2.addWeighted(overlay, 0.65, frame, 0.35, 0, frame)

#     y = py + 28
#     cv2.putText(frame, "COLLISION DETECTION", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
#     y += 22
#     slow_label = f"SLOW-MO: {1/SPEED_FACTOR:.1f}x" if SPEED_FACTOR < 1 else "NORMAL SPEED"
#     cv2.putText(frame, slow_label, (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 2)
#     y += 28
#     cv2.putText(frame, f"Objects Tracked: {detected_count}", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
#     y += 20
#     cv2.putText(frame, f"Processing: {proc_fps:.1f} FPS", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
#     y += 28

#     cv2.putText(frame, "Alert Thresholds:", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
#     y += 20
#     cv2.putText(frame, f"EMERGENCY: TTC < {EMERGENCY_TTC}s", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
#     y += 17
#     cv2.putText(frame, f"DANGER:    TTC < {DANGER_TTC}s", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 165, 255), 1)
#     y += 17
#     cv2.putText(frame, f"WARNING:   TTC < {WARNING_TTC}s", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
#     y += 28

#     cv2.putText(frame, "Active Threats:", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
#     y += 20
#     if not alerts:
#         cv2.putText(frame, "None - All Clear", (px + 8, y),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 0), 1)
#         y += 18
#     else:
#         for i, a in enumerate(alerts[:4]):
#             cv2.putText(frame, f"{i+1}. {a['label']} {a['zone']}", (px + 8, y),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.42, a['color'], 1)
#             y += 16
#             cv2.putText(frame, f"   {a['state']} (TTC:{a['ttc']:.1f}s)", (px + 8, y),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 200), 1)
#             y += 18
#     y += 8

#     cv2.putText(frame, "Visual Elements:", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
#     y += 18
#     for txt in ["-> Arrow: Movement direction",
#                 "o  Dots:  Predicted path",
#                 "[] Thick box: High threat"]:
#         cv2.putText(frame, txt, (px + 8, y),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.35, (180, 180, 180), 1)
#         y += 15
#     y += 10

#     cv2.putText(frame, "Color Legend:", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
#     y += 18
#     legend = [
#         ((0, 255,   0), "Safe / Detected"),
#         ((0, 255, 255), "Warning"),
#         ((0, 165, 255), "Danger"),
#         ((0,   0, 255), "Emergency!"),
#         ((0,  50, 255), "Emergency Brake!"),
#         ((150, 0, 255), "Backward Emergency"),
#     ]
#     for color, lbl in legend:
#         cv2.rectangle(frame, (px + 8, y - 10), (px + 24, y + 4), color, -1)
#         cv2.putText(frame, lbl, (px + 32, y),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 200), 1)
#         y += 17


# # ─────────────────────────────────────────────
# # HELPER: Metric cards BELOW the video
# # ─────────────────────────────────────────────
# def render_metric_cards(ph_stats, col_threats, col_info,
#                          e_cnt, eb_cnt, d_cnt, w_cnt, b_cnt,
#                          alerts, proc_fps, detected_count):
#     ph_stats.markdown(f"""
#     <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-bottom:14px;">
#         <div class="metric-card"><div class="metric-val" style="color:#FF2222">{e_cnt}</div><div class="metric-label">🔴 Emergency</div></div>
#         <div class="metric-card"><div class="metric-val" style="color:#FF8800">{d_cnt}</div><div class="metric-label">🟠 Danger</div></div>
#         <div class="metric-card"><div class="metric-val" style="color:#FFFF00">{w_cnt}</div><div class="metric-label">🟡 Warning</div></div>
#         <div class="metric-card"><div class="metric-val" style="color:#FF4400">{eb_cnt}</div><div class="metric-label">🛑 Emerg. Brake</div></div>
#         <div class="metric-card"><div class="metric-val" style="color:#00AAFF">{b_cnt}</div><div class="metric-label">🔵 Backward</div></div>
#     </div>
#     """, unsafe_allow_html=True)

#     with col_threats:
#         if not alerts:
#             st.markdown("**Active Threats:** ✅ None — All Clear")
#         else:
#             st.markdown("**Active Threats:**")
#             for a in alerts[:5]:
#                 bc = STATE_HTML_COLORS.get(a['state'], '#888')
#                 st.markdown(
#                     f'<div class="threat-row" style="border-color:{bc}">'
#                     f'<b style="color:{bc}">{a["state"]}</b> &nbsp;|&nbsp; '
#                     f'{a["label"]} [{a["zone"]}] &nbsp;|&nbsp; TTC: {a["ttc"]:.1f}s'
#                     f'</div>',
#                     unsafe_allow_html=True
#                 )

#     with col_info:
#         st.markdown(f"""
# **Detection Info:**

# | | |
# |---|---|
# | 🔴 Emergency | TTC < {EMERGENCY_TTC}s |
# | 🟠 Danger | TTC < {DANGER_TTC}s |
# | 🟡 Warning | TTC < {WARNING_TTC}s |
# | 👁 Tracking | {detected_count} objects |
# | ⚡ Speed | {proc_fps:.1f} FPS |
# """)


# # ─────────────────────────────────────────────
# # HELPER: Prediction path dots
# # ─────────────────────────────────────────────
# def draw_prediction_path(frame, curr_pos, dx, dy, color, fw, fh, steps=5):
#     if abs(dx) < 2 and abs(dy) < 2:
#         return
#     cx, cy = curr_pos
#     for i in range(1, steps + 1):
#         px2 = int(cx + dx * i * 3)
#         py2 = int(cy + dy * i * 3)
#         if 0 <= px2 < fw and 0 <= py2 < fh:
#             ov = frame.copy()
#             cv2.circle(ov, (px2, py2), max(2, 8-i), color, -1)
#             cv2.addWeighted(ov, max(0.1, 1.0-i*0.15), frame, min(0.9, i*0.15), 0, frame)


# # ─────────────────────────────────────────────
# # HELPER: Detect vehicle fallen → DANGER
# # ─────────────────────────────────────────────
# def is_vehicle_fallen(trk, dx, dy, area):
#     if trk.prev_area is None:
#         return False
#     x1, y1, x2, y2 = trk.bbox
#     box_w = x2 - x1; box_h = y2 - y1
#     if box_h == 0: return False
#     aspect = box_w / box_h
#     dist   = np.sqrt(dx**2 + dy**2)
#     return (trk.prev_dist > 8 and dist < trk.prev_dist * 0.4
#             and aspect > 1.8 and area > 5000)


# # ─────────────────────────────────────────────
# # TRACKER
# # ─────────────────────────────────────────────
# class Track:
#     def __init__(self, tid, bbox, label, area, center, conf):
#         self.id=tid; self.bbox=bbox; self.label=label
#         self.area=area; self.center=center; self.confidence=conf
#         self.lost=0; self.prev_center=None; self.prev_area=None
#         self.prev_dist=0.0; self.was_threat=False

#     def update(self, bbox, area, center, conf):
#         self.prev_center=self.center; self.prev_area=self.area
#         self.bbox=bbox; self.area=area; self.center=center
#         self.confidence=conf; self.lost=0


# def compute_iou(A, B):
#     xA=max(A[0],B[0]); yA=max(A[1],B[1])
#     xB=min(A[2],B[2]); yB=min(A[3],B[3])
#     inter=max(0,xB-xA)*max(0,yB-yA)
#     if inter==0: return 0.0
#     return inter/((A[2]-A[0])*(A[3]-A[1])+(B[2]-B[0])*(B[3]-B[1])-inter+1e-6)


# class IoUTracker:
#     def __init__(self):
#         self.tracks={}; self._next=0

#     def update(self, dets):
#         for t in self.tracks.values(): t.lost+=1
#         matched=set()
#         for bbox,label,area,center,conf in dets:
#             best_iou,best_tid=0.20,None
#             for tid,trk in self.tracks.items():
#                 if tid in matched or trk.label!=label: continue
#                 s=compute_iou(trk.bbox,bbox)
#                 if s>best_iou: best_iou,best_tid=s,tid
#             if best_tid:
#                 self.tracks[best_tid].update(bbox,area,center,conf)
#                 matched.add(best_tid)
#             else:
#                 self._next+=1
#                 self.tracks[self._next]=Track(self._next,bbox,label,area,center,conf)
#         for tid in [t for t,tr in self.tracks.items() if tr.lost>8]:
#             del self.tracks[tid]
#         return [t for t in self.tracks.values() if t.lost==0]


# def get_zone(cx,cy,fw,fh):
#     cx2=fw//2; cy2=fh//2; zw=fw//4; zh=fh//4
#     h_z="LEFT" if cx<cx2-zw else ("RIGHT" if cx>cx2+zw else "CENTER")
#     v_z="TOP"  if cy<cy2-zh else ("BOTTOM" if cy>cy2+zh else "MIDDLE")
#     if h_z=="CENTER" and v_z=="MIDDLE": return "FRONT"
#     if v_z=="TOP":    return f"{h_z}-FRONT"
#     if v_z=="BOTTOM": return f"{h_z}-BACK"
#     return h_z


# def calculate_threat(pp,cp,pa,ca,fps):
#     dx=cp[0]-pp[0]; dy=cp[1]-pp[1]
#     dist=np.sqrt(dx**2+dy**2)
#     ac=ca-pa
#     ttc_a=(ca/(ac+1e-5))/max(fps,1) if ac>0 else 9999.0
#     ttc_v=(np.sqrt(ca)*0.5/dist)/max(fps,1) if dist>0 else 9999.0
#     return max(0.1,min(ttc_a,ttc_v)),dist,abs(dx),dx,dy


# # ─────────────────────────────────────────────
# # DETECTION LOOP
# # ─────────────────────────────────────────────
# if run_clicked and uploaded_file:

#     try:
#         from ultralytics import YOLO
#     except ImportError:
#         st.error("❌ `ultralytics` not installed. Run: `pip install ultralytics`")
#         st.stop()

#     st.divider()
#     st.subheader("⚡ Live Detection Preview")

#     live_ph  = st.empty()
#     prog_bar = st.progress(0)
#     status   = st.empty()

#     st.markdown("---")
#     st.markdown("#### 📊 Live Detection Metrics")
#     ph_stats = st.empty()
#     col_threats, col_info = st.columns([3, 2])

#     status.info("🔄 Loading YOLO model...")
#     model = YOLO("yolov8n.pt")

#     cap    = cv2.VideoCapture(input_path)
#     fps    = cap.get(cv2.CAP_PROP_FPS) or 30.0
#     width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#     total  = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

#     out_path   = tempfile.mktemp(suffix="_collision.avi")
#     output_fps = fps * SPEED_FACTOR
#     out_wr     = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*'MJPG'),
#                                  output_fps, (width, height))
#     if not out_wr.isOpened():
#         out_wr = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*'XVID'),
#                                  output_fps, (width, height))

#     tracker  = IoUTracker()
#     ttc_hist = {}
#     frame_id = 0
#     e_cnt=eb_cnt=d_cnt=w_cnt=b_cnt=0
#     start_t  = time.time()
#     main_txt   = "STATUS: ALL CLEAR"
#     main_color = (0, 255, 0)

#     status.info("🚀 Detecting — live preview updating below...")

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret: break
#         if frame is None or frame.size == 0:
#             frame_id += 1; continue

#         results = model(frame, conf=0.40, verbose=False)
#         dets = []
#         for box in results[0].boxes:
#             cls_id=int(box.cls[0]); lbl=model.names[cls_id]; conf=float(box.conf[0])
#             if lbl not in ["car","truck","bus","motorcycle","person"]: continue
#             x1,y1,x2,y2=map(int,box.xyxy[0])
#             area=(x2-x1)*(y2-y1)
#             if area < MIN_OBJECT_AREA: continue
#             cx=(x1+x2)//2; cy=(y1+y2)//2
#             dets.append(((x1,y1,x2,y2),lbl,area,(cx,cy),conf))

#         active  = tracker.update(dets)
#         alerts  = []; highest=None; highest_score=0; has_ebrk=False

#         # Zone grid
#         gc = (80,80,80)
#         cv2.line(frame,(width//4,0),(width//4,height),gc,1)
#         cv2.line(frame,(3*width//4,0),(3*width//4,height),gc,1)
#         cv2.line(frame,(0,height//4),(width,height//4),gc,1)
#         cv2.line(frame,(0,3*height//4),(width,3*height//4),gc,1)
#         cv2.putText(frame,"LEFT",  (width//8,height//2),      cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)
#         cv2.putText(frame,"FRONT", (width//2-40,height//2),   cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)
#         cv2.putText(frame,"RIGHT", (7*width//8-40,height//2), cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)

#         for trk in active:
#             x1,y1,x2,y2=trk.bbox; cx,cy=trk.center
#             area=trk.area; lbl=trk.label
#             zone=get_zone(cx,cy,width,height)

#             cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)
#             cv2.putText(frame,f"{lbl} #{trk.id}",(x1,y1-20),
#                         cv2.FONT_HERSHEY_SIMPLEX,0.47,(0,255,0),2)
#             cv2.putText(frame,f"[{zone}]",(x1,y1-5),
#                         cv2.FONT_HERSHEY_SIMPLEX,0.38,(0,255,0),1)
#             cv2.putText(frame,f"{trk.confidence:.2f}",(x1,y2+15),
#                         cv2.FONT_HERSHEY_SIMPLEX,0.38,(255,255,255),1)

#             if frame_id < 2 or trk.prev_center is None:
#                 continue

#             ttc,dist,lat,dx,dy=calculate_threat(
#                 trk.prev_center,(cx,cy),trk.prev_area,area,fps)

#             if dist < MIN_MOVEMENT:
#                 trk.prev_dist=dist; continue

#             if trk.id not in ttc_hist: ttc_hist[trk.id]=[]
#             ttc_hist[trk.id].append(ttc)
#             if len(ttc_hist[trk.id])>3: ttc_hist[trk.id].pop(0)
#             s_ttc=float(np.mean(ttc_hist[trk.id]))

#             state="SAFE"; color=(0,255,0); score=0
#             ac=area-trk.prev_area; ar=area/(trk.prev_area+1e-5)

#             # Vehicle fallen → DANGER
#             if is_vehicle_fallen(trk,dx,dy,area):
#                 state="DANGER"; color=STATE_COLORS["DANGER"]
#                 score=70; d_cnt+=1
#                 cv2.putText(frame,"VEHICLE FALLEN!",(x1,y1-55),
#                             cv2.FONT_HERSHEY_SIMPLEX,0.55,color,2)

#             # Emergency brake
#             elif (trk.prev_dist>=10 and dist<trk.prev_dist*0.3 or ar<0.82) and trk.was_threat:
#                 state="EMERGENCY BRAKE"; color=STATE_COLORS["EMERGENCY BRAKE"]
#                 score=105; has_ebrk=True; eb_cnt+=1

#             # Backward movement
#             elif dy>8 and ac>500:
#                 b_cnt+=1
#                 if s_ttc<DANGER_TTC:
#                     state="BACKWARD EMERGENCY"; color=STATE_COLORS["BACKWARD EMERGENCY"]; score=95
#                 elif s_ttc<WARNING_TTC:
#                     state="BACKWARD DANGER";    color=STATE_COLORS["BACKWARD DANGER"];    score=75
#                 else:
#                     state="BACKWARD RISK";      color=STATE_COLORS["BACKWARD RISK"];      score=55

#             # TTC-based alerts
#             elif state=="SAFE":
#                 if s_ttc<EMERGENCY_TTC:
#                     state="EMERGENCY"; color=STATE_COLORS["EMERGENCY"]; score=100; e_cnt+=1
#                 elif s_ttc<DANGER_TTC:
#                     state="DANGER";    color=STATE_COLORS["DANGER"];    score=70;  d_cnt+=1
#                 elif s_ttc<WARNING_TTC:
#                     state="WARNING";   color=STATE_COLORS["WARNING"];   score=40;  w_cnt+=1

#             # Side warning
#             if lat>20 and zone in ["LEFT","RIGHT"] and score<40:
#                 state="SIDE WARNING"; color=STATE_COLORS["SIDE WARNING"]; score=max(score,35)

#             # Edge penalty
#             if (x1<60 or x2>width-60 or y1<60 or y2>height-60) and area<15000:
#                 score*=0.5

#             trk.was_threat=state!="SAFE"; trk.prev_dist=dist

#             if state!="SAFE":
#                 a=dict(bbox=(x1,y1,x2,y2),state=state,color=color,ttc=s_ttc,
#                        label=lbl,zone=zone,score=score,dist=dist,
#                        curr=(cx,cy),dx=dx,dy=dy)
#                 alerts.append(a)
#                 if score>highest_score: highest_score=score; highest=a

#             # Movement arrows
#             if trk.prev_center and dist>5:
#                 cv2.arrowedLine(frame,trk.prev_center,(cx,cy),
#                                 color if state!="SAFE" else (100,100,255),2,tipLength=0.4)

#         # Alert boxes
#         for a in alerts:
#             x1,y1,x2,y2=a['bbox']
#             cv2.rectangle(frame,(x1,y1),(x2,y2),a['color'],6 if a['score']>50 else 4)
#             cv2.putText(frame,f"{a['label']} — {a['state']}",(x1,y1-40),
#                         cv2.FONT_HERSHEY_SIMPLEX,0.6,a['color'],2)
#             cv2.putText(frame,f"TTC: {a['ttc']:.1f}s | Move: {a['dist']:.0f}px",
#                         (x1,y1-20),cv2.FONT_HERSHEY_SIMPLEX,0.42,a['color'],1)
#             draw_prediction_path(frame,a['curr'],a['dx'],a['dy'],a['color'],width,height)

#         # Emergency brake flash
#         if has_ebrk and frame_id%6<3:
#             cv2.rectangle(frame,(0,0),(width-1,height-1),(0,0,255),20)
#             txt="!! EMERGENCY BRAKE !!"
#             ts=cv2.getTextSize(txt,cv2.FONT_HERSHEY_DUPLEX,1.6,4)[0]
#             cv2.putText(frame,txt,((width-ts[0])//2,height//2),
#                         cv2.FONT_HERSHEY_DUPLEX,1.6,(0,50,255),4)

#         # Main banner
#         if highest:
#             main_txt  =f"ALERT: {highest['zone']} {highest['state']}"
#             main_color=STATE_COLORS.get(highest['state'],(0,0,255))
#         else:
#             main_txt  ="STATUS: ALL CLEAR"
#             main_color=(0,255,0)

#         elapsed=time.time()-start_t
#         pfps=(frame_id+1)/elapsed if elapsed>0 else 0

#         ov=frame.copy()
#         cv2.rectangle(ov,(0,0),(860,100),(0,0,0),-1)
#         cv2.addWeighted(ov,0.55,frame,0.45,0,frame)
#         cv2.putText(frame,main_txt,(20,60),cv2.FONT_HERSHEY_SIMPLEX,1.2,main_color,3)
#         cv2.putText(frame,f"Tracking: {len(active)}",(20,95),
#                     cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),2)
#         cv2.putText(frame,f"FPS: {pfps:.1f}",(width-160,35),
#                     cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,255),2)

#         # Right-side info panel inside video
#         draw_info_panel(frame, alerts, len(active), pfps)

#         out_wr.write(frame)
#         frame_id+=1

#         # Update UI every 5 frames
#         if frame_id%5==0 or frame_id==total:
#             prog_bar.progress(min(frame_id/max(total,1),1.0))
#             status.info(f"⚙️ Frame {frame_id}/{total}  ({100*frame_id/max(total,1):.1f}%)")

#             live_ph.image(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB),
#                           caption=f"Frame {frame_id}/{total} — {main_txt}",
#                           use_container_width=True)

#             render_metric_cards(ph_stats, col_threats, col_info,
#                                  e_cnt, eb_cnt, d_cnt, w_cnt, b_cnt,
#                                  alerts, pfps, len(active))

#     cap.release()
#     out_wr.release()
#     prog_bar.progress(1.0)
#     status.success("✅ Detection complete!")

#     # Convert to MP4
#     mp4_path=out_path.replace(".avi",".mp4")
#     os.system(f'ffmpeg -y -i "{out_path}" -vcodec libx264 "{mp4_path}" 2>/dev/null')
#     final_path=mp4_path if os.path.exists(mp4_path) and os.path.getsize(mp4_path)>1000 else out_path

#     # Output video + download
#     st.divider()
#     st.subheader("📥 Output Video")
#     st.video(final_path)

#     with open(final_path,"rb") as f:
#         ext="mp4" if final_path.endswith(".mp4") else "avi"
#         st.download_button(
#             label=f"⬇️ Download Processed Video ({ext.upper()})",
#             data=f,
#             file_name=f"{Path(uploaded_file.name).stem}_collision.{ext}",
#             mime=f"video/{ext}",
#             use_container_width=True
#         )


#version 4 
# import streamlit as st
# import cv2
# import numpy as np
# import time
# import os
# import tempfile
# from pathlib import Path

# st.set_page_config(
#     page_title="AI Collision Detection",
#     page_icon="🚗",
#     layout="wide"
# )

# st.markdown("""
# <style>
#     .main-title { font-size: 2.2rem; font-weight: 700; color: #FF4444; text-align: center; margin-bottom: 0.2rem; }
#     .sub-title  { font-size: 1rem; color: #888; text-align: center; margin-bottom: 2rem; }
#     div[data-testid="stButton"] > button {
#         width: 100%; height: 3.2rem; font-size: 1.2rem; font-weight: 700;
#         background: linear-gradient(135deg, #FF4444, #CC0000);
#         color: white; border: none; border-radius: 8px;
#     }
#     div[data-testid="stButton"] > button:hover {
#         background: linear-gradient(135deg, #FF6666, #EE2222);
#     }
# </style>
# """, unsafe_allow_html=True)

# st.markdown('<div class="main-title">🚗 AI-Based Collision Detection System</div>', unsafe_allow_html=True)
# st.markdown('<div class="sub-title">Upload a dashcam video and detect potential collision threats</div>', unsafe_allow_html=True)

# # ─────────────────────────────────────────────
# # CONSTANTS
# # ─────────────────────────────────────────────
# EMERGENCY_TTC   = 2.5
# DANGER_TTC      = 5.0
# WARNING_TTC     = 10.0
# MIN_OBJECT_AREA = 3000
# MIN_MOVEMENT    = 3
# SPEED_FACTOR    = 0.5

# STATE_COLORS = {
#     "EMERGENCY BRAKE":    (0,  50, 255),
#     "EMERGENCY":          (0,   0, 255),
#     "BACKWARD EMERGENCY": (150, 0, 255),
#     "DANGER":             (0, 165, 255),
#     "BACKWARD DANGER":    (180,80, 255),
#     "BACKWARD RISK":      (0, 255, 200),
#     "WARNING":            (0, 255, 255),
#     "SIDE WARNING":       (0, 255, 255),
#     "SAFE":               (0, 255,   0),
# }

# # ─────────────────────────────────────────────
# # STEP 1 — UPLOAD VIDEO
# # ─────────────────────────────────────────────
# st.subheader("📂 Step 1: Upload Video")
# uploaded_file = st.file_uploader(
#     "Choose a dashcam video file",
#     type=["mp4", "avi", "mov", "mkv"],
#     help="Supported formats: MP4, AVI, MOV, MKV"
# )

# input_path = None
# if uploaded_file:
#     file_size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
#     st.success(f"✅ **{uploaded_file.name}** ({file_size_mb:.1f} MB) uploaded successfully")
#     tfile = tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix)
#     tfile.write(uploaded_file.read())
#     tfile.flush()
#     input_path = tfile.name
#     st.video(input_path)

# # ─────────────────────────────────────────────
# # STEP 2 — RUN BUTTON
# # ─────────────────────────────────────────────
# st.divider()
# st.subheader("🚀 Step 2: Run Collision Detection")

# if not uploaded_file:
#     st.warning("⚠️ Please upload a video file first (Step 1).")
#     run_clicked = False
# else:
#     run_clicked = st.button("🚀 Run Collision Detection", type="primary")

# # ─────────────────────────────────────────────
# # HELPER: Right-side info panel INSIDE video
# # ─────────────────────────────────────────────
# def draw_info_panel(frame, alerts, detected_count, proc_fps):
#     h, w = frame.shape[:2]
#     px = w - 318
#     py = 10

#     overlay = frame.copy()
#     cv2.rectangle(overlay, (px, py), (w - 8, py + 530), (0, 0, 0), -1)
#     cv2.addWeighted(overlay, 0.65, frame, 0.35, 0, frame)

#     y = py + 28
#     cv2.putText(frame, "COLLISION DETECTION", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
#     y += 22
#     slow_label = f"SLOW-MO: {1/SPEED_FACTOR:.1f}x" if SPEED_FACTOR < 1 else "NORMAL SPEED"
#     cv2.putText(frame, slow_label, (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 2)
#     y += 28
#     cv2.putText(frame, f"Objects Tracked: {detected_count}", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
#     y += 20
#     cv2.putText(frame, f"Processing: {proc_fps:.1f} FPS", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
#     y += 28

#     cv2.putText(frame, "Alert Thresholds:", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
#     y += 20
#     cv2.putText(frame, f"EMERGENCY: TTC < {EMERGENCY_TTC}s", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
#     y += 17
#     cv2.putText(frame, f"DANGER:    TTC < {DANGER_TTC}s", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 165, 255), 1)
#     y += 17
#     cv2.putText(frame, f"WARNING:   TTC < {WARNING_TTC}s", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
#     y += 28

#     cv2.putText(frame, "Active Threats:", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
#     y += 20
#     if not alerts:
#         cv2.putText(frame, "None - All Clear", (px + 8, y),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 0), 1)
#         y += 18
#     else:
#         for i, a in enumerate(alerts[:4]):
#             cv2.putText(frame, f"{i+1}. {a['label']} {a['zone']}", (px + 8, y),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.42, a['color'], 1)
#             y += 16
#             cv2.putText(frame, f"   {a['state']} (TTC:{a['ttc']:.1f}s)", (px + 8, y),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 200), 1)
#             y += 18
#     y += 8

#     cv2.putText(frame, "Visual Elements:", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
#     y += 18
#     for txt in ["-> Arrow: Movement direction",
#                 "o  Dots:  Predicted path",
#                 "[] Thick box: High threat"]:
#         cv2.putText(frame, txt, (px + 8, y),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.35, (180, 180, 180), 1)
#         y += 15
#     y += 10

#     cv2.putText(frame, "Color Legend:", (px + 8, y),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)
#     y += 18
#     legend = [
#         ((0, 255,   0), "Safe / Detected"),
#         ((0, 255, 255), "Warning"),
#         ((0, 165, 255), "Danger"),
#         ((0,   0, 255), "Emergency!"),
#         ((0,  50, 255), "Emergency Brake!"),
#         ((150, 0, 255), "Backward Emergency"),
#     ]
#     for color, lbl in legend:
#         cv2.rectangle(frame, (px + 8, y - 10), (px + 24, y + 4), color, -1)
#         cv2.putText(frame, lbl, (px + 32, y),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 200), 1)
#         y += 17


# def draw_prediction_path(frame, curr_pos, dx, dy, color, fw, fh, steps=5):
#     if abs(dx) < 2 and abs(dy) < 2:
#         return
#     cx, cy = curr_pos
#     for i in range(1, steps + 1):
#         px2 = int(cx + dx * i * 3)
#         py2 = int(cy + dy * i * 3)
#         if 0 <= px2 < fw and 0 <= py2 < fh:
#             ov = frame.copy()
#             cv2.circle(ov, (px2, py2), max(2, 8-i), color, -1)
#             cv2.addWeighted(ov, max(0.1, 1.0-i*0.15), frame, min(0.9, i*0.15), 0, frame)


# def is_vehicle_fallen(trk, dx, dy, area):
#     if trk.prev_area is None:
#         return False
#     x1, y1, x2, y2 = trk.bbox
#     box_w = x2 - x1; box_h = y2 - y1
#     if box_h == 0: return False
#     aspect = box_w / box_h
#     dist   = np.sqrt(dx**2 + dy**2)
#     return (trk.prev_dist > 8 and dist < trk.prev_dist * 0.4
#             and aspect > 1.8 and area > 5000)


# # ─────────────────────────────────────────────
# # TRACKER
# # ─────────────────────────────────────────────
# class Track:
#     def __init__(self, tid, bbox, label, area, center, conf):
#         self.id=tid; self.bbox=bbox; self.label=label
#         self.area=area; self.center=center; self.confidence=conf
#         self.lost=0; self.prev_center=None; self.prev_area=None
#         self.prev_dist=0.0; self.was_threat=False

#     def update(self, bbox, area, center, conf):
#         self.prev_center=self.center; self.prev_area=self.area
#         self.bbox=bbox; self.area=area; self.center=center
#         self.confidence=conf; self.lost=0


# def compute_iou(A, B):
#     xA=max(A[0],B[0]); yA=max(A[1],B[1])
#     xB=min(A[2],B[2]); yB=min(A[3],B[3])
#     inter=max(0,xB-xA)*max(0,yB-yA)
#     if inter==0: return 0.0
#     return inter/((A[2]-A[0])*(A[3]-A[1])+(B[2]-B[0])*(B[3]-B[1])-inter+1e-6)


# class IoUTracker:
#     def __init__(self):
#         self.tracks={}; self._next=0

#     def update(self, dets):
#         for t in self.tracks.values(): t.lost+=1
#         matched=set()
#         for bbox,label,area,center,conf in dets:
#             best_iou,best_tid=0.20,None
#             for tid,trk in self.tracks.items():
#                 if tid in matched or trk.label!=label: continue
#                 s=compute_iou(trk.bbox,bbox)
#                 if s>best_iou: best_iou,best_tid=s,tid
#             if best_tid:
#                 self.tracks[best_tid].update(bbox,area,center,conf)
#                 matched.add(best_tid)
#             else:
#                 self._next+=1
#                 self.tracks[self._next]=Track(self._next,bbox,label,area,center,conf)
#         for tid in [t for t,tr in self.tracks.items() if tr.lost>8]:
#             del self.tracks[tid]
#         return [t for t in self.tracks.values() if t.lost==0]


# def get_zone(cx,cy,fw,fh):
#     cx2=fw//2; cy2=fh//2; zw=fw//4; zh=fh//4
#     h_z="LEFT" if cx<cx2-zw else ("RIGHT" if cx>cx2+zw else "CENTER")
#     v_z="TOP"  if cy<cy2-zh else ("BOTTOM" if cy>cy2+zh else "MIDDLE")
#     if h_z=="CENTER" and v_z=="MIDDLE": return "FRONT"
#     if v_z=="TOP":    return f"{h_z}-FRONT"
#     if v_z=="BOTTOM": return f"{h_z}-BACK"
#     return h_z


# def calculate_threat(pp,cp,pa,ca,fps):
#     dx=cp[0]-pp[0]; dy=cp[1]-pp[1]
#     dist=np.sqrt(dx**2+dy**2)
#     ac=ca-pa
#     ttc_a=(ca/(ac+1e-5))/max(fps,1) if ac>0 else 9999.0
#     ttc_v=(np.sqrt(ca)*0.5/dist)/max(fps,1) if dist>0 else 9999.0
#     return max(0.1,min(ttc_a,ttc_v)),dist,abs(dx),dx,dy


# # ─────────────────────────────────────────────
# # DETECTION LOOP
# # ─────────────────────────────────────────────
# if run_clicked and uploaded_file:

#     try:
#         from ultralytics import YOLO
#     except ImportError:
#         st.error("❌ `ultralytics` not installed. Run: `pip install ultralytics`")
#         st.stop()

#     prog_bar = st.progress(0)
#     status   = st.empty()

#     status.info("🔄 Loading YOLO model...")
#     model = YOLO("yolov8n.pt")

#     cap    = cv2.VideoCapture(input_path)
#     fps    = cap.get(cv2.CAP_PROP_FPS) or 30.0
#     width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#     total  = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

#     out_path   = tempfile.mktemp(suffix="_collision.avi")
#     output_fps = fps * SPEED_FACTOR
#     out_wr     = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*'MJPG'),
#                                  output_fps, (width, height))
#     if not out_wr.isOpened():
#         out_wr = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*'XVID'),
#                                  output_fps, (width, height))

#     tracker  = IoUTracker()
#     ttc_hist = {}
#     frame_id = 0
#     e_cnt=eb_cnt=d_cnt=w_cnt=b_cnt=0
#     start_t  = time.time()

#     status.info("🚀 Processing video... please wait.")

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret: break
#         if frame is None or frame.size == 0:
#             frame_id += 1; continue

#         results = model(frame, conf=0.40, verbose=False)
#         dets = []
#         for box in results[0].boxes:
#             cls_id=int(box.cls[0]); lbl=model.names[cls_id]; conf=float(box.conf[0])
#             if lbl not in ["car","truck","bus","motorcycle","person"]: continue
#             x1,y1,x2,y2=map(int,box.xyxy[0])
#             area=(x2-x1)*(y2-y1)
#             if area < MIN_OBJECT_AREA: continue
#             cx=(x1+x2)//2; cy=(y1+y2)//2
#             dets.append(((x1,y1,x2,y2),lbl,area,(cx,cy),conf))

#         active  = tracker.update(dets)
#         alerts  = []; highest=None; highest_score=0; has_ebrk=False

#         # Zone grid
#         gc = (80,80,80)
#         cv2.line(frame,(width//4,0),(width//4,height),gc,1)
#         cv2.line(frame,(3*width//4,0),(3*width//4,height),gc,1)
#         cv2.line(frame,(0,height//4),(width,height//4),gc,1)
#         cv2.line(frame,(0,3*height//4),(width,3*height//4),gc,1)
#         cv2.putText(frame,"LEFT",  (width//8,height//2),      cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)
#         cv2.putText(frame,"FRONT", (width//2-40,height//2),   cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)
#         cv2.putText(frame,"RIGHT", (7*width//8-40,height//2), cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)

#         for trk in active:
#             x1,y1,x2,y2=trk.bbox; cx,cy=trk.center
#             area=trk.area; lbl=trk.label
#             zone=get_zone(cx,cy,width,height)

#             cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)
#             cv2.putText(frame,f"{lbl} #{trk.id}",(x1,y1-20),
#                         cv2.FONT_HERSHEY_SIMPLEX,0.47,(0,255,0),2)
#             cv2.putText(frame,f"[{zone}]",(x1,y1-5),
#                         cv2.FONT_HERSHEY_SIMPLEX,0.38,(0,255,0),1)
#             cv2.putText(frame,f"{trk.confidence:.2f}",(x1,y2+15),
#                         cv2.FONT_HERSHEY_SIMPLEX,0.38,(255,255,255),1)

#             if frame_id < 2 or trk.prev_center is None:
#                 continue

#             ttc,dist,lat,dx,dy=calculate_threat(
#                 trk.prev_center,(cx,cy),trk.prev_area,area,fps)

#             if dist < MIN_MOVEMENT:
#                 trk.prev_dist=dist; continue

#             if trk.id not in ttc_hist: ttc_hist[trk.id]=[]
#             ttc_hist[trk.id].append(ttc)
#             if len(ttc_hist[trk.id])>3: ttc_hist[trk.id].pop(0)
#             s_ttc=float(np.mean(ttc_hist[trk.id]))

#             state="SAFE"; color=(0,255,0); score=0
#             ac=area-trk.prev_area; ar=area/(trk.prev_area+1e-5)

#             # Vehicle fallen → DANGER
#             if is_vehicle_fallen(trk,dx,dy,area):
#                 state="DANGER"; color=STATE_COLORS["DANGER"]
#                 score=70; d_cnt+=1
#                 cv2.putText(frame,"VEHICLE FALLEN!",(x1,y1-55),
#                             cv2.FONT_HERSHEY_SIMPLEX,0.55,color,2)

#             # Emergency brake
#             elif (trk.prev_dist>=10 and dist<trk.prev_dist*0.3 or ar<0.82) and trk.was_threat:
#                 state="EMERGENCY BRAKE"; color=STATE_COLORS["EMERGENCY BRAKE"]
#                 score=105; has_ebrk=True; eb_cnt+=1

#             # Backward movement
#             elif dy>8 and ac>500:
#                 b_cnt+=1
#                 if s_ttc<DANGER_TTC:
#                     state="BACKWARD EMERGENCY"; color=STATE_COLORS["BACKWARD EMERGENCY"]; score=95
#                 elif s_ttc<WARNING_TTC:
#                     state="BACKWARD DANGER";    color=STATE_COLORS["BACKWARD DANGER"];    score=75
#                 else:
#                     state="BACKWARD RISK";      color=STATE_COLORS["BACKWARD RISK"];      score=55

#             # TTC-based alerts
#             elif state=="SAFE":
#                 if s_ttc<EMERGENCY_TTC:
#                     state="EMERGENCY"; color=STATE_COLORS["EMERGENCY"]; score=100; e_cnt+=1
#                 elif s_ttc<DANGER_TTC:
#                     state="DANGER";    color=STATE_COLORS["DANGER"];    score=70;  d_cnt+=1
#                 elif s_ttc<WARNING_TTC:
#                     state="WARNING";   color=STATE_COLORS["WARNING"];   score=40;  w_cnt+=1

#             # Side warning
#             if lat>20 and zone in ["LEFT","RIGHT"] and score<40:
#                 state="SIDE WARNING"; color=STATE_COLORS["SIDE WARNING"]; score=max(score,35)

#             # Edge penalty
#             if (x1<60 or x2>width-60 or y1<60 or y2>height-60) and area<15000:
#                 score*=0.5

#             trk.was_threat=state!="SAFE"; trk.prev_dist=dist

#             if state!="SAFE":
#                 a=dict(bbox=(x1,y1,x2,y2),state=state,color=color,ttc=s_ttc,
#                        label=lbl,zone=zone,score=score,dist=dist,
#                        curr=(cx,cy),dx=dx,dy=dy)
#                 alerts.append(a)
#                 if score>highest_score: highest_score=score; highest=a

#             # Movement arrows
#             if trk.prev_center and dist>5:
#                 cv2.arrowedLine(frame,trk.prev_center,(cx,cy),
#                                 color if state!="SAFE" else (100,100,255),2,tipLength=0.4)

#         # Alert boxes
#         for a in alerts:
#             x1,y1,x2,y2=a['bbox']
#             cv2.rectangle(frame,(x1,y1),(x2,y2),a['color'],6 if a['score']>50 else 4)
#             cv2.putText(frame,f"{a['label']} — {a['state']}",(x1,y1-40),
#                         cv2.FONT_HERSHEY_SIMPLEX,0.6,a['color'],2)
#             cv2.putText(frame,f"TTC: {a['ttc']:.1f}s | Move: {a['dist']:.0f}px",
#                         (x1,y1-20),cv2.FONT_HERSHEY_SIMPLEX,0.42,a['color'],1)
#             draw_prediction_path(frame,a['curr'],a['dx'],a['dy'],a['color'],width,height)

#         # Emergency brake flash
#         if has_ebrk and frame_id%6<3:
#             cv2.rectangle(frame,(0,0),(width-1,height-1),(0,0,255),20)
#             txt="!! EMERGENCY BRAKE !!"
#             ts=cv2.getTextSize(txt,cv2.FONT_HERSHEY_DUPLEX,1.6,4)[0]
#             cv2.putText(frame,txt,((width-ts[0])//2,height//2),
#                         cv2.FONT_HERSHEY_DUPLEX,1.6,(0,50,255),4)

#         # Main banner
#         if highest:
#             main_txt  =f"ALERT: {highest['zone']} {highest['state']}"
#             main_color=STATE_COLORS.get(highest['state'],(0,0,255))
#         else:
#             main_txt  ="STATUS: ALL CLEAR"
#             main_color=(0,255,0)

#         elapsed=time.time()-start_t
#         pfps=(frame_id+1)/elapsed if elapsed>0 else 0

#         ov=frame.copy()
#         cv2.rectangle(ov,(0,0),(860,100),(0,0,0),-1)
#         cv2.addWeighted(ov,0.55,frame,0.45,0,frame)
#         cv2.putText(frame,main_txt,(20,60),cv2.FONT_HERSHEY_SIMPLEX,1.2,main_color,3)
#         cv2.putText(frame,f"Tracking: {len(active)}",(20,95),
#                     cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),2)
#         cv2.putText(frame,f"FPS: {pfps:.1f}",(width-160,35),
#                     cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,255),2)

#         # Right-side info panel inside video
#         draw_info_panel(frame, alerts, len(active), pfps)

#         out_wr.write(frame)
#         frame_id += 1

#         # Only update progress bar — no frame preview
#         if frame_id % 10 == 0 or frame_id == total:
#             prog_bar.progress(min(frame_id / max(total, 1), 1.0))
#             status.info(f"⚙️ Processing frame {frame_id}/{total}  ({100*frame_id/max(total,1):.1f}%)")

#     cap.release()
#     out_wr.release()
#     prog_bar.progress(1.0)
#     status.success("✅ Detection complete!")

#     # Convert to MP4
#     mp4_path = out_path.replace(".avi", ".mp4")
#     os.system(f'ffmpeg -y -i "{out_path}" -vcodec libx264 "{mp4_path}" 2>/dev/null')
#     final_path = mp4_path if os.path.exists(mp4_path) and os.path.getsize(mp4_path) > 1000 else out_path

#     # ── Final output video + download ──
#     st.divider()
#     st.subheader("📥 Output Video")
#     st.video(final_path)

#     with open(final_path, "rb") as f:
#         ext = "mp4" if final_path.endswith(".mp4") else "avi"
#         st.download_button(
#             label=f"⬇️ Download Processed Video ({ext.upper()})",
#             data=f,
#             file_name=f"{Path(uploaded_file.name).stem}_collision.{ext}",
#             mime=f"video/{ext}",
#             use_container_width=True
#         )


#version 5 
# import streamlit as st
# import cv2
# import numpy as np
# import time
# import os
# import tempfile
# from pathlib import Path

# st.set_page_config(
#     page_title="AI Collision Detection",
#     page_icon="🚗",
#     layout="wide"
# )

# st.markdown("""
# <style>
#     .main-title { font-size: 2.2rem; font-weight: 700; color: #FF4444; text-align: center; margin-bottom: 0.2rem; }
#     .sub-title  { font-size: 1rem; color: #888; text-align: center; margin-bottom: 2rem; }
#     .metric-card {
#         background: #1a1a1a; border-radius: 12px; padding: 1.1rem 0.5rem;
#         text-align: center; border: 1px solid #333;
#     }
#     .metric-val   { font-size: 2.6rem; font-weight: 800; line-height: 1; }
#     .metric-label { font-size: 0.82rem; color: #aaa; margin-top: 6px; }
#     div[data-testid="stButton"] > button {
#         width: 100%; height: 3.2rem; font-size: 1.2rem; font-weight: 700;
#         background: linear-gradient(135deg, #FF4444, #CC0000);
#         color: white; border: none; border-radius: 8px;
#     }
# </style>
# """, unsafe_allow_html=True)

# st.markdown('<div class="main-title">🚗 AI-Based Collision Detection System</div>', unsafe_allow_html=True)
# st.markdown('<div class="sub-title">Upload a dashcam video and detect potential collision threats</div>', unsafe_allow_html=True)

# # ─────────────────────────────────────────────
# # CONSTANTS
# # ─────────────────────────────────────────────
# EMERGENCY_TTC   = 2.5
# DANGER_TTC      = 5.0
# WARNING_TTC     = 10.0
# MIN_OBJECT_AREA = 3000
# MIN_MOVEMENT    = 3
# SPEED_FACTOR    = 0.5

# STATE_COLORS = {
#     "EMERGENCY BRAKE":    (0,  50, 255),
#     "EMERGENCY":          (0,   0, 255),
#     "BACKWARD EMERGENCY": (150, 0, 255),
#     "DANGER":             (0, 165, 255),
#     "BACKWARD DANGER":    (180, 80, 255),
#     "BACKWARD RISK":      (0, 255, 200),
#     "WARNING":            (0, 255, 255),
#     "SIDE WARNING":       (0, 255, 255),
#     "SAFE":               (0, 255,   0),
# }

# # ─────────────────────────────────────────────
# # STEP 1 — UPLOAD VIDEO
# # ─────────────────────────────────────────────
# st.subheader("📂 Step 1: Upload Video")
# uploaded_file = st.file_uploader(
#     "Choose a dashcam video file",
#     type=["mp4", "avi", "mov", "mkv"],
# )

# input_path = None
# if uploaded_file:
#     file_size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
#     st.success(f"✅ **{uploaded_file.name}** ({file_size_mb:.1f} MB) uploaded successfully")
#     tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
#     tfile.write(uploaded_file.read())
#     tfile.flush()
#     input_path = tfile.name
#     # Play input video using bytes
#     st.video(uploaded_file.getvalue())

# # ─────────────────────────────────────────────
# # STEP 2 — RUN BUTTON
# # ─────────────────────────────────────────────
# st.divider()
# st.subheader("🚀 Step 2: Run Collision Detection")

# if not uploaded_file:
#     st.warning("⚠️ Please upload a video file first.")
#     run_clicked = False
# else:
#     run_clicked = st.button("🚀 Run Collision Detection", type="primary")

# # ─────────────────────────────────────────────
# # HELPER: Info panel inside video frame
# # ─────────────────────────────────────────────
# def draw_info_panel(frame, alerts, detected_count, proc_fps):
#     h, w = frame.shape[:2]
#     px = w - 318
#     py = 10
#     overlay = frame.copy()
#     cv2.rectangle(overlay, (px, py), (w - 8, py + 530), (0, 0, 0), -1)
#     cv2.addWeighted(overlay, 0.65, frame, 0.35, 0, frame)

#     y = py + 28
#     cv2.putText(frame, "COLLISION DETECTION", (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)
#     y += 22
#     cv2.putText(frame, f"SLOW-MO: {1/SPEED_FACTOR:.1f}x", (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,200,255), 2)
#     y += 28
#     cv2.putText(frame, f"Objects Tracked: {detected_count}", (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200,200,200), 1)
#     y += 20
#     cv2.putText(frame, f"Processing: {proc_fps:.1f} FPS", (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200,200,200), 1)
#     y += 28

#     cv2.putText(frame, "Alert Thresholds:", (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,200,255), 1); y += 20
#     cv2.putText(frame, f"EMERGENCY: TTC < {EMERGENCY_TTC}s", (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0,0,255), 1); y += 17
#     cv2.putText(frame, f"DANGER:    TTC < {DANGER_TTC}s",    (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0,165,255), 1); y += 17
#     cv2.putText(frame, f"WARNING:   TTC < {WARNING_TTC}s",   (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0,255,255), 1); y += 28

#     cv2.putText(frame, "Active Threats:", (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,200,255), 1); y += 20
#     if not alerts:
#         cv2.putText(frame, "None - All Clear", (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0,255,0), 1); y += 18
#     else:
#         for i, a in enumerate(alerts[:4]):
#             cv2.putText(frame, f"{i+1}. {a['label']} {a['zone']}", (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.42, a['color'], 1); y += 16
#             cv2.putText(frame, f"   {a['state']} (TTC:{a['ttc']:.1f}s)", (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200,200,200), 1); y += 18
#     y += 8

#     cv2.putText(frame, "Visual Elements:", (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,200,255), 1); y += 18
#     for txt in ["-> Arrow: Movement direction", "o  Dots:  Predicted path", "[] Thick box: High threat"]:
#         cv2.putText(frame, txt, (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (180,180,180), 1); y += 15
#     y += 10

#     cv2.putText(frame, "Color Legend:", (px+8, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,200,255), 1); y += 18
#     for color, lbl in [((0,255,0),"Safe / Detected"),((0,255,255),"Warning"),
#                         ((0,165,255),"Danger"),((0,0,255),"Emergency!"),
#                         ((0,50,255),"Emergency Brake!"),((150,0,255),"Backward Emergency")]:
#         cv2.rectangle(frame, (px+8, y-10), (px+24, y+4), color, -1)
#         cv2.putText(frame, lbl, (px+32, y), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200,200,200), 1)
#         y += 17


# def draw_prediction_path(frame, curr_pos, dx, dy, color, fw, fh, steps=5):
#     if abs(dx) < 2 and abs(dy) < 2:
#         return
#     cx, cy = curr_pos
#     for i in range(1, steps+1):
#         px2 = int(cx + dx*i*3); py2 = int(cy + dy*i*3)
#         if 0 <= px2 < fw and 0 <= py2 < fh:
#             ov = frame.copy()
#             cv2.circle(ov, (px2, py2), max(2, 8-i), color, -1)
#             cv2.addWeighted(ov, max(0.1, 1.0-i*0.15), frame, min(0.9, i*0.15), 0, frame)


# def is_vehicle_fallen(trk, dx, dy, area):
#     if trk.prev_area is None: return False
#     x1,y1,x2,y2 = trk.bbox
#     bw = x2-x1; bh = y2-y1
#     if bh == 0: return False
#     dist = np.sqrt(dx**2+dy**2)
#     return (trk.prev_dist > 8 and dist < trk.prev_dist*0.4
#             and (bw/bh) > 1.8 and area > 5000)


# # ─────────────────────────────────────────────
# # TRACKER
# # ─────────────────────────────────────────────
# class Track:
#     def __init__(self, tid, bbox, label, area, center, conf):
#         self.id=tid; self.bbox=bbox; self.label=label; self.area=area
#         self.center=center; self.confidence=conf; self.lost=0
#         self.prev_center=None; self.prev_area=None
#         self.prev_dist=0.0; self.was_threat=False

#     def update(self, bbox, area, center, conf):
#         self.prev_center=self.center; self.prev_area=self.area
#         self.bbox=bbox; self.area=area; self.center=center
#         self.confidence=conf; self.lost=0

# def compute_iou(A, B):
#     xA=max(A[0],B[0]); yA=max(A[1],B[1]); xB=min(A[2],B[2]); yB=min(A[3],B[3])
#     inter=max(0,xB-xA)*max(0,yB-yA)
#     if inter==0: return 0.0
#     return inter/((A[2]-A[0])*(A[3]-A[1])+(B[2]-B[0])*(B[3]-B[1])-inter+1e-6)

# class IoUTracker:
#     def __init__(self): self.tracks={}; self._next=0
#     def update(self, dets):
#         for t in self.tracks.values(): t.lost+=1
#         matched=set()
#         for bbox,label,area,center,conf in dets:
#             best_iou,best_tid=0.20,None
#             for tid,trk in self.tracks.items():
#                 if tid in matched or trk.label!=label: continue
#                 s=compute_iou(trk.bbox,bbox)
#                 if s>best_iou: best_iou,best_tid=s,tid
#             if best_tid:
#                 self.tracks[best_tid].update(bbox,area,center,conf); matched.add(best_tid)
#             else:
#                 self._next+=1; self.tracks[self._next]=Track(self._next,bbox,label,area,center,conf)
#         for tid in [t for t,tr in self.tracks.items() if tr.lost>8]: del self.tracks[tid]
#         return [t for t in self.tracks.values() if t.lost==0]

# def get_zone(cx,cy,fw,fh):
#     cx2=fw//2; cy2=fh//2; zw=fw//4; zh=fh//4
#     h_z="LEFT" if cx<cx2-zw else ("RIGHT" if cx>cx2+zw else "CENTER")
#     v_z="TOP"  if cy<cy2-zh else ("BOTTOM" if cy>cy2+zh else "MIDDLE")
#     if h_z=="CENTER" and v_z=="MIDDLE": return "FRONT"
#     if v_z=="TOP":    return f"{h_z}-FRONT"
#     if v_z=="BOTTOM": return f"{h_z}-BACK"
#     return h_z

# def calculate_threat(pp,cp,pa,ca,fps):
#     dx=cp[0]-pp[0]; dy=cp[1]-pp[1]; dist=np.sqrt(dx**2+dy**2); ac=ca-pa
#     ttc_a=(ca/(ac+1e-5))/max(fps,1) if ac>0 else 9999.0
#     ttc_v=(np.sqrt(ca)*0.5/dist)/max(fps,1) if dist>0 else 9999.0
#     return max(0.1,min(ttc_a,ttc_v)),dist,abs(dx),dx,dy


# # ─────────────────────────────────────────────
# # DETECTION LOOP
# # ─────────────────────────────────────────────
# if run_clicked and uploaded_file:

#     try:
#         from ultralytics import YOLO
#     except ImportError:
#         st.error("❌ `ultralytics` not installed. Run: `pip install ultralytics`")
#         st.stop()

#     prog_bar = st.progress(0)
#     status   = st.empty()

#     status.info("🔄 Loading YOLO model...")
#     model = YOLO("yolov8n.pt")

#     cap    = cv2.VideoCapture(input_path)
#     fps    = cap.get(cv2.CAP_PROP_FPS) or 30.0
#     width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#     height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#     total  = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

#     # Write to mp4 directly using mp4v codec
#     out_path = tempfile.mktemp(suffix="_output.mp4")
#     out_wr   = cv2.VideoWriter(out_path,
#                                cv2.VideoWriter_fourcc(*'mp4v'),
#                                fps * SPEED_FACTOR,
#                                (width, height))

#     tracker  = IoUTracker()
#     ttc_hist = {}
#     frame_id = 0
#     e_cnt=eb_cnt=d_cnt=w_cnt=b_cnt=0
#     start_t  = time.time()

#     status.info("🚀 Processing video... please wait.")

#     while cap.isOpened():
#         ret, frame = cap.read()
#         if not ret: break
#         if frame is None or frame.size == 0:
#             frame_id += 1; continue

#         results = model(frame, conf=0.40, verbose=False)
#         dets = []
#         for box in results[0].boxes:
#             cls_id=int(box.cls[0]); lbl=model.names[cls_id]; conf=float(box.conf[0])
#             if lbl not in ["car","truck","bus","motorcycle","person"]: continue
#             x1,y1,x2,y2=map(int,box.xyxy[0]); area=(x2-x1)*(y2-y1)
#             if area<MIN_OBJECT_AREA: continue
#             dets.append(((x1,y1,x2,y2),lbl,area,((x1+x2)//2,(y1+y2)//2),conf))

#         active=tracker.update(dets)
#         alerts=[]; highest=None; highest_score=0; has_ebrk=False

#         gc=(80,80,80)
#         cv2.line(frame,(width//4,0),(width//4,height),gc,1)
#         cv2.line(frame,(3*width//4,0),(3*width//4,height),gc,1)
#         cv2.line(frame,(0,height//4),(width,height//4),gc,1)
#         cv2.line(frame,(0,3*height//4),(width,3*height//4),gc,1)
#         cv2.putText(frame,"LEFT",(width//8,height//2),cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)
#         cv2.putText(frame,"FRONT",(width//2-40,height//2),cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)
#         cv2.putText(frame,"RIGHT",(7*width//8-40,height//2),cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)

#         for trk in active:
#             x1,y1,x2,y2=trk.bbox; cx,cy=trk.center
#             area=trk.area; lbl=trk.label; zone=get_zone(cx,cy,width,height)
#             cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)
#             cv2.putText(frame,f"{lbl} #{trk.id}",(x1,y1-20),cv2.FONT_HERSHEY_SIMPLEX,0.47,(0,255,0),2)
#             cv2.putText(frame,f"[{zone}]",(x1,y1-5),cv2.FONT_HERSHEY_SIMPLEX,0.38,(0,255,0),1)
#             cv2.putText(frame,f"{trk.confidence:.2f}",(x1,y2+15),cv2.FONT_HERSHEY_SIMPLEX,0.38,(255,255,255),1)

#             if frame_id<2 or trk.prev_center is None: continue

#             ttc,dist,lat,dx,dy=calculate_threat(trk.prev_center,(cx,cy),trk.prev_area,area,fps)
#             if dist<MIN_MOVEMENT: trk.prev_dist=dist; continue

#             if trk.id not in ttc_hist: ttc_hist[trk.id]=[]
#             ttc_hist[trk.id].append(ttc)
#             if len(ttc_hist[trk.id])>3: ttc_hist[trk.id].pop(0)
#             s_ttc=float(np.mean(ttc_hist[trk.id]))

#             state="SAFE"; color=(0,255,0); score=0
#             ac=area-trk.prev_area; ar=area/(trk.prev_area+1e-5)

#             if is_vehicle_fallen(trk,dx,dy,area):
#                 state="DANGER"; color=STATE_COLORS["DANGER"]; score=70; d_cnt+=1
#                 cv2.putText(frame,"VEHICLE FALLEN!",(x1,y1-55),cv2.FONT_HERSHEY_SIMPLEX,0.55,color,2)
#             elif (trk.prev_dist>=10 and dist<trk.prev_dist*0.3 or ar<0.82) and trk.was_threat:
#                 state="EMERGENCY BRAKE"; color=STATE_COLORS["EMERGENCY BRAKE"]; score=105; has_ebrk=True; eb_cnt+=1
#             elif dy>8 and ac>500:
#                 b_cnt+=1
#                 if s_ttc<DANGER_TTC:   state="BACKWARD EMERGENCY"; color=STATE_COLORS["BACKWARD EMERGENCY"]; score=95
#                 elif s_ttc<WARNING_TTC: state="BACKWARD DANGER";    color=STATE_COLORS["BACKWARD DANGER"];    score=75
#                 else:                   state="BACKWARD RISK";      color=STATE_COLORS["BACKWARD RISK"];      score=55
#             elif state=="SAFE":
#                 if s_ttc<EMERGENCY_TTC:   state="EMERGENCY"; color=STATE_COLORS["EMERGENCY"]; score=100; e_cnt+=1
#                 elif s_ttc<DANGER_TTC:    state="DANGER";    color=STATE_COLORS["DANGER"];    score=70;  d_cnt+=1
#                 elif s_ttc<WARNING_TTC:   state="WARNING";   color=STATE_COLORS["WARNING"];   score=40;  w_cnt+=1

#             if lat>20 and zone in ["LEFT","RIGHT"] and score<40:
#                 state="SIDE WARNING"; color=STATE_COLORS["SIDE WARNING"]; score=max(score,35)
#             if (x1<60 or x2>width-60 or y1<60 or y2>height-60) and area<15000: score*=0.5

#             trk.was_threat=state!="SAFE"; trk.prev_dist=dist

#             if state!="SAFE":
#                 a=dict(bbox=(x1,y1,x2,y2),state=state,color=color,ttc=s_ttc,
#                        label=lbl,zone=zone,score=score,dist=dist,curr=(cx,cy),dx=dx,dy=dy)
#                 alerts.append(a)
#                 if score>highest_score: highest_score=score; highest=a

#             if trk.prev_center and dist>5:
#                 cv2.arrowedLine(frame,trk.prev_center,(cx,cy),
#                                 color if state!="SAFE" else (100,100,255),2,tipLength=0.4)

#         for a in alerts:
#             x1,y1,x2,y2=a['bbox']
#             cv2.rectangle(frame,(x1,y1),(x2,y2),a['color'],6 if a['score']>50 else 4)
#             cv2.putText(frame,f"{a['label']} — {a['state']}",(x1,y1-40),cv2.FONT_HERSHEY_SIMPLEX,0.6,a['color'],2)
#             cv2.putText(frame,f"TTC: {a['ttc']:.1f}s | Move: {a['dist']:.0f}px",(x1,y1-20),cv2.FONT_HERSHEY_SIMPLEX,0.42,a['color'],1)
#             draw_prediction_path(frame,a['curr'],a['dx'],a['dy'],a['color'],width,height)

#         if has_ebrk and frame_id%6<3:
#             cv2.rectangle(frame,(0,0),(width-1,height-1),(0,0,255),20)
#             txt="!! EMERGENCY BRAKE !!"
#             ts=cv2.getTextSize(txt,cv2.FONT_HERSHEY_DUPLEX,1.6,4)[0]
#             cv2.putText(frame,txt,((width-ts[0])//2,height//2),cv2.FONT_HERSHEY_DUPLEX,1.6,(0,50,255),4)

#         if highest:
#             main_txt=f"ALERT: {highest['zone']} {highest['state']}"
#             main_color=STATE_COLORS.get(highest['state'],(0,0,255))
#         else:
#             main_txt="STATUS: ALL CLEAR"; main_color=(0,255,0)

#         elapsed=time.time()-start_t
#         pfps=(frame_id+1)/elapsed if elapsed>0 else 0
#         ov=frame.copy()
#         cv2.rectangle(ov,(0,0),(860,100),(0,0,0),-1)
#         cv2.addWeighted(ov,0.55,frame,0.45,0,frame)
#         cv2.putText(frame,main_txt,(20,60),cv2.FONT_HERSHEY_SIMPLEX,1.2,main_color,3)
#         cv2.putText(frame,f"Tracking: {len(active)}",(20,95),cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),2)
#         cv2.putText(frame,f"FPS: {pfps:.1f}",(width-160,35),cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,255),2)
#         draw_info_panel(frame,alerts,len(active),pfps)

#         out_wr.write(frame)
#         frame_id+=1

#         if frame_id%10==0 or frame_id==total:
#             prog_bar.progress(min(frame_id/max(total,1),1.0))
#             status.info(f"⚙️ Processing {frame_id}/{total} frames ({100*frame_id/max(total,1):.1f}%)")

#     cap.release()
#     out_wr.release()
#     prog_bar.progress(1.0)
#     status.success("✅ Detection complete!")

#     # ── Re-encode with ffmpeg for browser compatibility ──
#     final_path = out_path.replace("_output.mp4", "_final.mp4")
#     os.system(f'ffmpeg -y -i "{out_path}" -vcodec libx264 -pix_fmt yuv420p -movflags +faststart "{final_path}" 2>/dev/null')
#     if not os.path.exists(final_path) or os.path.getsize(final_path) < 1000:
#         final_path = out_path

#     # ── Alert status metrics ──
#     st.divider()
#     st.markdown("### 🚨 Alert Summary")
#     st.markdown(f"""
#     <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-bottom:20px;">
#         <div class="metric-card"><div class="metric-val" style="color:#FF2222">{e_cnt}</div><div class="metric-label">🔴 Emergency</div></div>
#         <div class="metric-card"><div class="metric-val" style="color:#FF8800">{d_cnt}</div><div class="metric-label">🟠 Danger</div></div>
#         <div class="metric-card"><div class="metric-val" style="color:#FFFF00">{w_cnt}</div><div class="metric-label">🟡 Warning</div></div>
#         <div class="metric-card"><div class="metric-val" style="color:#FF4400">{eb_cnt}</div><div class="metric-label">🛑 Emerg. Brake</div></div>
#         <div class="metric-card"><div class="metric-val" style="color:#00AAFF">{b_cnt}</div><div class="metric-label">🔵 Backward</div></div>
#     </div>
#     """, unsafe_allow_html=True)

#     # ── Output video (bytes for reliable playback) ──
#     st.subheader("📥 Output Video")
#     with open(final_path, "rb") as f:
#         video_bytes = f.read()

#     st.video(video_bytes)

#     st.download_button(
#         label="⬇️ Download Processed Video (MP4)",
#         data=video_bytes,
#         file_name=f"{Path(uploaded_file.name).stem}_collision.mp4",
#         mime="video/mp4",
#         use_container_width=True
#     )



import streamlit as st
import cv2
import numpy as np
import time
import os
import tempfile
from pathlib import Path

st.set_page_config(
    page_title="AI Collision Detection",
    page_icon="🚗",
    layout="wide"
)

st.markdown("""
<style>
    .main-title { font-size: 2.2rem; font-weight: 700; color: #FF4444; text-align: center; margin-bottom: 0.2rem; }
    .sub-title  { font-size: 1rem; color: #888; text-align: center; margin-bottom: 2rem; }
    .metric-card {
        background: #1a1a1a; border-radius: 12px; padding: 1.1rem 0.5rem;
        text-align: center; border: 1px solid #333;
    }
    .metric-val   { font-size: 2.6rem; font-weight: 800; line-height: 1; }
    .metric-label { font-size: 0.82rem; color: #aaa; margin-top: 6px; }
    div[data-testid="stButton"] > button {
        width: 100%; height: 3.2rem; font-size: 1.2rem; font-weight: 700;
        background: linear-gradient(135deg, #FF4444, #CC0000);
        color: white; border: none; border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">🚗 AI-Based Collision Detection System</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Upload a dashcam video and detect potential collision threats</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────
EMERGENCY_TTC   = 2.5
DANGER_TTC      = 5.0
WARNING_TTC     = 10.0
MIN_OBJECT_AREA = 3000
MIN_MOVEMENT    = 3
SPEED_FACTOR    = 0.5

STATE_COLORS = {
    "EMERGENCY BRAKE":    (0,  50, 255),
    "EMERGENCY":          (0,   0, 255),
    "BACKWARD EMERGENCY": (150, 0, 255),
    "DANGER":             (0, 165, 255),
    "BACKWARD DANGER":    (180, 80, 255),
    "BACKWARD RISK":      (0, 255, 200),
    "WARNING":            (0, 255, 255),
    "SIDE WARNING":       (0, 255, 255),
    "SAFE":               (0, 255,   0),
}

# ─────────────────────────────────────────────
# STEP 1 — UPLOAD VIDEO
# ─────────────────────────────────────────────
st.subheader("📂 Step 1: Upload Video")
uploaded_file = st.file_uploader(
    "Choose a dashcam video file",
    type=["mp4", "avi", "mov", "mkv"],
)

input_path = None
if uploaded_file:
    file_size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
    st.success(f"✅ **{uploaded_file.name}** ({file_size_mb:.1f} MB) uploaded successfully")
    tfile = tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix)
    tfile.write(uploaded_file.getvalue())
    tfile.flush()
    tfile.close()
    input_path = tfile.name
    st.video(uploaded_file.getvalue())

# ─────────────────────────────────────────────
# STEP 2 — RUN BUTTON
# ─────────────────────────────────────────────
st.divider()
st.subheader("🚀 Step 2: Run Collision Detection")

if not uploaded_file:
    st.warning("⚠️ Please upload a video file first.")
    run_clicked = False
else:
    run_clicked = st.button("🚀 Run Collision Detection", type="primary")

# ─────────────────────────────────────────────
# HELPER: Info panel inside video frame
# ─────────────────────────────────────────────
def draw_info_panel(frame, alerts, detected_count, proc_fps):
    h, w = frame.shape[:2]
    px = w - 318; py = 10
    overlay = frame.copy()
    cv2.rectangle(overlay, (px, py), (w-8, py+530), (0,0,0), -1)
    cv2.addWeighted(overlay, 0.65, frame, 0.35, 0, frame)

    y = py + 28
    cv2.putText(frame,"COLLISION DETECTION",(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),2); y+=22
    cv2.putText(frame,f"SLOW-MO: {1/SPEED_FACTOR:.1f}x",(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,200,255),2); y+=28
    cv2.putText(frame,f"Objects Tracked: {detected_count}",(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.45,(200,200,200),1); y+=20
    cv2.putText(frame,f"Processing: {proc_fps:.1f} FPS",(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.45,(200,200,200),1); y+=28

    cv2.putText(frame,"Alert Thresholds:",(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,200,255),1); y+=20
    cv2.putText(frame,f"EMERGENCY: TTC < {EMERGENCY_TTC}s",(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,0,255),1); y+=17
    cv2.putText(frame,f"DANGER:    TTC < {DANGER_TTC}s",(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,165,255),1); y+=17
    cv2.putText(frame,f"WARNING:   TTC < {WARNING_TTC}s",(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,255,255),1); y+=28

    cv2.putText(frame,"Active Threats:",(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,200,255),1); y+=20
    if not alerts:
        cv2.putText(frame,"None - All Clear",(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.42,(0,255,0),1); y+=18
    else:
        for i,a in enumerate(alerts[:4]):
            cv2.putText(frame,f"{i+1}. {a['label']} {a['zone']}",(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.42,a['color'],1); y+=16
            cv2.putText(frame,f"   {a['state']} (TTC:{a['ttc']:.1f}s)",(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.35,(200,200,200),1); y+=18
    y+=8

    cv2.putText(frame,"Visual Elements:",(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,200,255),1); y+=18
    for txt in ["-> Arrow: Movement direction","o  Dots:  Predicted path","[] Thick box: High threat"]:
        cv2.putText(frame,txt,(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.35,(180,180,180),1); y+=15
    y+=10

    cv2.putText(frame,"Color Legend:",(px+8,y),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,200,255),1); y+=18
    for color,lbl in [((0,255,0),"Safe / Detected"),((0,255,255),"Warning"),
                      ((0,165,255),"Danger"),((0,0,255),"Emergency!"),
                      ((0,50,255),"Emergency Brake!"),((150,0,255),"Backward Emergency")]:
        cv2.rectangle(frame,(px+8,y-10),(px+24,y+4),color,-1)
        cv2.putText(frame,lbl,(px+32,y),cv2.FONT_HERSHEY_SIMPLEX,0.35,(200,200,200),1); y+=17


def draw_prediction_path(frame, curr_pos, dx, dy, color, fw, fh, steps=5):
    if abs(dx)<2 and abs(dy)<2: return
    cx,cy=curr_pos
    for i in range(1,steps+1):
        px2=int(cx+dx*i*3); py2=int(cy+dy*i*3)
        if 0<=px2<fw and 0<=py2<fh:
            ov=frame.copy()
            cv2.circle(ov,(px2,py2),max(2,8-i),color,-1)
            cv2.addWeighted(ov,max(0.1,1.0-i*0.15),frame,min(0.9,i*0.15),0,frame)


def is_vehicle_fallen(trk, dx, dy, area):
    if trk.prev_area is None: return False
    x1,y1,x2,y2=trk.bbox; bw=x2-x1; bh=y2-y1
    if bh==0: return False
    dist=np.sqrt(dx**2+dy**2)
    return trk.prev_dist>8 and dist<trk.prev_dist*0.4 and (bw/bh)>1.8 and area>5000


# ─────────────────────────────────────────────
# TRACKER
# ─────────────────────────────────────────────
class Track:
    def __init__(self,tid,bbox,label,area,center,conf):
        self.id=tid; self.bbox=bbox; self.label=label; self.area=area
        self.center=center; self.confidence=conf; self.lost=0
        self.prev_center=None; self.prev_area=None
        self.prev_dist=0.0; self.was_threat=False
    def update(self,bbox,area,center,conf):
        self.prev_center=self.center; self.prev_area=self.area
        self.bbox=bbox; self.area=area; self.center=center
        self.confidence=conf; self.lost=0

def compute_iou(A,B):
    xA=max(A[0],B[0]); yA=max(A[1],B[1]); xB=min(A[2],B[2]); yB=min(A[3],B[3])
    inter=max(0,xB-xA)*max(0,yB-yA)
    if inter==0: return 0.0
    return inter/((A[2]-A[0])*(A[3]-A[1])+(B[2]-B[0])*(B[3]-B[1])-inter+1e-6)

class IoUTracker:
    def __init__(self): self.tracks={}; self._next=0
    def update(self,dets):
        for t in self.tracks.values(): t.lost+=1
        matched=set()
        for bbox,label,area,center,conf in dets:
            best_iou,best_tid=0.20,None
            for tid,trk in self.tracks.items():
                if tid in matched or trk.label!=label: continue
                s=compute_iou(trk.bbox,bbox)
                if s>best_iou: best_iou,best_tid=s,tid
            if best_tid:
                self.tracks[best_tid].update(bbox,area,center,conf); matched.add(best_tid)
            else:
                self._next+=1; self.tracks[self._next]=Track(self._next,bbox,label,area,center,conf)
        for tid in [t for t,tr in self.tracks.items() if tr.lost>8]: del self.tracks[tid]
        return [t for t in self.tracks.values() if t.lost==0]

def get_zone(cx,cy,fw,fh):
    cx2=fw//2; cy2=fh//2; zw=fw//4; zh=fh//4
    h_z="LEFT" if cx<cx2-zw else ("RIGHT" if cx>cx2+zw else "CENTER")
    v_z="TOP" if cy<cy2-zh else ("BOTTOM" if cy>cy2+zh else "MIDDLE")
    if h_z=="CENTER" and v_z=="MIDDLE": return "FRONT"
    if v_z=="TOP": return f"{h_z}-FRONT"
    if v_z=="BOTTOM": return f"{h_z}-BACK"
    return h_z

def calculate_threat(pp,cp,pa,ca,fps):
    dx=cp[0]-pp[0]; dy=cp[1]-pp[1]; dist=np.sqrt(dx**2+dy**2); ac=ca-pa
    ttc_a=(ca/(ac+1e-5))/max(fps,1) if ac>0 else 9999.0
    ttc_v=(np.sqrt(ca)*0.5/dist)/max(fps,1) if dist>0 else 9999.0
    return max(0.1,min(ttc_a,ttc_v)),dist,abs(dx),dx,dy


# ─────────────────────────────────────────────
# DETECTION LOOP
# ─────────────────────────────────────────────
if run_clicked and uploaded_file:

    try:
        from ultralytics import YOLO
    except ImportError:
        st.error("❌ `ultralytics` not installed. Run: `pip install ultralytics`")
        st.stop()

    # Check if imageio is available for MP4 writing
    try:
        import imageio
        import imageio.plugins.ffmpeg
        USE_IMAGEIO = True
    except Exception:
        USE_IMAGEIO = False

    prog_bar = st.progress(0)
    status   = st.empty()

    status.info("🔄 Loading YOLO model...")
    model = YOLO("yolov8n.pt")

    cap    = cv2.VideoCapture(input_path)
    fps    = cap.get(cv2.CAP_PROP_FPS) or 30.0
    width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total  = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    output_fps = fps * SPEED_FACTOR

    # ── Collect all processed frames in memory ──────────
    # This avoids codec issues entirely — we store RGB frames
    # then write them all at once using imageio (which bundles ffmpeg)
    processed_frames = []

    tracker  = IoUTracker()
    ttc_hist = {}
    frame_id = 0
    e_cnt=eb_cnt=d_cnt=w_cnt=b_cnt=0
    start_t  = time.time()

    status.info("🚀 Processing video... please wait.")

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break
        if frame is None or frame.size==0:
            frame_id+=1; continue

        results = model(frame, conf=0.40, verbose=False)
        dets=[]
        for box in results[0].boxes:
            cls_id=int(box.cls[0]); lbl=model.names[cls_id]; conf=float(box.conf[0])
            if lbl not in ["car","truck","bus","motorcycle","person"]: continue
            x1,y1,x2,y2=map(int,box.xyxy[0]); area=(x2-x1)*(y2-y1)
            if area<MIN_OBJECT_AREA: continue
            dets.append(((x1,y1,x2,y2),lbl,area,((x1+x2)//2,(y1+y2)//2),conf))

        active=tracker.update(dets)
        alerts=[]; highest=None; highest_score=0; has_ebrk=False

        gc=(80,80,80)
        cv2.line(frame,(width//4,0),(width//4,height),gc,1)
        cv2.line(frame,(3*width//4,0),(3*width//4,height),gc,1)
        cv2.line(frame,(0,height//4),(width,height//4),gc,1)
        cv2.line(frame,(0,3*height//4),(width,3*height//4),gc,1)
        cv2.putText(frame,"LEFT",(width//8,height//2),cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)
        cv2.putText(frame,"FRONT",(width//2-40,height//2),cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)
        cv2.putText(frame,"RIGHT",(7*width//8-40,height//2),cv2.FONT_HERSHEY_SIMPLEX,0.5,gc,1)

        for trk in active:
            x1,y1,x2,y2=trk.bbox; cx,cy=trk.center
            area=trk.area; lbl=trk.label; zone=get_zone(cx,cy,width,height)
            cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)
            cv2.putText(frame,f"{lbl} #{trk.id}",(x1,y1-20),cv2.FONT_HERSHEY_SIMPLEX,0.47,(0,255,0),2)
            cv2.putText(frame,f"[{zone}]",(x1,y1-5),cv2.FONT_HERSHEY_SIMPLEX,0.38,(0,255,0),1)
            cv2.putText(frame,f"{trk.confidence:.2f}",(x1,y2+15),cv2.FONT_HERSHEY_SIMPLEX,0.38,(255,255,255),1)

            if frame_id<2 or trk.prev_center is None: continue
            ttc,dist,lat,dx,dy=calculate_threat(trk.prev_center,(cx,cy),trk.prev_area,area,fps)
            if dist<MIN_MOVEMENT: trk.prev_dist=dist; continue

            if trk.id not in ttc_hist: ttc_hist[trk.id]=[]
            ttc_hist[trk.id].append(ttc)
            if len(ttc_hist[trk.id])>3: ttc_hist[trk.id].pop(0)
            s_ttc=float(np.mean(ttc_hist[trk.id]))

            state="SAFE"; color=(0,255,0); score=0
            ac=area-trk.prev_area; ar=area/(trk.prev_area+1e-5)

            if is_vehicle_fallen(trk,dx,dy,area):
                state="DANGER"; color=STATE_COLORS["DANGER"]; score=70; d_cnt+=1
                cv2.putText(frame,"VEHICLE FALLEN!",(x1,y1-55),cv2.FONT_HERSHEY_SIMPLEX,0.55,color,2)
            elif (trk.prev_dist>=10 and dist<trk.prev_dist*0.3 or ar<0.82) and trk.was_threat:
                state="EMERGENCY BRAKE"; color=STATE_COLORS["EMERGENCY BRAKE"]; score=105; has_ebrk=True; eb_cnt+=1
            elif dy>8 and ac>500:
                b_cnt+=1
                if s_ttc<DANGER_TTC:    state="BACKWARD EMERGENCY"; color=STATE_COLORS["BACKWARD EMERGENCY"]; score=95
                elif s_ttc<WARNING_TTC: state="BACKWARD DANGER";    color=STATE_COLORS["BACKWARD DANGER"];    score=75
                else:                   state="BACKWARD RISK";      color=STATE_COLORS["BACKWARD RISK"];      score=55
            elif state=="SAFE":
                if s_ttc<EMERGENCY_TTC:   state="EMERGENCY"; color=STATE_COLORS["EMERGENCY"]; score=100; e_cnt+=1
                elif s_ttc<DANGER_TTC:    state="DANGER";    color=STATE_COLORS["DANGER"];    score=70;  d_cnt+=1
                elif s_ttc<WARNING_TTC:   state="WARNING";   color=STATE_COLORS["WARNING"];   score=40;  w_cnt+=1

            if lat>20 and zone in ["LEFT","RIGHT"] and score<40:
                state="SIDE WARNING"; color=STATE_COLORS["SIDE WARNING"]; score=max(score,35)
            if (x1<60 or x2>width-60 or y1<60 or y2>height-60) and area<15000: score*=0.5

            trk.was_threat=state!="SAFE"; trk.prev_dist=dist

            if state!="SAFE":
                a=dict(bbox=(x1,y1,x2,y2),state=state,color=color,ttc=s_ttc,
                       label=lbl,zone=zone,score=score,dist=dist,curr=(cx,cy),dx=dx,dy=dy)
                alerts.append(a)
                if score>highest_score: highest_score=score; highest=a

            if trk.prev_center and dist>5:
                cv2.arrowedLine(frame,trk.prev_center,(cx,cy),
                                color if state!="SAFE" else (100,100,255),2,tipLength=0.4)

        for a in alerts:
            x1,y1,x2,y2=a['bbox']
            cv2.rectangle(frame,(x1,y1),(x2,y2),a['color'],6 if a['score']>50 else 4)
            cv2.putText(frame,f"{a['label']} — {a['state']}",(x1,y1-40),cv2.FONT_HERSHEY_SIMPLEX,0.6,a['color'],2)
            cv2.putText(frame,f"TTC: {a['ttc']:.1f}s | Move: {a['dist']:.0f}px",(x1,y1-20),cv2.FONT_HERSHEY_SIMPLEX,0.42,a['color'],1)
            draw_prediction_path(frame,a['curr'],a['dx'],a['dy'],a['color'],width,height)

        if has_ebrk and frame_id%6<3:
            cv2.rectangle(frame,(0,0),(width-1,height-1),(0,0,255),20)
            txt="!! EMERGENCY BRAKE !!"
            ts=cv2.getTextSize(txt,cv2.FONT_HERSHEY_DUPLEX,1.6,4)[0]
            cv2.putText(frame,txt,((width-ts[0])//2,height//2),cv2.FONT_HERSHEY_DUPLEX,1.6,(0,50,255),4)

        if highest:
            main_txt=f"ALERT: {highest['zone']} {highest['state']}"
            main_color=STATE_COLORS.get(highest['state'],(0,0,255))
        else:
            main_txt="STATUS: ALL CLEAR"; main_color=(0,255,0)

        elapsed=time.time()-start_t
        pfps=(frame_id+1)/elapsed if elapsed>0 else 0
        ov=frame.copy()
        cv2.rectangle(ov,(0,0),(860,100),(0,0,0),-1)
        cv2.addWeighted(ov,0.55,frame,0.45,0,frame)
        cv2.putText(frame,main_txt,(20,60),cv2.FONT_HERSHEY_SIMPLEX,1.2,main_color,3)
        cv2.putText(frame,f"Tracking: {len(active)}",(20,95),cv2.FONT_HERSHEY_SIMPLEX,0.6,(255,255,255),2)
        cv2.putText(frame,f"FPS: {pfps:.1f}",(width-160,35),cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,255),2)
        draw_info_panel(frame,alerts,len(active),pfps)

        # Store frame as RGB for imageio
        processed_frames.append(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        frame_id+=1

        if frame_id%10==0 or frame_id==total:
            prog_bar.progress(min(frame_id/max(total,1),1.0))
            status.info(f"⚙️ Processing {frame_id}/{total} frames ({100*frame_id/max(total,1):.1f}%)")

    cap.release()
    prog_bar.progress(1.0)
    status.info("💾 Writing output video...")

    # ── Write video using imageio (bundles its own ffmpeg) ──
    out_path = tempfile.mktemp(suffix="_collision.mp4")
    try:
        import imageio
        writer = imageio.get_writer(out_path, fps=output_fps, codec="libx264",
                                    pixelformat="yuv420p", output_params=["-movflags","faststart"])
        for f in processed_frames:
            writer.append_data(f)
        writer.close()
        status.success("✅ Detection complete!")
    except Exception as e:
        # Fallback: write AVI with OpenCV if imageio fails
        status.warning(f"imageio failed ({e}), trying OpenCV fallback...")
        out_path = tempfile.mktemp(suffix="_collision.avi")
        out_wr = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*'XVID'),
                                  output_fps, (width, height))
        for f in processed_frames:
            out_wr.write(cv2.cvtColor(f, cv2.COLOR_RGB2BGR))
        out_wr.release()
        status.success("✅ Detection complete! (AVI format)")

    # ── Alert summary metrics ──
    st.divider()
    st.markdown("### 🚨 Alert Summary")
    st.markdown(f"""
    <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-bottom:20px;">
        <div class="metric-card"><div class="metric-val" style="color:#FF2222">{e_cnt}</div><div class="metric-label">🔴 Emergency</div></div>
        <div class="metric-card"><div class="metric-val" style="color:#FF8800">{d_cnt}</div><div class="metric-label">🟠 Danger</div></div>
        <div class="metric-card"><div class="metric-val" style="color:#FFFF00">{w_cnt}</div><div class="metric-label">🟡 Warning</div></div>
        <div class="metric-card"><div class="metric-val" style="color:#FF4400">{eb_cnt}</div><div class="metric-label">🛑 Emerg. Brake</div></div>
        <div class="metric-card"><div class="metric-val" style="color:#00AAFF">{b_cnt}</div><div class="metric-label">🔵 Backward</div></div>
    </div>
    """, unsafe_allow_html=True)

    # ── Output video — read as bytes for reliable st.video() ──
    st.subheader("📥 Output Video")
    with open(out_path, "rb") as f:
        video_bytes = f.read()

    st.video(video_bytes)

    ext = "mp4" if out_path.endswith(".mp4") else "avi"
    st.download_button(
        label=f"⬇️ Download Processed Video ({ext.upper()})",
        data=video_bytes,
        file_name=f"{Path(uploaded_file.name).stem}_collision.{ext}",
        mime=f"video/{ext}",
        use_container_width=True
    )
