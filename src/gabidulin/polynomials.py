git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-ZdHODyoR' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-eS3FmUIV' (errno=Operation not permitted)
"""Small linearized-polynomial helpers used by the syndrome decoder."""

from __future__ import annotations

import numpy as np

from .fields import binary_rank, symbols_to_matrix


def independent_roots(coefficients, free_term):
    """Find roots of ``x^[t] + sum(c_i x^[i]) + free_term``.

    For a homogeneous polynomial, returns a linearly independent basis of its
    non-zero roots. For a non-zero free term, returns the first root. Root
    enumeration deliberately mirrors the original MATLAB implementation and is
    intended for small research and educational parameters.
    """
    field = type(coefficients)
    degree = field.degree
    t = coefficients.size
    candidates = field.elements[1:]
    values = candidates ** (2**t) + field(free_term)
    for i, coefficient in enumerate(coefficients):
        values += coefficient * candidates ** (2**i)
    roots = candidates[np.asarray(values == 0)]

    if field(free_term) != 0:
        return roots[:1]
    if roots.size == 0:
        return field([])

    selected = []
    current_rank = 0
    for root in roots:
        trial = field(selected + [root])
        rank = binary_rank(symbols_to_matrix(trial, degree))
        if rank > current_rank:
            selected.append(root)
            current_rank = rank
    return field(selected)
