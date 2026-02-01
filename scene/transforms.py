import numpy as np

def translate(point, vector):
    return [p + v for p, v in zip(point, vector)]

def scale(point, factor):
    return [p * factor for p in point]
