"""Reference-frame RMSD and Kabsch fitting for *matched* coordinates only."""
import numpy as np


def rmsd(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.shape != b.shape or a.ndim != 2 or a.shape[1] != 3 or len(a) == 0:
        raise ValueError("Need matching nonempty Nx3 arrays")
    return float(np.sqrt(np.mean(np.sum((a - b) ** 2, axis=1))))


def kabsch(mobile, reference):
    mobile, reference = np.asarray(mobile, float), np.asarray(reference, float)
    if mobile.shape != reference.shape or mobile.ndim != 2 or mobile.shape[1] != 3 or len(mobile) < 3:
        raise ValueError("Need matching Nx3 coordinates with at least three points")
    mc, rc = mobile.mean(axis=0), reference.mean(axis=0)
    u, singular, vt = np.linalg.svd((mobile - mc).T @ (reference - rc))
    correction = np.eye(3)
    correction[-1, -1] = 1.0 if np.linalg.det(u @ vt) >= 0 else -1.0
    rotation = u @ correction @ vt
    translation = rc - mc @ rotation
    return rotation, translation


def transform(coords, rotation, translation):
    return np.asarray(coords, float) @ rotation + translation
