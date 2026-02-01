import cv2
import numpy as np
import math

def draw_cube(canvas, center, size, color, camera_3d, rotation=(0,0,0)):
    """
    Draw a wireframe cube.
    center: (x, y, z)
    size: edge length
    color: (B, G, R)
    camera_3d: Camera3D instance for projection
    rotation: (rx, ry, rz) in degrees
    """
    h, w, _ = canvas.shape
    x, y, z = center
    half = size / 2

    # Define 8 corners relative to center (unrotated local space)
    corners_local = [
        [-half, -half, -half],
        [half, -half, -half],
        [half, half, -half],
        [-half, half, -half],
        [-half, -half, half],
        [half, -half, half],
        [half, half, half],
        [-half, half, half],
    ]

    # Convert to radians
    rx, ry, rz = np.radians(rotation)

    # Rotation Matrices
    Rx = np.array([
        [1, 0, 0],
        [0, np.cos(rx), -np.sin(rx)],
        [0, np.sin(rx), np.cos(rx)]
    ])
    
    Ry = np.array([
        [np.cos(ry), 0, np.sin(ry)],
        [0, 1, 0],
        [-np.sin(ry), 0, np.cos(ry)]
    ])
    
    Rz = np.array([
        [np.cos(rz), -np.sin(rz), 0],
        [np.sin(rz), np.cos(rz), 0],
        [0, 0, 1]
    ])

    # Combined Rotation Matrix: R = Rz * Ry * Rx
    R = Rz @ Ry @ Rx

    # Transform and Project
    points_2d = []
    for p in corners_local:
        # Rotate
        p_rotated = R @ np.array(p)
        
        # Translate
        p_world = (x + p_rotated[0], y + p_rotated[1], z + p_rotated[2])
        
        points_2d.append(camera_3d.project(p_world, w, h))

    # Draw 12 edges
    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),  # Back face
        (4, 5), (5, 6), (6, 7), (7, 4),  # Front face
        (0, 4), (1, 5), (2, 6), (3, 7)   # Connecting edges
    ]

    for start_idx, end_idx in edges:
        p1 = points_2d[start_idx]
        p2 = points_2d[end_idx]
        cv2.line(canvas, p1, p2, color, 2)
