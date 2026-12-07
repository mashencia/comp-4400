import numpy as np
import sympy as sp
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "DejaVu Serif"]

X = sp.symbols("x")

BG = "#102445"
FG = "#F2E8D5"
BLUE = "#A9CCF0"
YELLOW = "#FFF1B8"
GRID = "#2A4577"


def evaluate(expr: str, x0: float):
    """Return (height, slope, area from 0 to x0) for the function."""
    f = sp.sympify(expr)
    value = float(f.subs(X, x0))
    slope = float(sp.diff(f, X).subs(X, x0))
    area = float(sp.integrate(f, (X, 0, x0)))
    return value, slope, area


def plot_function(expr: str, x0: float = 1.0, mode: str = "tangent",
                  show_tangent: bool = True):
    f = sp.sympify(expr)
    fl = sp.lambdify(X, f, "numpy")
    value, slope, _ = evaluate(expr, x0)

    if mode == "area":
        xs = np.linspace(min(0, x0) - 1, max(x0, 0) + 3, 300)
    else:
        xs = np.linspace(x0 - 3, x0 + 3, 300)
    ys = fl(xs) * np.ones_like(xs)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    ax.plot(xs, ys, color=BLUE, linewidth=3, label=f"f(x) = {expr}")

    if mode == "area":
        fx = np.linspace(0, x0, 300)
        ax.fill_between(fx, fl(fx) * np.ones_like(fx), color=BLUE, alpha=0.35,
                        label="area so far")
        ax.axvline(x0, color=YELLOW, linestyle="--", linewidth=1.8)
    else:
        if show_tangent:
            ax.plot(xs, slope * (xs - x0) + value, "--", color=YELLOW,
                    linewidth=2.5, label=f"tangent (slope {slope:.2f})")
        ax.scatter([x0], [value], color=FG, edgecolor=YELLOW, s=110,
                   zorder=5, linewidth=2)

    ax.tick_params(colors=FG)
    for spine in ax.spines.values():
        spine.set_color(GRID)
    ax.grid(True, color=GRID, alpha=0.7)

    leg = ax.legend(frameon=True, facecolor=BG, edgecolor=GRID)
    for text in leg.get_texts():
        text.set_color(FG)
    return fig