"""Test doubles shared by the tests.

On ``pythonpath`` (pyproject.toml), so a test imports it as ``doubles``.
"""

import garisenda as gs
from garisenda._inputs import record

LINEAR_DOUBLE_NAME = "test double: i = k (z0 - z)"


def linear_width_double(k):
    """A trough width i = k (z0 - z), for tests only: no source gives it.

    The tests that check assessments against hand values worked on a width
    linear in depth with (c0, c1) = (0, k) keep them on this double. They check
    the assessments, not the width; garisenda's own width methods are tested
    against their sources.
    """
    k, k_record = record(
        "trough_width_parameter",
        k,
        kind="design judgment",
        unit="dimensionless",
        plain_number="read as SI",
    )
    k = float(k)
    return gs.sources.TroughWidth(
        name=LINEAR_DOUBLE_NAME,
        resolve=lambda axis_depth, diameter: (0.0, k),
        depth_volume_ratio=1.0,
        range_flags=(),
        crown_limit_by_garisenda=True,
        inputs=(k_record,),
        equations=("i(z) = k (z0 - z)",),
        source="A test double.",
        assumptions=(),
    )
