[README.md](https://github.com/user-attachments/files/36693786/README.md)
# Rido Gesture

Control your computer's mouse and media keys with hand gestures and a webcam.

Built with Python, OpenCV, MediaPipe and PyAutoGUI. Created by **Lucky Kumar**.

## Features

- Move the mouse pointer with your index finger
- Left click and right click
- Scroll up and down
- Turn the volume up<img width="1600" height="1000" alt="workflow" src="https://github.com/user-attachments/assets/daf343d4-199e-4b26-82e9-4a3e77d8c03b" />

- Hold an open palm to stop all actions
- Live camera preview showing the detected gesture

## Gestures

| Gesture | How to do it | Action |
|---|---|---|
| One finger | Raise only the index finger | Move mouse |
| Pinch | Index finger raised, touch thumb to index tip | Left click |
| Two fingers | Raise index and middle, move hand up or down | Scroll |
| Fist | Fold all four fingers | Right click |
| Thumb + middle | Index folded, ring and little finger raised, touch thumb to middle tip | Volume up |
| Open palm | Raise all four fingers | Pause (while held) |

## How it works

![Rido Gesture workflow diagram](docs/workflow.png)

1. OpenCV captures a webcam frame and mirrors it.
2. MediaPipe Hand Landmarker finds 21 points on one hand.
3. The script checks which fingers are raised and measures fingertip distances.
4. PyAutoGUI performs the matching mouse or keyboard action.

## Technologies used

| Technology | Purpose |
|---|---|
| Python | Programming language |
| OpenCV | Webcam capture, drawing and preview window |
| MediaPipe Hand Landmarker | Hand landmark detection |
| PyAutoGUI | Mouse, scroll and media key control |

## Requirements

- Python 3.9 or later
- A webcam
- Windows, macOS or Linux with a desktop session
- Internet connection for the first run (to download the hand model)

## Setup

**1. Clone the repository** (replace `YOUR_USERNAME`)

```bash
git clone https://github.com/YOUR_USERNAME/rido-gesture.git
cd rido-gesture
```

**2. Create a virtual environment**

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

**3. Install the dependencies**

```bash
pip install -r requirements.txt
```

**4. Run**

```bash
python handgesture.py
```

The first run downloads `hand_landmarker.task` into the folder you run it from.

### Permissions

- **macOS:** allow Camera and Accessibility access for your terminal or editor (System Settings → Privacy & Security).
- **Linux:** PyAutoGUI works best in an X11 session; Wayland may block mouse control. You may also need `sudo apt install python3-tk python3-dev`.

## Stopping the program

- Click the preview window and press **x**.
- Emergency stop: move the mouse into a screen corner using your physical mouse or touchpad (PyAutoGUI fail-safe).

## Tips

- Use good, even lighting and keep your whole hand in the frame.
- A relaxed or closed hand counts as a fist and right-clicks, so move your hand out of view when not using it.
- To change the camera, edit `cv2.VideoCapture(0)`.
- To change pointer smoothing, edit `smooth = 5` (higher is smoother but slower).

## Known limitations

- The thumbs-up play/pause gesture is in the code but never triggers, because it is read as a fist first.
- Scrolling can be slow or need quick hand movements, especially on Windows.
- Only one hand is tracked.

## Project structure

```
rido-gesture/
├── handgesture.py
├── requirements.txt
├── README.md
└── docs/
    └── workflow.png
```
