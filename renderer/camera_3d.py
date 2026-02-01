class Camera3D:
    def __init__(self):
        pass

    def project(self, point_3d, width, height):
        # Simplified perspective projection
        x, y, z = point_3d
        
        if z == 0: z = 0.1 # Avoid division by zero
        
        scale = 500 / z
        screen_x = int(width / 2 + x * scale)
        screen_y = int(height / 2 - y * scale)
        
        return (screen_x, screen_y)
