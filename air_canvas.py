import cv2
import numpy as np
import mediapipe as mp
import math
import time

# Webcam
cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

# MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.7,
                       min_tracking_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# Variables
draw_color = (255, 0, 255)
brush_thickness = 10
xp, yp = 0, 0
pinch_active = False
canvas = np.zeros((720, 1280, 3), np.uint8)

# EMA smoothing
smoothed_thickness = brush_thickness
alpha = 0.2  # EMA factor (0 < alpha <=1)

# Cooldown
last_pinch_time = 0
pinch_delay = 0.05  # seconds

# Buttons
buttons = [
    (0, 125, (255, 0, 0), "Blue"),
    (320, 125, (0, 255, 0), "Green"),
    (640, 125, (0, 0, 255), "Red"),
    (960, 125, (0, 0, 0), "Clear")
]

def fingers_up(lm):
    tips = [4, 8, 12, 16, 20]
    fingers = []
    # Thumb
    fingers.append(lm[tips[0]][0] > lm[tips[0] - 1][0])
    # Other fingers
    for i in range(1, 5):
        fingers.append(lm[tips[i]][1] < lm[tips[i] - 2][1])
    return fingers

while True:
    success, img = cap.read()
    if not success:
        break
    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    result = hands.process(img_rgb)

    # Draw buttons
    for x, y, color, name in buttons:
        cv2.rectangle(img, (x, 0), (x + 320, y), color, cv2.FILLED)
        cv2.putText(img, name, (x + 90, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    if result.multi_hand_landmarks:
        for hand in result.multi_hand_landmarks:
            lm_list = []
            for lm in hand.landmark:
                h, w, _ = img.shape
                lm_list.append((int(lm.x * w), int(lm.y * h)))

            fingers = fingers_up(lm_list)
            x1, y1 = lm_list[8]   # Index
            x2, y2 = lm_list[12]  # Middle
            x4, y4 = lm_list[4]   # Thumb

            # ✊ FIST = CLEAR
            if fingers == [0, 0, 0, 0, 0]:
                canvas = np.zeros((720, 1280, 3), np.uint8)
                xp, yp = 0, 0

            # ✌ SELECTION MODE
            if fingers[1] and fingers[2]:
                xp, yp = 0, 0
                pinch_active = False
                if y1 < 125:
                    if x1 < 320:
                        draw_color = (255, 0, 0)
                    elif x1 < 640:
                        draw_color = (0, 255, 0)
                    elif x1 < 960:
                        draw_color = (0, 0, 255)
                    else:
                        canvas = np.zeros((720, 1280, 3), np.uint8)

            # ☝ DRAW MODE
            elif fingers[1] and not fingers[2]:
                pinch_active = False
                if xp == 0 and yp == 0:
                    xp, yp = x1, y1
                cv2.line(canvas, (xp, yp), (x1, y1),
                         draw_color, int(smoothed_thickness))
                xp, yp = x1, y1

                # 🤏 PINCH MODE (FIXED)
            if fingers[0] and fingers[1] and not fingers[2]:
                pinch_distance = math.hypot(x4 - x1, y4 - y1)
            
                # Draw pinch visual indicator
                cv2.line(img, (x1, y1), (x4, y4), (0, 255, 255), 3)
                cv2.circle(img, (x1, y1), 8, (0, 255, 255), cv2.FILLED)
                cv2.circle(img, (x4, y4), 8, (0, 255, 255), cv2.FILLED)
                cv2.putText(img, f"{int(pinch_distance)}", (x1+20, y1-20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
                # Activate pinch mode
                pinch_active = True
            
                # Cooldown: update brush only every pinch_delay seconds
                if time.time() - last_pinch_time > pinch_delay:
                    last_pinch_time = time.time()
                    if pinch_distance < 100:
                        brush_thickness = max(5, brush_thickness - 1)
                    elif pinch_distance > 150:
                        brush_thickness = min(50, brush_thickness + 1)
            
                # EMA smoothing
                smoothed_thickness = int(alpha * brush_thickness + (1 - alpha) * smoothed_thickness)
            
            else:
                pinch_active = False


            mp_draw.draw_landmarks(
                img, hand, mp_hands.HAND_CONNECTIONS
            )

    # Merge canvas
    img_gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
    _, img_inv = cv2.threshold(img_gray, 50, 255, cv2.THRESH_BINARY_INV)
    img_inv = cv2.cvtColor(img_inv, cv2.COLOR_GRAY2BGR)
    img = cv2.bitwise_and(img, img_inv)
    img = cv2.bitwise_or(img, canvas)

    # Display brush size
    cv2.putText(img, f"Brush: {smoothed_thickness}", (1050, 700),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    cv2.imshow("Advanced Virtual Air Canvas", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
