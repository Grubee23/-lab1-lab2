from math import log
from pathlib import Path
from statistics import median
from time import perf_counter

from lab1 import count_naive, count_fastpow, count_iter, sparse_points
from lab1 import count_sp_naive, count_sp_fastpow, count_sp_iter
from lab1 import condition, sensitivity
from lab_output import write_table, plot


FULL = ("count_naive", "count_fastpow", "count_iter")
SPARSE = ("count_sp_naive", "count_sp_fastpow", "count_sp_iter")
CHANGES = ("a", "b", "c", "change", "new_a", "new_b", "new_c", "N", "new_N", "S")


def check_answers(out):
    examples = [
        (2, 7, 4, 2),
        (2, 7, 3, 0),
        (3, 11, 1, 3),
        (0, 7, 0, 6),
        (0, 7, 1, 1),
    ]
    rows = []
    for a, b, c, expected in examples:
        first = count_naive(a, b, c)
        second = count_fastpow(a, b, c)
        third = count_iter(a, b, c)
        assert first == second == third == expected
        rows.append((a, b, c, first, second, third))
    write_table(out, "01_checks", ("a", "b", "c") + FULL, rows)


def measure(method, b, repeats=3):
    times = []
    for i in range(repeats):
        start = perf_counter()
        method(2, b, 1)
        times.append(perf_counter() - start)
    return median(times)


def full_time(out):
    sizes = [100, 300, 1000, 3000, 10000]
    naive = []
    fast = []
    iterative = []
    for b in sizes:
        repeats = 3 if b < 3000 else 1
        naive.append(measure(count_naive, b, repeats))
        fast.append(measure(count_fastpow, b))
        iterative.append(measure(count_iter, b))

    rows = zip(sizes, naive, fast, iterative)
    write_table(out, "02_full_time", ("b",) + FULL, rows)
    curves = [
        ("count_naive", sizes, naive),
        ("count_fastpow", sizes, fast),
        ("count_iter", sizes, iterative),
    ]
    plot(out, "02_full_time", "Полный диапазон", "b", "Время, с",
         curves, log_x=True, log_y=True)

    slopes = []
    for times in [naive, fast, iterative]:
        slope = log(times[-1] / times[0]) / log(sizes[-1] / sizes[0])
        slopes.append(round(slope, 2))
    ratio = naive[-1] / iterative[-1]
    estimate = 100 * naive[-1]
    return [
        f"Наклоны (наивный, pow, итеративный): {slopes[0]}, {slopes[1]}, {slopes[2]}.",
        f"При b=10000 наивный метод медленнее итеративного в {ratio:.0f} раз.",
        f"Оценка наивного времени при b=100000: {estimate:.2f} с.",
    ]


def compare_neighbors(out):
    rows = {"a": [], "b": [], "c": []}
    for b in [7, 11, 13, 17]:
        for a in [2, 3, 5]:
            for c in range(b):
                old, kappa, changes = condition((a, b, c), count_iter)
                for name, new_p, new, score in changes:
                    if name != "c-1":
                        row = (a, b, c, name) + new_p + (old, new, score)
                        rows[name[0]].append(row)
    for parameter in rows:
        write_table(out, "03_change_" + parameter, CHANGES, rows[parameter])


def ten_points(out):
    points = [
        (2, 7, 3), (2, 7, 4), (3, 11, 1), (2, 7, 5), (2, 7, 0),
        (3, 13, 9), (5, 13, 2), (5, 17, 1), (2, 17, 8), (3, 17, 0),
    ]
    rows = []
    largest = -1
    for p in points:
        old, kappa, changes = condition(p, count_iter)
        if kappa > largest:
            largest = kappa
            best_point = p
        for name, new_p, new, score in changes:
            if score == kappa:
                rows.append(p + (old, kappa, name) + new_p + (new,))
                break
    columns = ("a", "b", "c", "N", "kappa", "change", "new_a", "new_b", "new_c", "new_N")
    write_table(out, "04_condition", columns, rows)
    return f"Наибольшая κ среди десяти точек: {largest:g} в {best_point}."


