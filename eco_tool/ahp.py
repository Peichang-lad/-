from __future__ import annotations

from typing import List, Tuple


RI_TABLE = {
    1: 0.0,
    2: 0.0,
    3: 0.58,
    4: 0.90,
    5: 1.12,
    6: 1.24,
    7: 1.32,
    8: 1.41,
    9: 1.45,
    10: 1.49,
}


def _mat_vec_mul(matrix: List[List[float]], vec: List[float]) -> List[float]:
    return [sum(matrix[i][j] * vec[j] for j in range(len(vec))) for i in range(len(matrix))]


def _normalize(vec: List[float]) -> List[float]:
    total = sum(vec)
    if total == 0:
        return [1.0 / len(vec) for _ in vec]
    return [v / total for v in vec]


def compute_ahp_weights(
    matrix: List[List[float]], max_iter: int = 200, tol: float = 1e-8
) -> Tuple[List[float], float]:
    n = len(matrix)
    vec = [1.0 / n for _ in range(n)]

    for _ in range(max_iter):
        next_vec = _normalize(_mat_vec_mul(matrix, vec))
        diff = sum(abs(next_vec[i] - vec[i]) for i in range(n))
        vec = next_vec
        if diff < tol:
            break

    mv = _mat_vec_mul(matrix, vec)
    lambda_max = sum(mv[i] / vec[i] for i in range(n)) / n
    ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ri = RI_TABLE.get(n, 1.49)
    cr = 0.0 if ri == 0 else ci / ri
    return vec, cr
