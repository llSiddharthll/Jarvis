from utils.math3d import distance

class GestureRecognizer:
    def __init__(self):
        pass

    def recognize(self, landmarks):
        """
        Recognize simple gestures based on landmarks.
        landmarks: List of (x, y, z) tuples.
        Returns: String gesture name or None.
        """
        if not landmarks:
            return None

        # Landmarks mapping (MediaPipe Hands)
        # 0: Wrist
        # 4: Thumb tip
        # 5: Index MCP
        # 8: Index tip
        # 12: Middle tip
        # 16: Ring tip
        # 20: Pinky tip

        thumb_tip = landmarks[4]
        index_mcp = landmarks[5]
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]
        wrist = landmarks[0]

        # Calculate Reference Scale (Distance from Wrist to Index MCP)
        # This roughly represents the size of the palm/hand.
        palm_size = distance(wrist, index_mcp)
        if palm_size == 0: palm_size = 0.01 # Avoid div by zero

        # Pinch detection (Thumb + Index close)
        pinch_dist = distance(thumb_tip, index_tip)
        
        # Threshold: Pinch if distance is less than 50% of palm size
        if pinch_dist < 0.6 * palm_size:
            return "PINCH"

        # Point detection (Index extended, others curled)
        # Index tip should be far from wrist (extended)
        # Middle tip should be close to wrist (curled)
        index_dist = distance(index_tip, wrist)
        middle_dist = distance(middle_tip, wrist)
        
        # Thresholds relative to palm size
        # Extended finger ~ 2.0x palm size (from wrist to tip)
        # Curled finger ~ 1.0x palm size (from wrist to tip)
        if index_dist > 1.5 * palm_size and middle_dist < 1.2 * palm_size:
             return "POINT"

        # Open Palm (All fingers extended)

from collections import deque, Counter

class GestureSmoother:
    def __init__(self, history_len=5, threshold=3):
        self.history = deque(maxlen=history_len)
        self.threshold = threshold

    def add(self, gesture):
        """
        Add a gesture observation (can be None).
        Returns the smoothed gesture if consistent, else current smoothed state or None.
        """
        self.history.append(gesture)

    def get_smoothed_gesture(self):
        if not self.history:
            return None
        
        # Count occurrences in history
        counts = Counter(self.history)
        most_common, count = counts.most_common(1)[0]
        
        # If most common gesture appears more than threshold, return it
        if count >= self.threshold:
            return most_common
        
        return None

