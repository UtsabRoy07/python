import os
import urllib.request
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import math

class HandDetector:
    def __init__(self, mode=False, max_hands=2, complexity=1, detection_con=0.5, track_con=0.5):
        """
        Initializes the modern MediaPipe Tasks hand landmarker.
        Automatically checks for and downloads the standard hand landmarker model file
        if it does not exist locally.
        """
        self.mode = mode
        self.max_hands = max_hands
        self.complexity = complexity
        self.detection_con = detection_con
        self.track_con = track_con
        
        # Self-healing download of the model file
        self.model_path = "hand_landmarker.task"
        self.model_url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
        if not os.path.exists(self.model_path):
            print("Downloading hand landmarker model. Please wait...")
            urllib.request.urlretrieve(self.model_url, self.model_path)
            print("Model downloaded successfully!")
            
        # Hand joint connections mapping
        self.connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),      # Thumb
            (0, 5), (5, 6), (6, 7), (7, 8),      # Index
            (5, 9), (9, 10), (10, 11), (11, 12),  # Middle
            (9, 13), (13, 14), (14, 15), (15, 16),# Ring
            (13, 17), (0, 17), (17, 18), (18, 19), (19, 20) # Pinky
        ]
        
        self.init_detector()

    def init_detector(self):
        """
        Builds the HandLandmarker task instance from options.
        """
        base_options = python.BaseOptions(model_asset_path=self.model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_hands=self.max_hands,
            min_hand_detection_confidence=self.detection_con,
            min_hand_presence_confidence=self.track_con,
            min_tracking_confidence=self.track_con
        )
        self.hands = vision.HandLandmarker.create_from_options(options)
        self.results = None

    def update_parameters(self, detection_con, track_con):
        """
        Dynamically updates detection and tracking confidence.
        Reinitializes the model only if settings change.
        """
        detection_con = float(detection_con)
        track_con = float(track_con)
        if abs(self.detection_con - detection_con) > 0.01 or abs(self.track_con - track_con) > 0.01:
            self.detection_con = detection_con
            self.track_con = track_con
            self.init_detector()

    def find_hands(self, img, draw=True, draw_neon=True):
        """
        Processes BGR frame and draws custom glowing neon skeleton overlays.
        """
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        self.results = self.hands.detect(mp_image)
        
        if self.results.hand_landmarks:
            for hand_lms in self.results.hand_landmarks:
                if draw:
                    if draw_neon:
                        self.draw_custom_neon_landmarks(img, hand_lms)
                    else:
                        self.draw_standard_landmarks(img, hand_lms)
        return img

    def draw_custom_neon_landmarks(self, img, hand_lms):
        """
        Draws glowing neon connection tubes and glowing joints.
        """
        h, w, c = img.shape
        coords = {}
        
        for id, lm in enumerate(hand_lms):
            cx, cy = int(lm.x * w), int(lm.y * h)
            coords[id] = (cx, cy)
            
        # Draw neon line connections
        for connection in self.connections:
            start_idx, end_idx = connection
            if start_idx in coords and end_idx in coords:
                pt1 = coords[start_idx]
                pt2 = coords[end_idx]
                # Outer magenta glow
                cv2.line(img, pt1, pt2, (180, 0, 255), 5, cv2.LINE_AA)
                # Inner sharp bright pink line
                cv2.line(img, pt1, pt2, (255, 100, 255), 2, cv2.LINE_AA)
                
        # Draw glowing joint circles
        for id, pt in coords.items():
            if id in [4, 8, 12, 16, 20]:  # Finger tips
                cv2.circle(img, pt, 8, (255, 255, 0), -1, cv2.LINE_AA)
                cv2.circle(img, pt, 4, (255, 255, 255), -1, cv2.LINE_AA)
            else:  # Standard joints
                cv2.circle(img, pt, 6, (255, 0, 180), -1, cv2.LINE_AA)
                cv2.circle(img, pt, 3, (255, 150, 255), -1, cv2.LINE_AA)

    def draw_standard_landmarks(self, img, hand_lms):
        """
        Draws default connections using solid lines and circles.
        """
        h, w, c = img.shape
        coords = {}
        for id, lm in enumerate(hand_lms):
            cx, cy = int(lm.x * w), int(lm.y * h)
            coords[id] = (cx, cy)
            
        for connection in self.connections:
            start_idx, end_idx = connection
            if start_idx in coords and end_idx in coords:
                cv2.line(img, coords[start_idx], coords[end_idx], (250, 44, 250), 2, cv2.LINE_AA)
                
        for pt in coords.values():
            cv2.circle(img, pt, 4, (121, 22, 76), -1, cv2.LINE_AA)

    def find_position(self, img):
        """
        Extracts landmark pixel coordinates, bounding box, and handedness for all hands.
        """
        lm_list = []
        if self.results and self.results.hand_landmarks:
            h, w, c = img.shape
            for hand_idx, hand_lms in enumerate(self.results.hand_landmarks):
                hand_lm = []
                x_list = []
                y_list = []
                for id, lm in enumerate(hand_lms):
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    hand_lm.append([id, cx, cy])
                    x_list.append(cx)
                    y_list.append(cy)
                
                # Bounding box
                x_min, x_max = min(x_list), max(x_list)
                y_min, y_max = min(y_list), max(y_list)
                bbox = (x_min, y_min, x_max, y_max)
                
                # Handedness extraction from Category lists
                handedness = "Right"
                if self.results.handedness and hand_idx < len(self.results.handedness):
                    categories = self.results.handedness[hand_idx]
                    if categories:
                        # Tasks API Category lists have category_name attribute
                        handedness = categories[0].category_name
                
                lm_list.append({
                    "landmarks": hand_lm,
                    "bbox": bbox,
                    "handedness": handedness
                })
        return lm_list

    def fingers_up(self, hand_info):
        """
        Detects which fingers are extended (1) or folded (0).
        """
        landmarks = hand_info["landmarks"]
        handedness = hand_info["handedness"]
        fingers = []
        
        # 1. Thumb (Horizontal check)
        if handedness == "Left":
            fingers.append(1 if landmarks[4][1] > landmarks[3][1] else 0)
        else:
            fingers.append(1 if landmarks[4][1] < landmarks[3][1] else 0)
            
        # 2. Other 4 fingers (Vertical check)
        tip_ids = [8, 12, 16, 20]
        for tip in tip_ids:
            if landmarks[tip][2] < landmarks[tip - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)
                
        return fingers

    def detect_gesture(self, hand_info, fingers):
        """
        Identifies active gestures based on extended finger configuration.
        """
        landmarks = hand_info["landmarks"]
        
        # Fist: All down
        if fingers == [0, 0, 0, 0, 0]:
            return "Fist"
        
        # Open Hand: All up
        if fingers == [1, 1, 1, 1, 1]:
            return "Open Hand"
        
        # Peace Sign: Index and Middle up, others down
        if fingers == [0, 1, 1, 0, 0] or fingers == [1, 1, 1, 0, 0]:
            if fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 0 and fingers[4] == 0:
                return "Peace Sign"
                
        # Pointing: Index up, all others down
        if fingers == [0, 1, 0, 0, 0] or fingers == [1, 1, 0, 0, 0]:
            if fingers[1] == 1 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 0:
                return "Pointing"
                
        # Thumbs Up / Down: Only thumb up
        if fingers == [1, 0, 0, 0, 0]:
            if landmarks[4][2] < landmarks[2][2]:
                return "Thumbs Up"
            elif landmarks[4][2] > landmarks[2][2]:
                return "Thumbs Down"
                
        return "Tracking"

    def get_distance(self, p1, p2, landmarks):
        """
        Calculates pixel distance between two landmarks.
        """
        x1, y1 = landmarks[p1][1], landmarks[p1][2]
        x2, y2 = landmarks[p2][1], landmarks[p2][2]
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        length = math.hypot(x2 - x1, y2 - y1)
        return length, [x1, y1, x2, y2, cx, cy]
