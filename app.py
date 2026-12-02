# app.py — GestureVolumeAI (Final Clean OSD + Accuracy + No Pylance Errors)
# ---------------------------------------------------------
# 🤏 Right Hand (Thumb + Index)        → Volume Control
# ✌️ Right Hand (Index + Middle)       → Screenshot
# 🖐️ Left Hand (Open Palm, Thumb Down) → Brightness
# ✊ Left Hand (Closed Fist)            → Dim Screen
# ---------------------------------------------------------

import cv2, mediapipe as mp, numpy as np, math, os, datetime, threading, time
from collections import deque
from ctypes import POINTER, cast
from comtypes import CLSCTX_ALL, CoCreateInstance, CoInitialize
from pycaw.utils import CLSID_MMDeviceEnumerator, IMMDeviceEnumerator
from pycaw.pycaw import IAudioEndpointVolume

# Optional dependencies
try:
    import screen_brightness_control as sbc
except Exception:
    sbc = None
try:
    from PIL import ImageGrab
except Exception:
    ImageGrab = None

# ============================================================
# AUDIO INIT (Stable CoCreateInstance)
# ============================================================
def init_audio():
    """Initialize system audio safely using COM."""
    try:
        CoInitialize()
        enumerator = CoCreateInstance(CLSID_MMDeviceEnumerator, interface=IMMDeviceEnumerator)
        device = enumerator.GetDefaultAudioEndpoint(0, 1)  # eRender, eMultimedia
        interface = device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        vol_iface = cast(interface, POINTER(IAudioEndpointVolume))
        try:
            min_db, max_db, _ = vol_iface.GetVolumeRange()
        except Exception:
            min_db, max_db = None, None
        print("🎧 Audio initialized (CoCreateInstance).")
        return vol_iface, min_db, max_db
    except Exception as e:
        print("⚠ Audio initialization failed:", e)
        return None, None, None


volume_iface, MIN_DB, MAX_DB = init_audio()

def set_system_volume_scalar(scalar):
    """Set volume using scalar 0.0–1.0."""
    if volume_iface is None:
        return False
    try:
        volume_iface.SetMasterVolumeLevelScalar(float(np.clip(scalar, 0.0, 1.0)), None)
        return True
    except Exception:
        try:
            if MIN_DB is not None and MAX_DB is not None:
                db = float(np.interp(scalar, [0.0, 1.0], [MIN_DB, MAX_DB]))
                volume_iface.SetMasterVolumeLevel(db, None)
                return True
        except Exception:
            pass
    return False

# ============================================================
# BRIGHTNESS / SCREENSHOT
# ============================================================
def set_brightness(level_percent: int):
    if sbc is None:
        return False
    try:
        sbc.set_brightness(int(np.clip(level_percent, 0, 100)))
        return True
    except Exception:
        return False


def take_screenshot_async():
    def _shot():
        if ImageGrab is None:
            print("⚠ Pillow not installed, skipping screenshot.")
            return
        try:
            os.makedirs("screenshots", exist_ok=True)
            ts = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            path = os.path.join("screenshots", f"screenshot_{ts}.png")
            ImageGrab.grab().save(path)
            print(f"[INFO] Screenshot saved: {path}")
        except Exception as e:
            print("⚠ Screenshot failed:", e)
    threading.Thread(target=_shot, daemon=True).start()

# ============================================================
# PARAMETERS
# ============================================================
DIST_MEDIAN_WINDOW = 5
EXP_SMOOTH_ALPHA = 0.18
HAND_SIZE_NORMALIZER = 250.0
MIN_NORM_DIST = 0.06
MAX_NORM_DIST = 0.60
VOL_UPDATE_THRESHOLD = 2

median_buf = deque(maxlen=DIST_MEDIAN_WINDOW)
exp_smoothed = None
prev_applied_vol = None
last_brightness = 50
if sbc:
    try:
        br = sbc.get_brightness()
        last_brightness = int(br[0]) if isinstance(br, list) else int(br)
    except Exception:
        pass
initial_brightness = last_brightness