def jumps_from_zero(out):
    rows = []
    for c, new_c in [(3, 4), (0, 1), (5, 4)]:
        p = (2, 7, c)
        new_p = (2, 7, new_c)
        old = count_iter(2, 7, c)
        new = count_iter(2, 7, new_c)
        assert old == 0 and new > 0
        score = sensitivity(p, new_p, old, new)
        rows.append(p + new_p + (old, new, "inf", score))
    columns = ("a", "b", "c", "new_a", "new_b", "new_c", "N", "new_N", "strict_S", "S")
    write_table(out, "05_zero_to_positive", columns, rows)


def small_moduli(out):
    frequencies = [0] * 51
    sizes = list(range(2, 51))
    shares = []
    largest = -1
    stable = None
    for b in sizes:
        changed = 0
        for a in range(b):
            for c in range(b):
                p = (a, b, c)
                old, kappa, changes = condition(p, count_iter)
                frequencies[old] += 1
                if kappa > 0:
                    changed += 1
                elif stable is None and len(changes) == 6:
                    stable = p
                    stable_count = old
                if kappa > largest:
                    largest = kappa
                    best_point = p
        shares.append(changed / (b * b))

    write_table(out, "06_distribution", ("N", "points"), enumerate(frequencies))
    write_table(out, "07_change_share", ("b", "share"), zip(sizes, shares))
    plot(out, "06_distribution", "Распределение N при b <= 50", "N", "Число точек",
         [("Число точек", range(51), frequencies)], bars=True)
    plot(out, "07_change_share", "Точки с изменением N", "b", "Доля",
         [("Хотя бы одно возмущение", sizes, shares)])
    return [
        f"Всего точек: {sum(frequencies)}. N=0: {frequencies[0]}. N >= 2: {sum(frequencies[2:])}.",
        f"Наибольшая κ при b <= 50: {largest:g} в {best_point}.",
        f"Устойчивая точка: {stable}, N={stable_count}.",
    ]


def check_sparse(out):
    examples = [
        (1, 12, 1), (0, 1000, 0), (2, 1000, 1),
        (3, 10000, 9), (2, 100000, 1), (99999, 100000, 99999),
    ]
    rows = []
    for a, b, c in examples:
        first = count_sp_naive(a, b, c)
        second = count_sp_fastpow(a, b, c)
        third = count_sp_iter(a, b, c)
        assert first == second == third
        size = len(sparse_points(b))
        rows.append((a, b, c, size, first, second, third))
    write_table(out, "08_sparse_checks", ("a", "b", "c", "size") + SPARSE, rows)


def sparse_times(method, sizes):
    times = []
    previous_size = 0
    for b in sizes:
        if previous_size > 0 and method != count_sp_fastpow:
            estimate = 2 * previous_time * b / previous_size
            if estimate > 60:
                times.append(f"не выполнять, оценка с запасом {estimate:.4g} с")
                continue
        repeats = 3
        if method == count_sp_naive or b >= 10**7:
            repeats = 1
        previous_time = measure(method, b, repeats)
        previous_size = b
        times.append(previous_time)
    return times


def sparse_experiments(out):
    sizes = [10**3, 10**5, 10**7, 10**9, 10**12, 10**15]
    naive = sparse_times(count_sp_naive, sizes)
    fast = sparse_times(count_sp_fastpow, sizes)
    iterative = sparse_times(count_sp_iter, sizes)
    rows = zip(sizes, naive, fast, iterative)
    write_table(out, "09_sparse_time", ("b",) + SPARSE, rows)

    rows = []
    for b in [10**6, 10**9, 10**12]:
        for a in [2, b - 1]:
            p = (a, b, 1)
            old, kappa, changes = condition(p, count_sp_fastpow)
            for name, new_p, new, score in changes:
                rows.append(p + (name,) + new_p + (old, new, score, kappa))
    write_table(out, "10_sparse_condition", CHANGES + ("kappa",), rows)
    assert count_sp_fastpow(1, 10**12, 1) == 500


def experiments():
    out = Path(__file__).parent / "lab1_results"
    check_answers(out)
    summary = full_time(out)
    compare_neighbors(out)
    summary.append(ten_points(out))
    jumps_from_zero(out)
    summary.extend(small_moduli(out))
    check_sparse(out)
    sparse_experiments(out)
    text = "\n".join(summary)
    (out / "00_results.txt").write_text(text + "\n", encoding="utf-8")
    print("Итоги записаны в", out / "00_results.txt")
