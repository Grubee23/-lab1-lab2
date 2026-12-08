import csv


def write_table(folder, name, columns, rows):
    folder.mkdir(exist_ok=True)
    with (folder / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(columns)
        writer.writerows(rows)


def plot(folder, name, title, x_label, y_label, series, log_x=False, log_y=False, bars=False):
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    for label, xs, ys in series:
        if bars:
            ax.bar(xs, ys, label=label)
        else:
            ax.plot(xs, ys, ".-", label=label)
    if log_x:
        ax.set_xscale("log")
    if log_y:
        ax.set_yscale("log")
    ax.set(title=title, xlabel=x_label, ylabel=y_label)
    ax.grid(alpha=0.3)
    if len(series) > 1:
        ax.legend()
    fig.savefig(folder / (name + ".png"), dpi=130)
    plt.close(fig)