# ============================================================
# DRAWING UTILITIES
# ============================================================
def draw_osd(frame, vol_percent, bri_percent, msg, fps_val):
    h, w = frame.shape[:2]
    cv2.rectangle(frame, (10, 10), (370, 110), (30, 30, 30), -1)
    cv2.putText(frame, f"FPS: {int(fps_val)}", (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (220, 220, 220), 2)
    cv2.putText(frame, f"Volume: {vol_percent if vol_percent is not None else '--'}%", (20, 62),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (220, 220, 220), 2)
    cv2.putText(frame, f"Brightness: {bri_percent}%", (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (220, 220, 220), 2)

    bar_w = int(w * 0.45)
    x0 = (w - bar_w) // 2
    y1, y2 = h - 70, h - 40

    # Volume bar
    cv2.rectangle(frame, (x0, y1), (x0 + bar_w, y1 + 18), (60, 60, 60), -1)
    if vol_percent is not None:
        fill = int(bar_w * (vol_percent / 100))
        cv2.rectangle(frame, (x0, y1), (x0 + fill, y1 + 18), (50, 220, 50), -1)
    cv2.putText(frame, "Volume", (x0 - 90, y1 + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 2)

    # Brightness bar
    cv2.rectangle(frame, (x0, y2), (x0 + bar_w, y2 + 18), (60, 60, 60), -1)
    fill_b = int(bar_w * (bri_percent / 100))
    cv2.rectangle(frame, (x0, y2), (x0 + fill_b, y2 + 18), (60, 160, 255), -1)
    cv2.putText(frame, "Brightness", (x0 - 110, y2 + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 2)

    if msg:
        cv2.rectangle(frame, (w - 420, 10), (w - 10, 60), (30, 30, 30), -1)
        cv2.putText(frame, msg, (w - 410, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 180, 255), 2)

# ============================================================
# MAIN LOOP
# ============================================================
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7, min_tracking_confidence=0.6)
mp_draw = mp.solutions.drawing_utils
cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

print("✅ GestureVolumeAI (OSD) running. Press 'q' to quit.")
fps, prev_time = 0, time.time()
status_message = ""
vol_feedback = None
screenshot_timer, dim_timer = 0, 0

while True:
    success, frame = cap.read()
    if not success:
        break
    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    now = time.time()
    fps = 1.0 / (now - prev_time)
    prev_time = now

    if results.multi_hand_landmarks and results.multi_handedness:
        for i, hand in enumerate(results.multi_hand_landmarks):
            label = results.multi_handedness[i].classification[0].label
            mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)
            lm = [(int(p.x * w), int(p.y * h)) for p in hand.landmark]
            tip_ids = [4, 8, 12, 16, 20]

            fingers = [0]*5
            if label == "Right":
                fingers[0] = 1 if lm[4][0] < lm[3][0] else 0
            else:
                fingers[0] = 1 if lm[4][0] > lm[3][0] else 0
            for j in range(1,5):
                fingers[j] = 1 if lm[tip_ids[j]][1] < lm[tip_ids[j]-2][1] else 0
            state = tuple(fingers)

            # Right hand gestures
            if label == "Right":
                # Volume
                if state == (1,1,0,0,0):
                    thumb, index = lm[4], lm[8]
                    dist = math.hypot(index[0]-thumb[0], index[1]-thumb[1])
                    bbox_w = max([p[0] for p in lm]) - min([p[0] for p in lm])
                    norm = dist / max(bbox_w, 1)
                    mapped = (norm - MIN_NORM_DIST) / (MAX_NORM_DIST - MIN_NORM_DIST)
                    mapped = float(np.clip(mapped, 0.0, 1.0))
                    median_buf.append(mapped)
                    median_val = float(np.median(np.array(median_buf)))
                    if exp_smoothed is None:
                        exp_smoothed = median_val
                    else:
                        exp_smoothed = EXP_SMOOTH_ALPHA * median_val + (1 - EXP_SMOOTH_ALPHA) * exp_smoothed
                    vol_percent = int(round(exp_smoothed * 100))
                    if prev_applied_vol is None or abs(vol_percent - prev_applied_vol) >= VOL_UPDATE_THRESHOLD:
                        if set_system_volume_scalar(exp_smoothed):
                            prev_applied_vol = vol_percent
                            vol_feedback = vol_percent
                            status_message = f"Volume: {vol_percent}%"
                    cv2.line(frame, thumb, index, (0,255,0), 2)
                elif state == (0,1,1,0,0) and screenshot_timer == 0:
                    take_screenshot_async()
                    screenshot_timer = 30
                    status_message = "📸 Screenshot Taken!"

            # Left hand gestures
            if label == "Left":
                if state == (0,1,1,1,1):  # Brightness
                    xs = [p[0] for p in lm]; ys = [p[1] for p in lm]
                    area = (max(xs)-min(xs))*(max(ys)-min(ys))
                    bri = int(np.clip(np.interp(area, [15000, 150000], [0, 100]), 0, 100))
                    if set_brightness(bri):
                        last_brightness = bri
                        status_message = f"Brightness: {bri}%"
                elif state == (0,0,0,0,0) and dim_timer == 0:
                    set_brightness(20)
                    last_brightness = 20
                    dim_timer = 60
                    status_message = "🌙 Dimmed to 20%"

    # timers
    if screenshot_timer > 0:
        screenshot_timer -= 1
    if dim_timer > 0:
        dim_timer -= 1

    # draw OSD
    draw_osd(frame, vol_feedback, last_brightness, status_message, fps)
    cv2.imshow("GestureVolumeAI (OSD)", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
set_brightness(initial_brightness)
print("Goodbye! Brightness restored.")
