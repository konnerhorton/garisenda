"""Derivative tensors of a plane-strain section field placed in 3D."""

import itertools

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

SectionDerivatives = dict[tuple[int, int], tuple[FloatArray, FloatArray]]
"""(d S, d u_n) / do^a dz^b at each point, keyed by (a, b), for every a + b <= 3."""


def section_tensors(
    derivatives: SectionDerivatives, normal: tuple[float, float]
) -> tuple[FloatArray, FloatArray, FloatArray, FloatArray]:
    """Return the displacement and its first three derivatives in 3D.

    A section field gives settlement S and horizontal movement u_n along the
    tunnel's normal (n_x, n_y) as functions of the offset o and the depth z
    only. With g = (n_x, n_y, 0) the gradient of o and e_z that of z, the
    displacement is u_n g + S e_z, and a component of an order-k derivative
    whose indices include b depth indices is the (k - b, b) derivative of
    (u_n g + S e_z) times g over its other indices. The Hessian and third
    derivative are so symmetric by construction, and every derivative with
    respect to station is zero.

    Parameters
    ----------
    derivatives : dict
        (d S, d u_n) / do^a dz^b, each an array over the points, for every
        a + b <= 3.
    normal : tuple of two floats
        The tunnel's unit normal in plan, (n_x, n_y).

    Returns
    -------
    tuple of four numpy.ndarray
        The displacement, shape (N, 3), its gradient (N, 3, 3), Hessian
        (N, 3, 3, 3) and third derivative (N, 3, 3, 3, 3).
    """
    n_x, n_y = normal
    horizontal = np.array([n_x, n_y, 0.0])
    vertical = np.array([0.0, 0.0, 1.0])
    count = len(derivatives[(0, 0)][0])

    def tensor(order: int) -> FloatArray:
        components = list(itertools.product(range(3), repeat=order))
        flat = np.zeros((count, 3, len(components)))
        for column, component in enumerate(components):
            # g over the indices that aren't depth, in sorted order, so a
            # component and its permutations multiply identically.
            taken = sorted(component)
            b = taken.count(2)
            weight = 1.0
            for index in taken:
                if index != 2:
                    weight *= horizontal[index]
            settlement, along_normal = derivatives[(order - b, b)]
            flat[:, :, column] = (
                along_normal[:, None] * horizontal + settlement[:, None] * vertical
            ) * weight
        shaped: FloatArray = flat.reshape((count, 3, *((3,) * order)))
        return shaped

    return tensor(0), tensor(1), tensor(2), tensor(3)
