import cv2
import time
import math
from pynput.keyboard import Controller as KeyboardController, Key


def distance(p1, p2):
    return math.hypot(p2.x - p1.x, p2.y - p1.y)


class FastPinch:
    def __init__(self, threshold):
        self.threshold = threshold
        self.was_below = False

    def update(self, dist):
        if dist < self.threshold and not self.was_below:
            self.was_below = True
            return "press"

        if dist > self.threshold:
            self.was_below = False

        return None


class AirKeyboard:

    def __init__(self, config):
        self.config = config
        self.keyboard = KeyboardController()

        self.rows = [
            list("QWERTYUIOP"),
            list("ASDFGHJKL"),
            list("ZXCVBNM")
        ]

        self.hovered_key = None
        self.active_key = None
        self.hover_start = 0

        self.last_key_time = 0
        self.last_typed_key = None

        self.pinch_states = {
            finger: FastPinch(config["pinch_press"])
            for finger in ["index", "middle", "ring", "pinky"]
        }

    def draw(self, frame):
        h, w, _ = frame.shape

        self.kb_height = int(h * self.config["keyboard_height_ratio"])
        self.kb_y_start = h - self.kb_height

        cv2.rectangle(frame, (0, self.kb_y_start), (w, h), (40, 40, 40), -1)

        self.key_w = int(w / 12)
        self.key_h = int((self.kb_height - 40) / 3)

        self.keys_positions = []

        for row_index, row in enumerate(self.rows):

            row_y = self.kb_y_start + 20 + row_index * (self.key_h + 10)
            row_width = len(row) * self.key_w
            start_x = (w - row_width) // 2

            for col_index, key in enumerate(row):

                x = start_x + col_index * self.key_w
                y = row_y

                self.keys_positions.append(
                    (key, x, y, self.key_w - 5, self.key_h - 5)
                )

                color = (200, 200, 200)

                if key == self.hovered_key:
                    color = (0, 255, 255)

                if key == self.active_key:
                    color = (0, 255, 0)

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + self.key_w - 5, y + self.key_h - 5),
                    color,
                    -1
                )

                cv2.putText(
                    frame,
                    key,
                    (x + 15, y + 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 0, 0),
                    2
                )


    def update(self, frame, landmarks):

        h, w, _ = frame.shape

        thumb = landmarks[4]

        fingers = {
            "index": landmarks[8],
            "middle": landmarks[12],
            "ring": landmarks[16],
            "pinky": landmarks[20]
        }

        bindings = self.config["keyboard_bindings"]

        for name, tip in fingers.items():

            dist = distance(tip, thumb)
            event = self.pinch_states[name].update(dist)
            action = bindings[name]

            if event != "press":
                continue

            if action == "space":
                self.keyboard.press(Key.space)
                self.keyboard.release(Key.space)

            elif action == "backspace":
                self.keyboard.press(Key.backspace)
                self.keyboard.release(Key.backspace)

            elif action == "type":

                # typing зависит от активной клавиши
                if self.active_key:

                    if (
                        self.active_key != self.last_typed_key
                        or time.time() - self.last_key_time
                        > self.config["keyboard_cooldown"]
                    ):

                        self.keyboard.press(self.active_key.lower())
                        self.keyboard.release(self.active_key.lower())

                        self.last_key_time = time.time()
                        self.last_typed_key = self.active_key

        index_tip = fingers["index"]

        finger_x = int(index_tip.x * w)
        finger_y = int(index_tip.y * h)

        if finger_y < self.kb_y_start:
            self.hovered_key = None
            self.active_key = None
            return False

        current_key = None

        for key, x, y, kw, kh in self.keys_positions:
            if x < finger_x < x + kw and y < finger_y < y + kh:
                current_key = key
                break

        if current_key != self.hovered_key:
            self.hovered_key = current_key
            self.hover_start = time.time()
            self.active_key = None

        if (
            self.hovered_key
            and time.time() - self.hover_start
            > self.config["hover_delay"]
        ):
            self.active_key = self.hovered_key

        return False