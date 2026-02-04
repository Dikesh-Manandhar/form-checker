# app/exercises/base.py
class ExerciseBase:
    def __init__(self, name):
        self.name = name
        self.count = 0
        self.dir = 0

    def update(self, *args, **kwargs):
        raise NotImplementedError("Implement update() in subclass")

    def reset(self):
        self.count = 0
        self.dir = 0
