import numpy as np
from scripts.geometry import rmsd, kabsch, transform


def test_identical():
    a = np.array([[0., 0., 0.], [1., 2., 3.]])
    assert rmsd(a, a) == 0.0


def test_translation_not_removed_by_rmsd():
    a = np.array([[0., 0., 0.], [1., 0., 0.]])
    b = a + [2., 0., 0.]
    assert np.isclose(rmsd(a, b), 2.0)


def test_kabsch_rotation_and_translation():
    a = np.array([[0., 0., 0.], [1., 0., 0.], [0., 1., 0.], [0., 0., 1.]])
    rot = np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 1.]])
    mobile = a @ rot + [5., 2., -3.]
    fitted_rot, shift = kabsch(mobile, a)
    assert np.allclose(transform(mobile, fitted_rot, shift), a, atol=1e-6)


def test_mismatched():
    try:
        rmsd(np.zeros((3, 3)), np.zeros((2, 3)))
    except ValueError:
        return
    raise AssertionError("Expected ValueError")
