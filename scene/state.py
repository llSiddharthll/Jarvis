class SceneState:
    def __init__(self):
        self.objects = []
        self.selected_object = None

    def add_object(self, obj):
        self.objects.append(obj)

    def remove_object(self, obj):
        if obj in self.objects:
            self.objects.remove(obj)

    def clear(self):
        self.objects = []
