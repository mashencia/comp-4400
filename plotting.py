# template plots (hard-coded) for common calc I topics

import numpy as np
import plotly.graph_objects as go
import sympy as sp
import re
from plotly.subplots import make_subplots

X = sp.symbols("x")
ACCENT = "#2a9d8f"   # slider and shaded-area color
CURVE = "#1f77b4"    # color of f(x)
N_FRAMES = 50          # number of slider positions
CLIP = 50              # |y| above this is blanked, so asymptotes don't ruin the axes


# helpers --------------------------------------------------------------------

def _parse(expr_str):
    expr = sp.sympify(expr_str) # turns string exp into symbolic exp
    f = sp.lambdify(X, expr, "numpy") # converts sympy exp into a callable np function
                                      # X = symbol(s) used as function args
                                      # numpy arg makes ops use np implementations (faster)

    def fn(xs): # takes one or more x values
        xs = np.asarray(xs, dtype=float) # converts into a np array of floats
        with np.errstate(all="ignore"): # ignores division by zero/other errors for now
            return np.broadcast_to(f(xs), xs.shape).astype(float) # evaluates f(xs)

    return expr, fn # returns the SymPy exp + np-ready function


def _derivative(expr):
    """np function for derivative of a simpy expr"""
    return _parse(sp.diff(expr, X))[1]


def _curve(fn, x_range, n=600):
    """creates 600 spaced points in x's range"""
    xs = np.linspace(x_range[0], x_range[1], n)
    ys = fn(xs) # corresponding y values, 
    ys = np.where(np.abs(ys) < CLIP, ys, np.nan) # outside range = nan
    return xs, ys


def _y_range(ys, pad=0.15):
    """vertical axis limits"""
    lo, hi = np.nanmin(ys), np.nanmax(ys)
    span = (hi - lo) or 1.0
    return [lo - pad * span, hi + pad * span]


def _area(fn, a, b, n=2000):
    """area under fn from a to b"""
    xs = np.linspace(a, b, n)
    ys = fn(xs)
    return float(np.sum((ys[:-1] + ys[1:]) / 2 * np.diff(xs))) # trapezoidal rule formula, gives approximate area


def _line(x0, y0, slope, x_range):
    """two points on the line through (x0, y0) with the given slope."""
    xs = np.array(x_range, dtype=float) #left/right ends of gthe graph
    return xs, y0 + slope * (xs - x0) 


def _base_figure(xs, ys, title, x_label, y_label, include_zero=False):
    """figure with just the curve and fixed axes"""
    fig = go.Figure()
    fig.add_scatter(x=xs, y=ys, mode="lines", name="f(x)",
                    line=dict(color=CURVE, width=3))
    fig.update_layout(
        title=title,
        xaxis_title=x_label,
        yaxis_title=y_label,
        xaxis_range=[xs[0], xs[-1]],
        yaxis_range=_y_range(np.append(ys, 0) if include_zero else ys),
        template="plotly_white",
        legend=dict(orientation="h", y=1.02, x=0),
        margin=dict(l=40, r=20, t=80, b=40),
    )
    return fig


def _animate(build, values, prefix, fmt="{:.2f}"):
    """
    build(value) gives a normal still figure
    calls it once per slice and then stitches the results into one figure
    this is all done before loading to user view 
    that way user can slide through it or play/pause, more intuitive
    """
    figs = [build(v) for v in values]

    fig = go.Figure(data=figs[0].data, layout=figs[0].layout)
    fig.frames = [
        go.Frame(name=str(i), data=f.data,
                 layout=dict(title=f.layout.title, annotations=f.layout.annotations))
        for i, f in enumerate(figs)
    ]

    instant = dict(duration=0)
    steps = [
        dict(label=fmt.format(v), method="animate",
             args=[[str(i)], dict(mode="immediate", frame=dict(duration=0, redraw=True),
                                  transition=instant)])
        for i, v in enumerate(values)
    ]
    fig.update_layout(
        sliders=[dict(
            steps=steps, len=0.8, x=0.1, y=0, pad=dict(t=40, b=10),
            bgcolor="#dddddd", activebgcolor=ACCENT,
            bordercolor="rgba(0,0,0,0)", tickcolor="rgba(0,0,0,0)", ticklen=0,
            font=dict(size=1, color="rgba(0,0,0,0)"),  # hides the per-step labels
            currentvalue=dict(prefix=prefix, xanchor="center",
                              font=dict(size=18, color=ACCENT)),
        )],
        updatemenus=[dict(
            type="buttons", direction="left", showactive=False,
            x=0, y=0, xanchor="left", yanchor="top", pad=dict(t=40, l=10),
            buttons=[
                dict(label="▶ Play", method="animate",
                     args=[None, dict(frame=dict(duration=60, redraw=True),
                                      fromcurrent=True, transition=instant)]),
                dict(label="⏸ Pause", method="animate",
                     args=[[None], dict(mode="immediate",
                                        frame=dict(duration=0, redraw=False),
                                        transition=instant)]),
            ],
        )],
    )
    return fig



