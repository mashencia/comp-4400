import requests

BACKEND_URL = "http://localhost:8000/chat"
USE_STUB = True  # change to False when Maria's endpoint works

STUBS = {
    "mountain": {
        "theme": "mountain",
        "analogy": "Imagine you're hiking up a mountain. At one exact spot on the trail, picture laying a straight stick on the ground so it just touches the path and points the same way the path is going. That stick shows exactly how steep the trail is right there.",
        "function": "f(x) = x^2",
        "connection": "The mountain trail is the curve f(x) = x^2. The stick is the tangent line. Its tilt is the derivative f'(x) = 2x, so at x = 1 the trail climbs with a steepness of 2.",
        "plot_spec": {"expr": "x**2", "x0": 1.0},
        "math_ok": True,
    },
    "ski": {
        "theme": "ski",
        "analogy": "Imagine you're at the top of a ski hill. For every step you slide forward, you drop 3 steps down. A steep hill drops a lot for each step forward, and a gentle hill drops only a little. That 'drop per step forward' is the slope.",
        "function": "f(x) = 3x",
        "connection": "The hill is the straight line f(x) = 3x. Each step forward (x) changes the height (y) by 3, so the slope is rise over run = 3/1 = 3. It never changes, because the hill is perfectly straight.",
        "plot_spec": {"expr": "3*x", "x0": 1.0},
        "math_ok": True,
    },
    "water": {
        "theme": "water",
        "analogy": "Imagine a water tank filling up. The water level is y and the time is x. dy/dx asks one simple question: 'right now, how fast is the water level rising?' Early on it may rise slowly, and later it may rush up.",
        "function": "y = 0.5x^2",
        "connection": "dy/dx means 'a tiny change in water level (dy) divided by a tiny change in time (dx)'. For y = 0.5x^2, dy/dx = x, so at 2 minutes the water is rising at 2 units per minute.",
        "plot_spec": {"expr": "0.5*x**2", "x0": 2.0},
        "math_ok": True,
    },
    "bakery": {
        "theme": "bakery",
        "analogy": "Imagine a bakery where the oven makes cookies faster and faster. To find the total cookies baked so far, you add up the cookies made in each tiny slice of time, minute after minute. Adding up tiny slices to get a total is what an integral does.",
        "function": "total = integral of 2x dx = x^2",
        "connection": "The rate of baking is 2x cookies per minute. Adding up all the tiny slices from 0 to x minutes gives the total, x^2 cookies. The integral undoes the derivative: the derivative of x^2 is 2x.",
        "plot_spec": {"expr": "2*x", "x0": 3.0, "mode": "area"},
        "math_ok": True,
    },
}


def _pick_story(question: str) -> dict:
    q = question.lower()
    if "integral" in q or "area" in q or "total" in q:
        return STUBS["bakery"]
    if "dy/dx" in q or "dx" in q:
        return STUBS["water"]
    if "slope" in q:
        return STUBS["ski"]
    return STUBS["mountain"]


def ask_backend(question: str, topic: str = "derivatives") -> dict:
    if USE_STUB:
        return _pick_story(question)
    r = requests.post(
        BACKEND_URL,
        json={"question": question, "topic": topic},
        timeout=120,
    )
    r.raise_for_status()
    return r.json()