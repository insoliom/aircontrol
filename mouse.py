import math
from pynput.mouse import Controller as MouseController, Button
from screeninfo import get_monitors


def distance(p1, p2):
    return math.hypot(p2.x - p1.x, p2.y - p1.y)


class PinchState:
    def __init__(self, press, release):
        self.press = press
        self.release = release
        self.is_pressed = False

    def update(self, dist):
        if not self.is_pressed and dist < self.press:
            self.is_pressed = True
            return "press"
        if self.is_pressed and dist > self.release:
            self.is_pressed = False
            return "release"
        return None


class AirMouse:

    def __init__(self, config):
        self.config = config
        self.mouse = MouseController()

        monitor = get_monitors()[0]
        self.screen_w = monitor.width
        self.screen_h = monitor.height

        self.prev_x = 0
        self.prev_y = 0

        # динамический диапазон руки
        self.min_x = 1
        self.max_x = 0
        self.min_y = 1
        self.max_y = 0

        self.pinch_states = {
            finger: PinchState(config["pinch_press"], config["pinch_release"])
            for finger in ["index", "middle", "ring", "pinky"]
        }

    def normalize(self, value, min_v, max_v):
        if max_v - min_v < 0.01:
            return 0.5
        return (value - min_v) / (max_v - min_v)

    def update(self, landmarks, mouse_locked):

        if mouse_locked:
            return

        thumb = landmarks[4]

        fingers = {
            "index": landmarks[8],
            "middle": landmarks[12],
            "ring": landmarks[16],
            "pinky": landmarks[20]
        }

        index_tip = fingers["index"]

        self.min_x = min(self.min_x, index_tip.x)
        self.max_x = max(self.max_x, index_tip.x)
        self.min_y = min(self.min_y, index_tip.y)
        self.max_y = max(self.max_y, index_tip.y)

        x_norm = self.normalize(index_tip.x, self.min_x, self.max_x)
        y_norm = self.normalize(index_tip.y, self.min_y, self.max_y)

        screen_x = self.screen_w * x_norm
        screen_y = self.screen_h * y_norm

        smoothing = self.config["smoothing"]

        curr_x = self.prev_x + (screen_x - self.prev_x) / smoothing
        curr_y = self.prev_y + (screen_y - self.prev_y) / smoothing

        self.mouse.position = (curr_x, curr_y)
        self.prev_x, self.prev_y = curr_x, curr_y

        bindings = self.config["mouse_bindings"]

        for name, tip in fingers.items():
            dist = distance(tip, thumb)
            event = self.pinch_states[name].update(dist)
            action = bindings[name]

            if action == "none":
                continue

            if action == "left_click" and event == "press":
                self.mouse.click(Button.left)

            elif action == "right_click" and event == "press":
                self.mouse.click(Button.right)

            elif action == "hold_left":
                if event == "press":
                    self.mouse.press(Button.left)
                if event == "release":
                    self.mouse.release(Button.left)

            elif action == "hold_right":
                if event == "press":
                    self.mouse.press(Button.right)
                if event == "release":
                    self.mouse.release(Button.right)