# 1. Tangent line ---------------------------------------------------------------

def tangent_plot(expr_str="x**2", x_range=(-3, 3), x_label="x", y_label="f(x)"):
    """Slider moves the point; the tangent line and its slope follow."""
    expr, f = _parse(expr_str)
    df = _derivative(expr)
    xs, ys = _curve(f, x_range)

    def build(x0):
        y0, slope = float(f(x0)), float(df(x0))
        fig = _base_figure(xs, ys, f"Tangent line at x = {x0:.2f}", x_label, y_label)

        tx, ty = _line(x0, y0, slope, x_range)
        fig.add_scatter(x=tx, y=ty, mode="lines", name=f"tangent (slope = {slope:.2f})",
                        line=dict(color="red", width=2, dash="dash"))
        fig.add_scatter(x=[x0], y=[y0], mode="markers", name="point",
                        marker=dict(size=12, color="black"))
        fig.add_annotation(x=x0, y=y0, text=f"slope = {slope:.2f}", showarrow=True,
                           arrowhead=2, ax=50, ay=-50, font=dict(color="red", size=14))
        return fig

    return _animate(build, np.linspace(*x_range, N_FRAMES), "x₀ = ")


# 2. Secant line -> tangent line (limit definition of the derivative) ------------------------

def secant_plot(expr_str="x**2", x0=1.0, h_max=2.0, h_min=0.01,
                x_range=(-3, 3), x_label="x", y_label="f(x)"):
    """Slider shrinks h from big (left) to tiny (right); the secant becomes the tangent."""
    expr, f = _parse(expr_str)
    df = _derivative(expr)
    xs, ys = _curve(f, x_range)
    y0, true_slope = float(f(x0)), float(df(x0))

    def build(h):
        x1 = x0 + h
        y1 = float(f(x1))
        slope = (y1 - y0) / h
        fig = _base_figure(xs, ys, f"Secant line, h = {h:.3f}", x_label, y_label)

        # faint reference tangent, so you can see the secant approach it
        tx, ty = _line(x0, y0, true_slope, x_range)
        fig.add_scatter(x=tx, y=ty, mode="lines", name=f"tangent (slope = {true_slope:.3f})",
                        line=dict(color="rgba(255,0,0,0.35)", width=2, dash="dot"))

        sx, sy = _line(x0, y0, slope, x_range)
        fig.add_scatter(x=sx, y=sy, mode="lines", name=f"secant (slope = {slope:.3f})",
                        line=dict(color="green", width=3))
        fig.add_scatter(x=[x0, x1], y=[y0, y1], mode="markers", name="two points",
                        marker=dict(size=11, color=["black", "orange"]))

        # rise / run triangle
        fig.add_scatter(x=[x0, x1, x1], y=[y0, y0, y1], mode="lines", showlegend=False,
                        line=dict(color="gray", width=1, dash="dot"))
        fig.add_annotation(x=(x0 + x1) / 2, y=y0, text=f"run = {h:.3f}",
                           showarrow=False, yshift=-14, font=dict(size=11))
        fig.add_annotation(x=x1, y=(y0 + y1) / 2, text=f"rise = {y1 - y0:.3f}",
                           showarrow=False, xshift=45, font=dict(size=11))
        return fig

    hs = np.geomspace(h_max, h_min, N_FRAMES)   # geometric steps show the convergence better
    return _animate(build, hs, "h = ", fmt="{:.3f}")


# 3. f(x) and f'(x) side by side -----------------------------------------

def derivative_plot(expr_str="x**2", x_range=(-3, 3), x_label="x", y_label="f(x)"):
    """Top: f with its tangent. Bottom: f'. The bottom marker height = the top slope."""
    expr, f = _parse(expr_str)
    df = _derivative(expr)
    xs, ys = _curve(f, x_range)
    _, dys = _curve(df, x_range)

    def build(x0):
        y0, slope = float(f(x0)), float(df(x0))
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1)

        # top: f(x), tangent, point
        fig.add_scatter(x=xs, y=ys, mode="lines", line=dict(color=CURVE, width=3),
                        row=1, col=1)
        tx, ty = _line(x0, y0, slope, x_range)
        fig.add_scatter(x=tx, y=ty, mode="lines", line=dict(color="red", width=2, dash="dash"),
                        row=1, col=1)
        fig.add_scatter(x=[x0], y=[y0], mode="markers", marker=dict(size=12, color="black"),
                        row=1, col=1)

        # bottom: f'(x) and a marker at the current slope
        fig.add_scatter(x=xs, y=dys, mode="lines", line=dict(color="orange", width=3),
                        row=2, col=1)
        fig.add_scatter(x=[x0], y=[slope], mode="markers", marker=dict(size=12, color="red"),
                        row=2, col=1)

        fig.update_xaxes(range=list(x_range))
        fig.update_xaxes(title_text=x_label, row=2, col=1)
        fig.update_yaxes(range=_y_range(ys), title_text=y_label, row=1, col=1)
        fig.update_yaxes(range=_y_range(dys), title_text="f′(x)  (slope of f)", row=2, col=1)
        fig.update_layout(
            title=f"At x = {x0:.2f}, the slope of f is {slope:.2f}, so f′({x0:.2f}) = {slope:.2f}",
            template="plotly_white", showlegend=False, height=600,
            margin=dict(l=40, r=20, t=80, b=40),
        )
        return fig

    return _animate(build, np.linspace(*x_range, N_FRAMES), "x₀ = ")


