import sys
import os
import cv2
import numpy as np
import math

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.math3d import distance

from vision.camera import Camera
from vision.hands import HandTracker

from vision.gestures import GestureRecognizer, GestureSmoother

from audio.wake_word import WakeWordDetector
from audio.stt import SpeechToText
from audio.tts import TextToSpeech
from intent.router import IntentRouter
from scene.state import SceneState
from scene.objects import SceneObject
from renderer.whiteboard import Whiteboard
from renderer.camera_3d import Camera3D
from renderer.shapes import draw_cube

def main():
    # Initialize Perception
    camera = Camera()
    hand_tracker = HandTracker()
    gesture_recognizer = GestureRecognizer()
    gesture_smoother = GestureSmoother(history_len=5, threshold=3) 

    # Initialize Audio & Intent (Simulated)
    wake_word = WakeWordDetector()
    stt = SpeechToText()
    tts = TextToSpeech()
    intent_router = IntentRouter()

    # Initialize Scene & Renderer
    scene_state = SceneState()
    whiteboard = Whiteboard()
    camera_3d = Camera3D()

    # Add a demo cube
    cube = SceneObject("Cube1", position=(0, 0, 50), scale=(1, 1, 1))
    scene_state.add_object(cube)

    # State variables
    prev_index_pos = None
    grabbed_object = None
    last_spawn_pos = None

    print("Jarvis System Fully Initialized.")
    print("Press 'q' to quit.")

    cv2.namedWindow("Jarvis – Spatial AI", cv2.WND_PROP_FULLSCREEN)
    cv2.setWindowProperty("Jarvis – Spatial AI", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    while True:
        frame = camera.read()
        if frame is None:
            break
        
        h, w, _ = frame.shape

        # Vision Pipeline
        hands, result = hand_tracker.process(frame)
        hand_tracker.draw(frame, result)

        gesture = None
        index_tip_2d = None
        
        if hands:
            hand_landmarks = hands[0]
            raw_gesture = gesture_recognizer.recognize(hand_landmarks)
            
            # Smooth the gesture
            gesture_smoother.add(raw_gesture)
            gesture = gesture_smoother.get_smoothed_gesture()
            
            # Get Index Tip coordinates
            ix, iy = hand_landmarks[8][0], hand_landmarks[8][1]
            index_tip_2d = (ix, iy)
        else:
            gesture_smoother.add(None)
            gesture = gesture_smoother.get_smoothed_gesture()

        # --- Interaction Logic ---
        
        # Calculate Hand Orientation (Roll)
        hand_roll = 0.0
        if hands:
            # Index MCP (5) and Pinky MCP (17)
            idx_mcp = hands[0][5]
            pinky_mcp = hands[0][17]
            # Calculate angle in degrees
            # Note: y increases downwards in image coordinates
            dx = pinky_mcp[0] - idx_mcp[0]
            dy = pinky_mcp[1] - idx_mcp[1]
            hand_roll = math.degrees(math.atan2(dy, dx))
        
        # 1. Air Drawing (POINT)
        if gesture == "POINT" and index_tip_2d:
             if prev_index_pos:
                 whiteboard.draw_line(prev_index_pos, index_tip_2d, color=(0, 255, 255), thickness=4)
             prev_index_pos = index_tip_2d
        else:
             prev_index_pos = None

        # 2. Object Manipulation & Builder Mode (PINCH)
        is_pinching = (gesture == "PINCH")
        is_releasing = (gesture == "OPEN_PALM")
        
        if is_pinching and hands:
            # Map Hand Position to 3D World
            hand_px_x = hands[0][8][0]
            hand_px_y = hands[0][8][1]
            
            hand_x_norm = (hand_px_x / w) - 0.5 
            hand_y_norm = 0.5 - (hand_px_y / h) 
            
            # Sensitivity Factor
            world_x = hand_x_norm * 20 
            world_y = hand_y_norm * 20
            world_pos = (world_x, world_y, 50) 

            # Interaction State Machine
            if grabbed_object:
                # MODE: MANIPULATE (Move & Rotate)
                grabbed_object.position[0] = world_x 
                grabbed_object.position[1] = world_y
                # Update rotation (only Roll Z for now)
                # offset 20 degrees to align natural hand
                grabbed_object.rotation[2] = -hand_roll - 20 
                
            else:
                # MODE: CHECK GRAB or BUILD
                
                # Check collision with existing objects
                closest_obj = None
                min_dist = float('inf')
                
                for obj in scene_state.objects:
                    d = math.sqrt((obj.position[0] - world_x)**2 + (obj.position[1] - world_y)**2)
                    if d < min_dist:
                        min_dist = d
                        closest_obj = obj
                
                # Debug: Show Distance
                cv2.putText(frame, f"Dist: {min_dist:.1f}", (int(hand_px_x), int(hand_px_y - 20)), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)

                # Threshold to grab (increased significantly for usability)
                if min_dist < 4.0: 
                    grabbed_object = closest_obj
                else:
                    # MODE: BUILDER (Spawn Line)
                    should_spawn = False
                    if last_spawn_pos is None:
                        should_spawn = True
                    else:
                        d_spawn = math.sqrt((last_spawn_pos[0] - world_x)**2 + (last_spawn_pos[1] - world_y)**2)
                        # Reduced spacing to 1.5 units (approx 5-10% of screen) for connected look
                        if d_spawn > 1.5: 
                            should_spawn = True
                    
                    if should_spawn:
                        new_name = f"Cube_{len(scene_state.objects)}"
                        # Snap z? Keep it simple.
                        new_cube = SceneObject(new_name, position=world_pos, scale=(1, 1, 1))
                        # Inherit rotation if desired
                        new_cube.rotation[2] = -hand_roll - 20 
                        scene_state.add_object(new_cube)
                        last_spawn_pos = world_pos
                        cv2.putText(frame, "SPAWNED!", (w//2, h//2), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                        
        elif is_releasing:
            grabbed_object = None
            last_spawn_pos = None 

        # --- Rendering ---

        # Blend Whiteboard
        wb_img = whiteboard.get_image()
        # Create mask
        gray = cv2.cvtColor(wb_img, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(gray, 10, 255, cv2.THRESH_BINARY)
        mask_inv = cv2.bitwise_not(mask)
        
        # Black-out area of whiteboard in frame
        frame_bg = cv2.bitwise_and(frame, frame, mask=mask_inv)
        # Take only region of whiteboard from whiteboard image
        wb_fg = cv2.bitwise_and(wb_img, wb_img, mask=mask)
        # Add them
        frame = cv2.add(frame_bg, wb_fg)

        # Render 3D Objects
        for obj in scene_state.objects:
            draw_cube(frame, obj.position, 10, (255, 0, 255), camera_3d, rotation=obj.rotation)
        
        # HUD Overlay
        cv2.rectangle(frame, (10, 10), (250, 120), (0, 0, 0), -1) 
        cv2.rectangle(frame, (10, 10), (250, 120), (0, 255, 0), 1)
        
        cv2.putText(frame, f"JARVIS SYS v1.0", (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)
        if gesture:
            cv2.putText(frame, f"GESTURE: {gesture}", (20, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1)

        cv2.putText(frame, f"Roll: {hand_roll:.1f}", (20, 115), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
            
        status = "IDLE"
        if gesture == "POINT": status = "DRAWING"
        elif gesture == "PINCH": 
            if grabbed_object: status = "GRAB/ROTATE"
            else: status = "BUILDING"
        
        cv2.putText(frame, f"STATUS: {status}", (20, 95), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)

        cv2.imshow("Jarvis – Spatial AI", frame)

        if cv2.waitKey(1) & 0xFF == 27:  # ESC
            break

    camera.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
