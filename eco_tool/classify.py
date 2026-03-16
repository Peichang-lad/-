from __future__ import annotations

from typing import List


def equal_interval_breaks(values: List[float], classes: int = 5) -> List[float]:
    if not values:
        return []
    vmin = min(values)
    vmax = max(values)
    step = (vmax - vmin) / classes
    return [vmin + step * i for i in range(1, classes + 1)]


def jenks_breaks(values: List[float], classes: int = 5) -> List[float]:
    if not values:
        return []
    values = sorted(values)
    n = len(values)
    if classes >= n:
        return values

    lower_class_limits = [[0] * (classes + 1) for _ in range(n + 1)]
    variance_combinations = [[0.0] * (classes + 1) for _ in range(n + 1)]

    for i in range(1, classes + 1):
        lower_class_limits[1][i] = 1
        variance_combinations[1][i] = 0.0
        for j in range(2, n + 1):
            variance_combinations[j][i] = float("inf")

    for l in range(2, n + 1):
        s1 = s2 = w = 0.0
        for m in range(1, l + 1):
            i3 = l - m + 1
            val = values[i3 - 1]
            s2 += val * val
            s1 += val
            w += 1
            variance = s2 - (s1 * s1) / w
            if i3 != 1:
                for j in range(2, classes + 1):
                    if variance_combinations[l][j] >= variance + variance_combinations[i3 - 1][j - 1]:
                        lower_class_limits[l][j] = i3
                        variance_combinations[l][j] = variance + variance_combinations[i3 - 1][j - 1]
        lower_class_limits[l][1] = 1
        variance_combinations[l][1] = variance

    breaks = [0.0] * (classes + 1)
    breaks[classes] = values[-1]
    count = classes
    k = n
    while count > 1:
        idx = int(lower_class_limits[k][count] - 2)
        breaks[count - 1] = values[idx]
        k = int(lower_class_limits[k][count] - 1)
        count -= 1
    breaks[0] = values[0]
    return breaks[1:]
