import cv2 #Downlod this module /pip install opencv-python
import mediapipe as mp # /pip install mediapipe
import pyautogui# /pip install pyautogui
import math
import time
import os
import urllib.request

MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
MODEL_FILE = "hand_landmarker.task"

if not os.path.exists(MODEL_FILE):
    print("Downloading hand model...")
    urllib.request.urlretrieve(MODEL_URL, MODEL_FILE)
    print("Model downloaded.")

pyautogui.PAUSE = 0
pyautogui.FAILSAFE = True

screen_w, screen_h = pyautogui.size()


mp_image = mp.Image
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_FILE),
    running_mode=RunningMode.IMAGE,
    num_hands=1,
    min_hand_detection_confidence=0.6,
    min_hand_presence_confidence=0.6,
    min_tracking_confidence=0.6
)

landmarker = HandLandmarker.create_from_options(options)

connections = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19) 
]

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("ERROR: Could not open webcam.")
    landmarker.close()
    raise SystemExit

prev_x = 0
prev_y = 0
smooth = 5

last_left_click = 0
last_right_click = 0
last_action = 0

scroll_reference = None

paused = False


def distance(a, b):
    return math.sqrt(
        (a.x - b.x) ** 2 +
        (a.y - b.y) ** 2
    )


def finger_up(landmarks, tip, pip):
    return landmarks[tip].y < landmarks[pip].y


def draw_hand(frame, landmarks):
    h, w, _ = frame.shape

    points = []

    for lm in landmarks:
        x = int(lm.x * w)
        y = int(lm.y * h)
        points.append((x, y))

        cv2.circle(
            frame,
            (x, y),
            5,
            (24, 2, 0),
            -10
        )

    for a, b in connections:
        cv2.line(
            frame,
            points[a],
            points[5],
            (255, 234, 9),
            2
        )


while True:

    success, frame = cap.read()

    if not success:
        print("Could not read webcam.")
        break

    frame = cv2.flip(frame, 1)

    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    image = mp_image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb
    )

    result = landmarker.detect(image)

    gesture = "Show me your hand plz"

    if result.hand_landmarks:

        landmarks = result.hand_landmarks[0]

        draw_hand(frame, landmarks)

        index_up = finger_up(
            landmarks,
            8,
            5
        )

        middle_up = finger_up(
            landmarks,
            12,
            10
        )

        ring_up = finger_up(
            landmarks,
            16,
            14
        )

        pinky_up = finger_up(
            landmarks,
            20,
            18
        )

        thumb_up = landmarks[4].y < landmarks[3].y

        pinch = distance(
            landmarks[4],
            landmarks[8]
        )

        middle_pinch = distance(
            landmarks[4],
            landmarks[12]
        )

        index_x = landmarks[8].x
        index_y = landmarks[8].y

        now = time.time()

       
        if index_up and middle_up and ring_up and pinky_up:

            gesture = "OPEN PALM - PAUSED"
            paused = True
            scroll_reference = None

       
        elif not index_up and not middle_up and not ring_up and not pinky_up:

            gesture = "FIST - RIGHT CLICK"
            paused = False

            if now - last_right_click > 0.7:

                pyautogui.rightClick()

                last_right_click = now

        elif index_up and middle_up and not ring_up and not pinky_up:

            gesture = "TWO FINGERS - SCROLL"
            paused = False

            current_y = landmarks[12].y

            if scroll_reference is not None:

                movement = current_y - scroll_reference

                if abs(movement) > 0.015:

                    amount = int(-movement * 40)

                    if amount != 0:
                        pyautogui.scroll(amount)

            scroll_reference = current_y

        elif index_up and not middle_up and not ring_up and not pinky_up:

            paused = False
            scroll_reference = None

            if pinch < 0.055:

                gesture = "PINCH - LEFT CLICK"

                if now - last_left_click > 0.6:

                    pyautogui.click()

                    last_left_click = now

            else:

                gesture = "finger 1 - MOUSE"

                target_x = int(
                    index_x * screen_w
                )

                target_y = int(
                    index_y * screen_h
                )

                if prev_x == 0:
                    prev_x = target_x
                    prev_y = target_y

                mouse_x = prev_x + (
                    target_x - prev_x
                ) / smooth

                mouse_y = prev_y + (
                    target_y - prev_y
                ) / smooth

                pyautogui.moveTo(
                    int(mouse_x),
                    int(mouse_y)
                )

                prev_x = int(mouse_x)
                prev_y = int(mouse_y)

        elif middle_pinch < 0.055 and middle_up:

            gesture = "THUMB + MIDDLE - VOLUME UP"

            if now - last_action > 0.25:

                pyautogui.press("volumeup")

                last_action = now

            scroll_reference = None

       
        elif thumb_up and not index_up and not middle_up and not ring_up and not pinky_up:

            gesture = "THUMB UP - PLAY / PAUSE"

            if now - last_action > 1.0:

                pyautogui.press("playpause")

                last_action = now

        else:

            gesture = "READY"
            scroll_reference = None

    else:

        prev_x = 0
        prev_y = 0
        scroll_reference = None

    if paused:

        cv2.putText(
            frame,
            "PEAUSED",
            (30, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 255),
            2
        )

    cv2.putText(
        frame,
        gesture,
        (30, 90),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        "Rido Gesture by Lucky Kumar",
        (30, h - 25),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.imshow(
        "A HAMFER Product",
        frame
    )
    key = cv2.waitKey(1) & 0xFF

    if key == ord("x"):
        break
    
cap.release()
landmarker.close()
cv2.destroyAllWindows()