# 4. Area under a curve -------------------------------------------------

def area_plot(expr_str="x**2", a=0.0, b=2.0, x_label="x", y_label="f(x)",
              area_label="area"):
    """Slider sweeps the upper limit from a to b; the shaded area grows."""
    _, f = _parse(expr_str)
    pad = 0.3 * (b - a)
    xs, ys = _curve(f, (a - pad, b + pad))

    def build(upper):
        fig = _base_figure(xs, ys, f"{area_label.capitalize()} under the curve from {a:g} to {upper:.2f}",
                           x_label, y_label, include_zero=True)
        fx = np.linspace(a, upper, 200)
        fig.add_scatter(x=fx, y=f(fx), mode="lines", fill="tozeroy", name=area_label,
                        line=dict(width=0), fillcolor="rgba(42,157,143,0.4)")
        fig.add_annotation(xref="paper", yref="paper", x=0.02, y=0.95, showarrow=False,
                           text=f"{area_label} ≈ {_area(f, a, upper):.3f}",
                           font=dict(size=18, color=ACCENT))
        return fig

    return _animate(build, np.linspace(a, b, N_FRAMES), "upper limit = ")


# 5. Riemann sums --------------------------------------------------------

def riemann_plot(expr_str="x**2", a=0.0, b=2.0, method="left", max_n=30,
                 x_label="x", y_label="f(x)", area_label="area"):
    """Slider adds rectangles (n = 1..max_n). The sum approaches the true area."""
    _, f = _parse(expr_str)
    pad = 0.3 * (b - a)
    xs, ys = _curve(f, (a - pad, b + pad))
    true_area = _area(f, a, b)
    where = {"left": 0, "midpoint": 0.5, "right": 1}[method]  # where in each slice we measure height

    def build(n):
        dx = (b - a) / n
        left_edges = a + dx * np.arange(n)
        heights = f(left_edges + where * dx)
        total = float(np.sum(heights * dx))

        fig = _base_figure(xs, ys, f"{method.capitalize()} Riemann sum with n = {n} rectangles",
                           x_label, y_label, include_zero=True)
        fig.add_bar(x=left_edges, y=heights, width=dx, offset=0, name="rectangles",
                    marker=dict(color="rgba(42,157,143,0.45)", line=dict(color=ACCENT, width=1)))
        fig.add_annotation(xref="paper", yref="paper", x=0.02, y=0.95, showarrow=False,
                           text=f"sum = {total:.3f}  |  true {area_label} = {true_area:.3f}",
                           font=dict(size=16, color=ACCENT))
        return fig

    return _animate(build, list(range(1, max_n + 1)), "rectangles n = ", fmt="{}")


# matching a question to a plot (hard-coded keyword lookup)

# order matters here so it goes from specific -> broad
PLOTS = [
    ("riemann",    ["riemann", "rectangle"],                           riemann_plot),
    ("area",       ["integral", "area under", "antiderivative"],       area_plot),
    ("secant",     ["secant", "limit", "instantaneous", "rate of change"], secant_plot),
    ("tangent",    ["tangent", "slope", "dy/dx"],                      tangent_plot),
    ("derivative", ["derivative"],                                     derivative_plot),
]


# LLM picks from these. plot name -> function
MAKERS = {name: make_plot for name, _, make_plot in PLOTS}

# matches the tag the LLM adds at the end of its reply, e.g. [PLOT:tangent]
PLOT_TAG = re.compile(r"\[\s*PLOT\s*:\s*([^\]]*?)\s*\]", re.IGNORECASE)


def split_plot_tag(reply):
    """pull the [PLOT:name] tag out of the LLM's reply"""
    match = PLOT_TAG.search(reply)
    name = match.group(1).lower() if match else None
    return PLOT_TAG.sub("", reply).strip(), name


def choose_plot(user_text, llm_choice=None):
    """return (plot name, "ai" or "keywords"), or (None, None) if nothing fits.
    the LLM's pick wins if it's on the menu. anything else (no tag, "none",
    a made-up name) falls back to the keyword lookup."""
    if llm_choice in MAKERS:
        return llm_choice, "ai"
    text = user_text.lower()
    for name, keywords, _ in PLOTS:
        if any(k in text for k in keywords):
            return name, "keywords"
    return None, None


def pick_plot(user_text, expr_str="x**2", llm_choice=None, **kwargs):
    """return (plot name, figure), or (None, None)."""
    name, _ = choose_plot(user_text, llm_choice)
    if name is None:
        return None, None
    return name, MAKERS[name](expr_str, **kwargs)