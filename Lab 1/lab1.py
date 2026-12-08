def slow_pow(a, y, b):
    value = 1
    for i in range(y):
        value = value * a % b
    return value


def count_naive(a, b, c):
    total = 0
    for y in range(b):
        if slow_pow(a, y, b) == c:
            total += 1
    return total


def count_fastpow(a, b, c):
    total = 0
    for y in range(b):
        if pow(a, y, b) == c:
            total += 1
    return total


def count_iter(a, b, c):
    value = 1
    total = 0
    for y in range(b):
        if value == c:
            total += 1
        value = value * a % b
    return total


def sparse_points(b):
    points = set()
    for i in range(500):
        y = i * (b - 1) // 499
        points.add(y)
    return points


def count_sp_naive(a, b, c):
    total = 0
    for y in sparse_points(b):
        if slow_pow(a, y, b) == c:
            total += 1
    return total


def count_sp_fastpow(a, b, c):
    total = 0
    for y in sparse_points(b):
        if pow(a, y, b) == c:
            total += 1
    return total


def count_sp_iter(a, b, c):
    points = sparse_points(b)
    value = 1
    total = 0
    for y in range(b):
        if y in points and value == c:
            total += 1
        value = value * a % b
    return total


def neighbors(a, b, c):
    points = []
    for step, label in [(-1, "-1"), (1, "+1")]:
        points.append(("a" + label, ((a + step) % b, b, c)))
        points.append(("c" + label, (a, b, (c + step) % b)))
        new_b = b + step
        if new_b >= 2:
            points.append(("b" + label, (a % new_b, new_b, c % new_b)))
    return points


def sensitivity(p, new_p, old, new):
    a, b, c = p
    new_a, new_b, new_c = new_p
    change_a = abs(new_a - a) / max(a, 1)
    change_b = abs(new_b - b) / b
    change_c = abs(new_c - c) / max(c, 1)
    change_input = max(change_a, change_b, change_c)
    if change_input == 0:
        return 0
    change_output = abs(new - old) / max(old, 1)
    return change_output / change_input


def condition(p, count):
    a, b, c = p
    old = count(a, b, c)
    kappa = 0
    changes = []
    for name, new_p in neighbors(a, b, c):
        new_a, new_b, new_c = new_p
        new = count(new_a, new_b, new_c)
        score = sensitivity(p, new_p, old, new)
        kappa = max(kappa, score)
        changes.append((name, new_p, new, score))
    return old, kappa, changes


if __name__ == "__main__":
    from lab1_experiments import experiments

    experiments()
