# import cv2
# import numpy as np
# import mediapipe as mp

# # --------------------------
# # Webcam setup
# # --------------------------
# cap = cv2.VideoCapture(0)
# cap.set(3, 1280)
# cap.set(4, 720)

# # --------------------------
# # MediaPipe hands
# # --------------------------
# mp_hands = mp.solutions.hands
# hands = mp_hands.Hands(
#     max_num_hands=2,
#     min_detection_confidence=0.7,
#     min_tracking_confidence=0.7
# )
# mp_draw = mp.solutions.drawing_utils

# # --------------------------
# # Variables
# # --------------------------
# draw_color = (255, 0, 255)
# brush_thickness = 10
# xp, yp = 0, 0  # previous point for drawing
# canvas = np.zeros((720, 1280, 3), np.uint8)

# # Buttons and slider
# buttons = [
#     (0, 125, (255, 0, 0), "Blue"),
#     (320, 125, (0, 255, 0), "Green"),
#     (640, 125, (0, 0, 255), "Red"),
#     (960, 125, (0, 0, 0), "Clear")
# ]

# slider_x, slider_y = 0, 150
# slider_width, slider_height = 1280, 50
# slider_min, slider_max = 1, 50

# # --------------------------
# # Functions
# # --------------------------
# def fingers_up(lm):
#     """Return list of fingers status: 1=up,0=down"""
#     tips = [4, 8, 12, 16, 20]
#     fingers = []

#     # Thumb
#     fingers.append(lm[tips[0]][0] > lm[tips[0]-1][0])
#     # Other fingers
#     for i in range(1, 5):
#         fingers.append(lm[tips[i]][1] < lm[tips[i]-2][1])
#     return fingers

# # --------------------------
# # Main loop
# # --------------------------
# while True:
#     success, img = cap.read()
#     if not success:
#         break
#     img = cv2.flip(img, 1)  # mirror image
#     img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
#     result = hands.process(img_rgb)

#     # Draw color buttons
#     for x, y, color, name in buttons:
#         cv2.rectangle(img, (x, 0), (x+320, y), color, cv2.FILLED)
#         cv2.putText(img, name, (x+90, 80), cv2.FONT_HERSHEY_SIMPLEX,
#                     1, (255,255,255), 2)

#     # Draw brush thickness slider
#     cv2.rectangle(img, (slider_x, slider_y), (slider_x+slider_width, slider_y+slider_height), (50,50,50), cv2.FILLED)
#     cv2.putText(img, f"Brush: {brush_thickness}", (10, slider_y+35),
#                 cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)
#     # slider fill
#     slider_fill = int((brush_thickness - slider_min)/(slider_max - slider_min)*slider_width)
#     cv2.rectangle(img, (slider_x, slider_y), (slider_fill, slider_y+slider_height), (200,200,200), cv2.FILLED)

#     # Process hands
#     if result.multi_hand_landmarks:
#         for idx, hand in enumerate(result.multi_hand_landmarks):
#             lm_list = []
#             for lm in hand.landmark:
#                 h, w, _ = img.shape
#                 lm_list.append((int(lm.x * w), int(lm.y * h)))

#             fingers = fingers_up(lm_list)
#             x1, y1 = lm_list[8]   # Index
#             x2, y2 = lm_list[12]  # Middle

#             # Hand label
#             hand_label = result.multi_handedness[idx].classification[0].label

#             # ✊ Fist = clear canvas
#             if fingers == [0,0,0,0,0]:
#                 canvas = np.zeros((720,1280,3), np.uint8)
#                 xp, yp = 0, 0

#             # ✌ Selection Mode (fingers 1 and 2 up)
#             if fingers[1] and fingers[2]:
#                 xp, yp = 0,0
#                 # Check color buttons
#                 if y1 < 125:
#                     if x1 < 320:
#                         draw_color=(255,0,0)
#                     elif x1 < 640:
#                         draw_color=(0,255,0)
#                     elif x1 < 960:
#                         draw_color=(0,0,255)
#                     else:
#                         canvas = np.zeros((720,1280,3), np.uint8)
#                 # Check thickness slider
#                 elif slider_y <= y1 <= slider_y+slider_height:
#                     # Map x1 to thickness
#                     brush_thickness = int(slider_min + (x1 - slider_x)/(slider_width) * (slider_max - slider_min))
#                     brush_thickness = max(slider_min, min(slider_max, brush_thickness))

#             # ☝ Draw Mode (only index finger up)
#             elif fingers[1] and not fingers[2]:
#                 if xp==0 and yp==0:
#                     xp, yp = x1, y1
#                 cv2.line(canvas,(xp,yp),(x1,y1), draw_color, int(brush_thickness))
#                 xp, yp = x1, y1

#             # Draw hand landmarks
#             mp_draw.draw_landmarks(img, hand, mp_hands.HAND_CONNECTIONS)

#     # Merge canvas
#     img_gray = cv2.cvtColor(canvas,cv2.COLOR_BGR2GRAY)
#     _, img_inv = cv2.threshold(img_gray,50,255,cv2.THRESH_BINARY_INV)
#     img_inv = cv2.cvtColor(img_inv,cv2.COLOR_GRAY2BGR)
#     img = cv2.bitwise_and(img,img_inv)
#     img = cv2.bitwise_or(img,canvas)

