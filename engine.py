import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from PySide6.QtCore import QThread, Signal

from mouse import AirMouse
from keyboard import AirKeyboard


class GestureEngine(QThread):

    frame_ready = Signal(object)

    def __init__(self, config):
        super().__init__()
        self.config = config
        self.running = False
        self.cap = None

    def run(self):

        self.running = True

        BaseOptions = python.BaseOptions
        HandLandmarker = vision.HandLandmarker
        HandLandmarkerOptions = vision.HandLandmarkerOptions
        VisionRunningMode = vision.RunningMode

        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=self.config["model_path"]),
            running_mode=VisionRunningMode.VIDEO,
            num_hands=2
        )

        landmarker = HandLandmarker.create_from_options(options)

        self.cap = cv2.VideoCapture(0)

        mouse = AirMouse(self.config)
        keyboard = AirKeyboard(self.config)

        frame_timestamp = 0

        while self.running:

            ret, frame = self.cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=frame
            )

            frame_timestamp += 1
            result = landmarker.detect_for_video(mp_image, frame_timestamp)

            keyboard.draw(frame)

            left_hand = None
            right_hand = None

            if result.hand_landmarks and result.handedness:
                for landmarks, handedness in zip(
                        result.hand_landmarks,
                        result.handedness
                ):
                    label = handedness[0].category_name

                    # IMPORTANT: swap because of flip
                    if label == "Left":
                        right_hand = landmarks
                    elif label == "Right":
                        left_hand = landmarks

            mouse_locked = False

            if self.config["keyboard_hand"] == "left" and left_hand:
                mouse_locked = keyboard.update(frame, left_hand)

            if self.config["keyboard_hand"] == "right" and right_hand:
                mouse_locked = keyboard.update(frame, right_hand)

            if self.config["mouse_hand"] == "left" and left_hand:
                mouse.update(left_hand, mouse_locked)

            if self.config["mouse_hand"] == "right" and right_hand:
                mouse.update(right_hand, mouse_locked)

            self.frame_ready.emit(frame)

        self.cleanup()

    def stop(self):
        self.running = False
        self.wait()

    def cleanup(self):
        if self.cap:
            self.cap.release()
            self.cap = None