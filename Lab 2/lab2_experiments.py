from lab_output import plot, write_table


def run_all(out, search, error):
    c, r = 0.37, 0.4
    functions = {
        "f1": (lambda x: x, (-2, -2), -2),
        "f2": (lambda x: -x, (2, 2), -2),
        "f3": (lambda x: (x - c)**2, (c, c), 0),
        "f4": (lambda x: abs(x - c), (c, c), 0),
        "f5": (lambda x: (x - c)**4, (c, c), 0),
        "f6": (lambda x: max(abs(x - c) - r, 0)**2, (c - r, c + r), 0),
        "f0": (lambda x: 1, (-2, 2), 1),
        "граница": (lambda x: (x - 2)**2, (2, 2), 0),
    }
    methods = ["Сетка", "Дихотомия", "Золотое сечение", "Фибоначчи"]
    columns = ("function", "method", "eps", "budget", "Nf", "length", "x", "fx", "Ex",
               "Ef", "iterations", "reason", "grid_nodes_required", "a", "b")
    history_columns = ("function", "method", "eps", "budget", "iteration", "a", "b", "c", "d",
                       "fc", "fd", "new_a", "new_b", "step")
    histories = []

    def run(name, method, eps=None, budget=None, a=-2, b=2):
        f, x_min, f_min = functions[name]
        result = search(f, a, b, method, eps, budget)
        if result["reason"] == "превышен лимит":
            row = (name, method, eps, budget, "", "", "", "", "", "", "",
                   result["reason"], result["theoretical"], "", "")
            return row, result
        x = result["x"]
        left, right = result["a"], result["b"]
        row = (name, method, eps, budget, result["calls"], right - left, x, result["fx"],
               error(x, x_min), result["fx"] - f_min, result["iterations"], result["reason"],
               "", left, right)
        nodes = result["nodes"]
        spacing = (b - a) / (nodes - 1) if nodes else ""
        for i, step in enumerate(result["history"], 1):
            histories.append((name, method, eps, budget, i, *step, nodes or "", spacing))
        return row, result

    eps_values = [10**-2, 10**-4, 10**-6]
    precision = []
    for name in ("f1", "f2", "f3", "f4", "f5", "f6"):
        for method in methods:
            for eps in eps_values:
                row, result = run(name, method, eps)
                precision.append(row)

    edges = []
    for name in ("f0", "граница"):
        for method in methods:
            row, result = run(name, method, 0.0001)
            edges.append(row)

    budgets = []
    for name in ("f3", "f6"):
        for method in methods:
            for budget in (10, 20, 40):
                row, result = run(name, method, budget=budget)
                budgets.append(row)
    write_table(out, "01_precision", columns, precision)
    write_table(out, "02_edge_cases", columns, edges)
    write_table(out, "03_budget", columns, budgets)

    lengths = []
    ratios = []
    for method in methods[1:]:
        result = search(functions["f3"][0], -2, 2, method, 10**-4)
        sizes = [4]
        factors = []
        for step in result["history"]:
            size = step[7] - step[6]
            factors.append(size / sizes[-1])
            sizes.append(size)
        lengths.append((method, range(len(sizes)), sizes))
        ratios.append((method, range(len(factors)), factors))
    plot(out, "04_lengths", "Длина интервала для f3", "Итерация", "Lₖ", lengths, log_y=True)
    plot(out, "05_ratios", "Отношение соседних длин для f3", "Итерация", "Lₖ₊₁ / Lₖ", ratios)

    for name in ("f1", "f2", "f3", "f4", "f5", "f6"):
        series = []
        for method in methods:
            points = [(row[2], row[4]) for row in precision if row[0] == name
                      and row[1] == method and row[4] != ""]
            series.append((method, *zip(*points)))
        plot(out, "06_calls_" + name, f"Точность и число вызовов для {name}", "εₓ",
             "Nf", series, log_x=True, log_y=True)
    for name in ("f3", "f6"):
        for i, tag, label in [(5, "length", "Длина интервала"), (8, "Ex", "Ошибка Ex"),
                              (9, "Ef", "Ошибка Ef")]:
            series = []
            for method in methods:
                points = [(row[4], row[i]) for row in budgets if row[0] == name and row[1] == method]
                series.append((method, *zip(*points)))
            plot(out, f"07_{tag}_{name}", f"{label} и затраты для {name}", "Nf", label,
                 series, log_y=i == 5)

    def g(x):
        return min((x - 1.2)**2, (x + 0.8)**2 + 0.15)

    non_unimodal = []
    first_losses = []
    for name, a in [("g[-2,2]", -2), ("g[0.5,2]", 0.5)]:
        functions[name] = (g, (1.2, 1.2), 0)
        for method in methods:
            row, result = run(name, method, 10**-4, a=a)
            non_unimodal.append(row)
            if method == "Сетка":
                continue
            for i, step in enumerate(result["history"], 1):
                if not step[6] <= 1.2 <= step[7]:
                    first_losses.append((name, method, i, *step))
                    break
        xs = [a + (2 - a) * i / 500 for i in range(501)]
        plot(out, "08_g_" + str(a), name, "x", "g(x)", [("g", xs, [g(x) for x in xs])])
    write_table(out, "08_non_unimodal", columns, non_unimodal)
    write_table(out, "09_first_losses", ("function", "method", "iteration", *history_columns[5:]),
                first_losses)

    scaling = []
    comparisons = []
    for name in ("f3", "f5"):
        f, x_min, f_min = functions[name]
        baseline = search(f, -2, 2, "Золотое сечение", 10**-6)
        for scale in (10**-12, 1, 10**12):
            for offset in (0, 10**16):
                result = search(lambda x: scale * f(x) + offset, -2, 2,
                                "Золотое сечение", 10**-6)
                x = result["x"]
                first_change = ""
                for i, step in enumerate(result["history"], 1):
                    a, b, left, right, fl, fr, *rest = step
                    orig_l, orig_r = f(left), f(right)
                    original = (orig_l > orig_r) - (orig_l < orig_r)
                    shifted = (fl > fr) - (fl < fr)
                    if original != shifted:
                        if first_change == "":
                            first_change = i
                        comparisons.append((name, scale, offset, i, a, b, left, right,
                                            orig_l, orig_r, fl, fr, original, shifted))
                    histories.append((f"{name} A={scale} B={offset}", "Золотое сечение",
                                      10**-6, None, i, *step, "", ""))
                scaling.append((name, scale, offset, x, result["a"], result["b"], result["calls"],
                                error(x, x_min), f(x) - f_min,
                                result["fx"] - (scale * f_min + offset), x - baseline["x"],
                                first_change, result["reason"]))
    write_table(out, "10_scaling", ("function", "A", "B", "x", "a", "b", "Nf", "Ex", "Ef",
                                     "scaled_Ef", "dx_from_baseline", "first_change", "reason"), scaling)
    write_table(out, "11_changed_comparisons", ("function", "A", "B", "iteration", "a", "b",
                                                "c", "d", "f(c)", "f(d)", "scaled_f(c)",
                                                "scaled_f(d)", "original_order", "scaled_order"), comparisons)
    brent_rows = []
    for name in ("f3", "f4", "f5"):
        for eps in (0.0001, 0.000001):
            for method in ("Золотое сечение", "Брент"):
                row, result = run(name, method, eps)
                brent_rows.append(row)
    write_table(out, "12_brent", columns, brent_rows)
    write_table(out, "13_histories", (*history_columns, "grid_nodes", "grid_step"), histories)
    print(f"Таблицы и графики сохранены в {out}")
