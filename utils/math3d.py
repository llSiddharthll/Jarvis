import math

def distance(p1, p2):
    """Calculate Euclidean distance between two 3D points."""
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2 + (p1[2] - p2[2])**2)

def normalize(v):
    """Normalize a vector."""
    norm = math.sqrt(sum(x**2 for x in v))
    if norm == 0:
        return v
    return tuple(x / norm for x in v)

def dot_product(v1, v2):
    """Calculate dot product of two vectors."""
    return sum(x * y for x, y in zip(v1, v2))
