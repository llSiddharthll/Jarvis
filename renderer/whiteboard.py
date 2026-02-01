import cv2
import numpy as np

class Whiteboard:
    def __init__(self, width=1280, height=720):
        self.canvas = np.zeros((height, width, 3), dtype=np.uint8)

    def draw_line(self, p1, p2, color=(255, 255, 255), thickness=2):
        cv2.line(self.canvas, p1, p2, color, thickness)

    def draw_circle(self, center, radius, color=(0, 255, 0), thickness=-1):
        cv2.circle(self.canvas, center, radius, color, thickness)

    def clear(self):
        self.canvas.fill(0)

    def get_image(self):
        return self.canvas
