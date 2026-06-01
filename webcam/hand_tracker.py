import cv2
import time
import numpy as np
import mediapipe as mp
import pygame


class HandTracker:
    def __init__(self, camera_index: int = 0):
        self.camera_index = camera_index
        self.capture = None
        self.hands = None
        self.mp_draw = None
        self.last_tip = None
        self.last_time = time.time()
        self.frame = None
        self._tip_history = []
        self.hand_summary = {
            "hand_detected": False,
            "hand_type": None,
            "blade_points": [],
            "swipe_direction": None,
            "speed": 0.0,
        }
        self._initialize_camera()
        self._initialize_mediapipe()

    def _initialize_camera(self):
        """Initialize camera with fallback options."""
        try:
            # Try with default backend first
            self.capture = cv2.VideoCapture(self.camera_index)
            if not self.capture.isOpened():
                raise RuntimeError("Camera failed to open with default backend")
        except Exception as e:
            print(f"Warning: Could not initialize camera: {e}")
            try:
                # Fallback: Try again with explicit parameter
                self.capture = cv2.VideoCapture(self.camera_index)
                if not self.capture or not self.capture.isOpened():
                    raise RuntimeError("Camera failed with fallback attempt")
            except Exception as e2:
                print(f"Error: Could not initialize camera: {e2}")
                self.capture = None

    def _initialize_mediapipe(self):
        """Initialize MediaPipe Hands solution."""
        try:
            self.hands = mp.solutions.hands.Hands(
                static_image_mode=False,
                max_num_hands=2,
                min_detection_confidence=0.65,
                min_tracking_confidence=0.6,
            )
            self.mp_draw = mp.solutions.drawing_utils
        except Exception as e:
            print(f"Error: Could not initialize MediaPipe Hands: {e}")
            self.hands = None
            self.mp_draw = None

    def read(self):
        """Read and process frame from camera."""
        if not self.capture or not self.capture.isOpened() or not self.hands:
            return self._empty_summary()

        try:
            success, frame = self.capture.read()
            if not success or frame is None:
                return self._empty_summary()

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb)
            blade_points = []
            hand_type = None
            swipe_direction = None
            speed = 0.0

            if results.multi_hand_landmarks and results.multi_handedness:
                self.hand_summary["hand_detected"] = True
                for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                    hand_type = handedness.classification[0].label
                    index_tip = hand_landmarks.landmark[8]
                    h, w, _ = frame.shape
                    x, y = int(index_tip.x * w), int(index_tip.y * h)
                    # store tip into history for smoothing
                    self._tip_history.append((x, y))
                    if len(self._tip_history) > 6:
                        self._tip_history.pop(0)
                    # simple moving average smoothing
                    avg_x = int(sum(p[0] for p in self._tip_history) / len(self._tip_history))
                    avg_y = int(sum(p[1] for p in self._tip_history) / len(self._tip_history))
                    # ignore small jitter
                    if self.last_tip is not None:
                        if abs(avg_x - self.last_tip[0]) < 2 and abs(avg_y - self.last_tip[1]) < 2:
                            avg_x, avg_y = self.last_tip
                    blade_points.append((avg_x, avg_y))
                    if self.last_tip is not None:
                        dt = max(time.time() - self.last_time, 1e-3)
                        distance = np.linalg.norm(np.array((x, y)) - np.array(self.last_tip))
                        speed = distance / dt
                        if distance > 25:
                            delta = np.array((x, y)) - np.array(self.last_tip)
                            swipe_direction = self._direction_from_vector(delta)
                    self.last_tip = (x, y)
                    self.last_time = time.time()
                    self.hand_summary.update(
                        {
                            "hand_type": hand_type,
                            "blade_points": blade_points,
                            "swipe_direction": swipe_direction,
                            "speed": speed,
                        }
                    )
            else:
                self.hand_summary.update(self._empty_summary())

            self.frame = frame
            return self.hand_summary
        except Exception as e:
            print(f"Error reading frame: {e}")
            return self._empty_summary()

    def _empty_summary(self):
        """Return empty hand summary."""
        return {
            "hand_detected": False,
            "hand_type": None,
            "blade_points": [],
            "swipe_direction": None,
            "speed": 0.0,
        }

    def _direction_from_vector(self, delta):
        """Determine direction from velocity vector."""
        dx, dy = float(delta[0]), float(delta[1])
        if abs(dx) > abs(dy):
            return "Right" if dx > 0 else "Left"
        return "Down" if dy > 0 else "Up"

    def draw_preview(self, surface, rect, alpha: int = 120):
        """Draw webcam preview on pygame surface."""
        if self.frame is None:
            return

        try:
            frame = cv2.resize(self.frame, (rect[2], rect[3]))
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_transposed = np.transpose(frame, (1, 0, 2))
            pygame_surface = pygame.surfarray.make_surface(frame_transposed)
            preview_surface = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
            pygame_surface = pygame_surface.convert()
            pygame_surface.set_alpha(alpha)
            preview_surface.blit(pygame_surface, (0, 0))
            surface.blit(preview_surface, (rect[0], rect[1]))
        except Exception:
            pass

    def release(self):
        """Release camera and cleanup resources."""
        try:
            if self.hands:
                self.hands.close()
            if self.capture and self.capture.isOpened():
                self.capture.release()
        except Exception as e:
            print(f"Warning during cleanup: {e}")
