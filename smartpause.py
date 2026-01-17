import cv2
import pyautogui
import time

# Load detectors
print("Loading face detector...")
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

# Configuration - ADJUST THESE
LOOK_THRESHOLD_AWAY = 100    # Threshold to trigger "looking away"
LOOK_THRESHOLD_BACK = 50     # Threshold to resume watching (hysteresis)
FACE_MIN_SIZE = 80           # Minimum face size to detect
EYE_MIN_SIZE = 15            # Minimum eye size
COOLDOWN = 1.5               # Seconds between actions
STABILITY_FRAMES = 3         # Require N frames of same state before triggering

# Setup
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error: Could not open webcam")
    exit(1)

# Set camera properties
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)

is_playing = True
last_action_time = 0
detected_eyes = 0
looking_away_count = 0  # Count consecutive frames of looking away
looking_back_count = 0  # Count consecutive frames of looking back

print("Program Started!")
print("Face detection running...")
print(f"Thresholds: Away={LOOK_THRESHOLD_AWAY}, Back={LOOK_THRESHOLD_BACK}, Cooldown: {COOLDOWN}s")
print(f"Stability: {STABILITY_FRAMES} frames required")
print("Press 'q' to quit.\n")

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Detect faces
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.15,
        minNeighbors=5,
        minSize=(FACE_MIN_SIZE, FACE_MIN_SIZE)
    )
    
    looking_at_screen = False
    detected_eyes = 0
    
    if len(faces) > 0:
        # Get the largest face
        face = max(faces, key=lambda f: f[2] * f[3])
        x, y, fw, fh = face
        
        # Draw face box
        cv2.rectangle(frame, (x, y), (x + fw, y + fh), (100, 200, 100), 2)
        
        # Get ROI (region of interest)
        roi_gray = gray[y:y+fh, x:x+fw]
        roi_color = frame[y:y+fh, x:x+fw]
        
        # Detect eyes in face ROI
        eyes = eye_cascade.detectMultiScale(
            roi_gray,
            scaleFactor=1.05,
            minNeighbors=4,
            minSize=(EYE_MIN_SIZE, EYE_MIN_SIZE)
        )
        
        detected_eyes = len(eyes)
        
        if detected_eyes >= 2:
            # Sort by X position
            eyes = sorted(eyes, key=lambda e: e[0])
            
            # Use first two eyes (leftmost and second)
            eye1 = eyes[0]
            eye2 = eyes[1]
            
            # Eye centers in frame coordinates
            eye1_center_x = x + eye1[0] + eye1[2] // 2
            eye2_center_x = x + eye2[0] + eye2[2] // 2
            
            eyes_center = (eye1_center_x + eye2_center_x) // 2
            face_center_x = x + fw // 2
            
            # How far eyes are from face center
            offset = abs(eyes_center - face_center_x)
            
            # Draw eyes
            for (ex, ey, ew, eh) in [eye1, eye2]:
                cv2.rectangle(roi_color, (ex, ey), (ex + ew, ey + eh), (0, 255, 255), 2)
            
            # Debug info
            cv2.line(frame, (face_center_x, y), (face_center_x, y + fh), (0, 255, 0), 2)  # Face center
            cv2.line(frame, (eyes_center, y), (eyes_center, y + fh), (0, 0, 255), 2)      # Eyes center
            cv2.putText(frame, f"Offset: {offset}", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
            
            # Decision with hysteresis
            if offset > LOOK_THRESHOLD_AWAY:  # Looking away
                looking_away_count += 1
                looking_back_count = 0
            elif offset < LOOK_THRESHOLD_BACK:  # Looking at screen
                looking_back_count += 1
                looking_away_count = 0
            # else: in the dead zone, don't change counters
        else:
            # No eyes detected - treat as looking away
            looking_away_count += 1
            looking_back_count = 0
            cv2.putText(frame, f"Only {detected_eyes} eyes detected", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 100, 255), 2)
    else:
        # No face detected - treat as looking away
        looking_away_count += 1
        looking_back_count = 0
        cv2.putText(frame, "NO FACE DETECTED", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
    
    # Determine screen watching based on stable counts
    if looking_away_count >= STABILITY_FRAMES:
        looking_at_screen = False
        looking_away_count = STABILITY_FRAMES  # Cap it
    elif looking_back_count >= STABILITY_FRAMES:
        looking_at_screen = True
        looking_back_count = STABILITY_FRAMES  # Cap it
    
    # Display status
    status = "WATCHING ✓" if looking_at_screen else "LOOKING AWAY ✗"
    color = (0, 255, 0) if looking_at_screen else (0, 0, 255)
    cv2.putText(frame, status, (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.3, color, 3)
    
    # Control logic
    current_time = time.time()
    
    if not looking_at_screen and is_playing:
        if (current_time - last_action_time) > COOLDOWN:
            print("→ PAUSE")
            pyautogui.press('space')
            is_playing = False
            last_action_time = current_time
    
    elif looking_at_screen and not is_playing:
        if (current_time - last_action_time) > COOLDOWN:
            print("→ RESUME")
            pyautogui.press('space')
            is_playing = True
            last_action_time = current_time
    
    cv2.imshow('Attention Aware Player', frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("\nQuitting...")
