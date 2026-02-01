class SceneObject:
    def __init__(self, name, position=(0,0,0), scale=(1,1,1), rotation=(0,0,0)):
        self.name = name
        self.position = list(position)
        self.scale = list(scale)
        self.rotation = list(rotation) # (Rx, Ry, Rz) in degrees

    def move(self, dx, dy, dz):
        self.position[0] += dx
        self.position[1] += dy
        self.position[2] += dz