#     cv2.imshow("Virtual Air Canvas", img)
#     if cv2.waitKey(1) & 0xFF==ord('q'):
#         break

# cap.release()
# cv2.destroyAllWindows()


import cv2
import numpy as np
import mediapipe as mp

# --------------------------
# Webcam setup
# --------------------------
cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

# --------------------------
# MediaPipe hands
# --------------------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

# --------------------------
# Variables
# --------------------------
draw_color = (255, 0, 255)
brush_thickness = 10
xp, yp = 0, 0  # previous point for drawing
canvas = np.zeros((720, 1280, 3), np.uint8)

# Buttons and slider
buttons = [
    (0, 125, (255, 0, 0), "Blue"),
    (320, 125, (0, 255, 0), "Green"),
    (640, 125, (0, 0, 255), "Red"),
    (960, 125, (0, 0, 0), "Clear")
]

slider_x, slider_y = 0, 150
slider_width, slider_height = 1280, 50
slider_min, slider_max = 1, 50

# --------------------------
# Functions
# --------------------------
def fingers_up(lm):
    """Return list of fingers status: 1=up,0=down"""
    tips = [4, 8, 12, 16, 20]
    fingers = []

    # Thumb
    fingers.append(lm[tips[0]][0] > lm[tips[0]-1][0])
    # Other fingers
    for i in range(1, 5):
        fingers.append(lm[tips[i]][1] < lm[tips[i]-2][1])
    return fingers

# --------------------------
# Main loop
# --------------------------
while True:
    success, img = cap.read()
    if not success:
        break
    img = cv2.flip(img, 1)  # mirror image
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    result = hands.process(img_rgb)

    # Draw color buttons
    for x, y, color, name in buttons:
        cv2.rectangle(img, (x, 0), (x+320, y), color, cv2.FILLED)
        cv2.putText(img, name, (x+90, 80), cv2.FONT_HERSHEY_SIMPLEX,
                    1, (255,255,255), 2)

    # Draw brush thickness slider
    cv2.rectangle(img, (slider_x, slider_y), (slider_x+slider_width, slider_y+slider_height), (50,50,50), cv2.FILLED)
    cv2.putText(img, f"Brush: {brush_thickness}", (10, slider_y+35),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)
    # slider fill
    slider_fill = int((brush_thickness - slider_min)/(slider_max - slider_min)*slider_width)
    cv2.rectangle(img, (slider_x, slider_y), (slider_fill, slider_y+slider_height), (200,200,200), cv2.FILLED)

    # Process hands
    if result.multi_hand_landmarks:
        for idx, hand in enumerate(result.multi_hand_landmarks):
            lm_list = []
            for lm in hand.landmark:
                h, w, _ = img.shape
                lm_list.append((int(lm.x * w), int(lm.y * h)))

            fingers = fingers_up(lm_list)
            x1, y1 = lm_list[8]   # Index
            x2, y2 = lm_list[12]  # Middle

            # Hand label
            hand_label = result.multi_handedness[idx].classification[0].label

            # -----------------------------
            # ✊ Fist = clear canvas (commented out)
            # if fingers == [0,0,0,0,0]:
            #     canvas = np.zeros((720,1280,3), np.uint8)
            #     xp, yp = 0, 0
            # -----------------------------

            # ✌ Selection Mode (fingers 1 and 2 up)
            if fingers[1] and fingers[2]:
                xp, yp = 0,0
                # Check color buttons
                if y1 < 125:
                    if x1 < 320:
                        draw_color=(255,0,0)
                    elif x1 < 640:
                        draw_color=(0,255,0)
                    elif x1 < 960:
                        draw_color=(0,0,255)
                    else:
                        canvas = np.zeros((720,1280,3), np.uint8)
                # Check thickness slider
                elif slider_y <= y1 <= slider_y+slider_height:
                    # Map x1 to thickness
                    brush_thickness = int(slider_min + (x1 - slider_x)/(slider_width) * (slider_max - slider_min))
                    brush_thickness = max(slider_min, min(slider_max, brush_thickness))

            # ☝ Draw Mode (only index finger up)
            elif fingers[1] and not fingers[2]:
                if xp==0 and yp==0:
                    xp, yp = x1, y1
                cv2.line(canvas,(xp,yp),(x1,y1), draw_color, int(brush_thickness))
                xp, yp = x1, y1

            # Draw hand landmarks
            mp_draw.draw_landmarks(img, hand, mp_hands.HAND_CONNECTIONS)

    # Merge canvas
    img_gray = cv2.cvtColor(canvas,cv2.COLOR_BGR2GRAY)
    _, img_inv = cv2.threshold(img_gray,50,255,cv2.THRESH_BINARY_INV)
    img_inv = cv2.cvtColor(img_inv,cv2.COLOR_GRAY2BGR)
    img = cv2.bitwise_and(img,img_inv)
    img = cv2.bitwise_or(img,canvas)

    cv2.imshow("Virtual Air Canvas", img)
    if cv2.waitKey(1) & 0xFF==ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
