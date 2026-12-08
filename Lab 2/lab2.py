from math import ceil, sqrt, ulp
from pathlib import Path


def cut(f, a, b, c, d, history, method):
    fc = f(c)
    fd = f(d)
    if fc <= fd:
        left, right = a, d
    else:
        left, right = c, b
    history.append((a, b, c, d, fc, fd, left, right, method))
    return left, right


def grid(f, a, b, nodes, history):
    points = [a]
    best = 0
    for i in range(1, nodes):
        x = a + (b - a) * i / (nodes - 1)
        if i == nodes - 1:
            x = b
        points.append(x)
        if f(x) < f(points[best]):
            best = i

    left = points[max(0, best - 1)]
    right = points[min(nodes - 1, best + 1)]
    history.append((a, b, left, right, f(left), f(right), left, right, "Сетка"))
    return left, right


def dichotomy(f, a, b, eps, budget, history):
    delta = eps / 4
    if eps == 0:
        delta = (b - a) / 10**7

    while b - a > 2 * eps:
        if budget is not None and 2 * (len(history) + 1) > budget - 3:
            return a, b, "бюджет"
        middle = (a + b) / 2
        c = middle - delta
        d = middle + delta
        if not a < c < d < b:
            return a, b, "округление"
        a, b = cut(f, a, b, c, d, history, "Дихотомия")
    return a, b, "длина <= 2ε"


def golden(f, a, b, eps, budget, history):
    q = (sqrt(5) - 1) / 2
    c = b - q * (b - a)
    d = a + q * (b - a)

    while b - a > 2 * eps:
        if budget is not None and len(history) + 2 > budget - 3:
            return a, b, "бюджет"
        if not a < c < d < b:
            return a, b, "округление"
        a, b = cut(f, a, b, c, d, history, "Золотое сечение")
        if b == d:
            d = c
            c = b - q * (b - a)
        else:
            c = d
            d = a + q * (b - a)
    return a, b, "длина <= 2ε"


def fibonacci(f, a, b, eps, budget, history):
    if budget is not None and budget < 5:
        return a, b, "бюджет"

    fib = [0, 1, 1, 2]
    m = 3
    while 1.25 * (b - a) / fib[m] >= 2 * eps:
        if budget is not None and m == budget - 2:
            break
        fib.append(fib[m] + fib[m - 1])
        m += 1

    h = (b - a) / fib[m]
    c = a + (b - a) * fib[m - 2] / fib[m]
    d = a + (b - a) * fib[m - 1] / fib[m]
    middle = (a + b) / 2

    while m > 3 and b - a > 2 * eps:
        if not a < c < d < b:
            return a, b, "округление"
        a, b = cut(f, a, b, c, d, history, "Фибоначчи")
        m -= 1
        if b == d:
            middle = c
            d = c
            c = a + (b - a) * fib[m - 2] / fib[m]
        else:
            middle = d
            c = d
            d = a + (b - a) * fib[m - 1] / fib[m]

    if b - a > 2 * eps:
        c = middle
        d = c + h / 4
        if not a < c < d < b:
            return a, b, "округление"
        a, b = cut(f, a, b, c, d, history, "Фибоначчи, последний шаг")
    if b - a <= 2 * eps:
        return a, b, "длина <= 2ε"
    if budget is not None:
        return a, b, "бюджет"
    return a, b, "округление"


def vertex(f, x, w, v):
    if x == w or x == v or w == v:
        return None
    slope_w = (f(w) - f(x)) / (w - x)
    slope_v = (f(v) - f(x)) / (v - x)
    curvature = (slope_v - slope_w) / (v - w)
    if curvature <= 0:
        return None
    return (x + w) / 2 - slope_w / (2 * curvature)


def brent(f, a, b, eps, history, budget=None):
    q = (3 - sqrt(5)) / 2
    x = w = v = (a + b) / 2
    previous = b - a
    f(x)

    while b - a > 2 * eps:
        if budget is not None and len(history) + 5 > budget:
            return a, b, "бюджет"
        tol = max(eps / 8, 2 * ulp(x))
        u = vertex(f, x, w, v)
        step = "парабола"
        if u is not None:
            if not a + tol < u < b - tol or u in (w, v):
                u = None
            elif not tol <= abs(u - x) < previous / 2:
                u = None
        if u is None:
            step = "золотое сечение"
            if x < (a + b) / 2:
                u = x + q * (b - x)
            else:
                u = x + q * (a - x)
        if not a < u < b or u == x:
            return a, b, "округление"

        previous = abs(u - x)
        c, d = min(x, u), max(x, u)
        a, b = cut(f, a, b, c, d, history, step)
        if f(u) < f(x) or (f(u) == f(x) and u < x):
            v = w
            w = x
            x = u
        elif w == x or f(u) <= f(w):
            v = w
            w = u
        elif v == x or v == w or f(u) <= f(v):
            v = u
    return a, b, "длина <= 2ε"


def search(f, a, b, method, eps=None, budget=None):
    if eps is None and budget is None:
        raise ValueError("Укажи точность или бюджет")
    if eps is not None and eps <= 0:
        raise ValueError("Точность должна быть положительной")
    if budget is not None and budget < 3:
        raise ValueError("Нужно хотя бы 3 вычисления")
    if eps is None:
        eps = 0

    values = {}
    history = []

    def value(x):
        if x not in values:
            values[x] = f(x)
        return values[x]

    nodes = 0
    if method == "Сетка":
        if eps > 0:
            nodes = int((b - a) / eps) + 2
        else:
            nodes = budget - 1
        if budget is not None:
            nodes = min(nodes, budget - 1)
        if nodes + 1 > 100000:
            required = ceil((b - a) / eps) + 1 if eps else nodes
            return {"theoretical": required, "reason": "превышен лимит"}

    value(a)
    value(b)
    reason = "длина <= 2ε"
    if b - a > 2 * eps:
        if method == "Сетка":
            a, b = grid(value, a, b, nodes, history)
            if b - a > 2 * eps:
                reason = "бюджет" if budget is not None else "округление"
        elif method == "Дихотомия":
            a, b, reason = dichotomy(value, a, b, eps, budget, history)
        elif method == "Золотое сечение":
            a, b, reason = golden(value, a, b, eps, budget, history)
        elif method == "Фибоначчи":
            a, b, reason = fibonacci(value, a, b, eps, budget, history)
        elif method == "Брент":
            a, b, reason = brent(value, a, b, eps, history, budget)
        else:
            raise ValueError("Неизвестный метод")

    x = (a + b) / 2
    fx = value(x)
    return {"x": x, "fx": fx, "a": a, "b": b, "calls": len(values),
            "iterations": len(history), "reason": reason, "history": history,
            "probes": values, "nodes": nodes}


def error(x, x_min):
    left, right = x_min
    return max(left - x, x - right, 0)


def experiments(out):
    from lab2_experiments import run_all
    run_all(out, search, error)


if __name__ == "__main__":
    experiments(Path(__file__).parent / "lab2_results")
