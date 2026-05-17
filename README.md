# Particle Swarm Simulator (Python)

Two independent Lorenz implementations in Python:

- **A (Flask mode):** Python computes Lorenz particles server-side; browser JS only renders points.
- **B (Native mode):** Python computes and renders via `pygame` with no browser/JS.

Both are wired as separate functions in `app.py`.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run Mode A (Flask + API + Canvas renderer)

```bash
python app.py --mode a
```

Then open [http://127.0.0.1:5000](http://127.0.0.1:5000).

Entrypoint function: `run_mode_a_flask()` in `app.py`.

## Run Mode B (Native pygame, zero JS)

```bash
python app.py --mode b
```

Controls in native mode:

- `R` to reset particles
- `Up` / `Down` arrows to adjust speed
- `Esc` or close window to quit

Entrypoint function: `run_mode_b_native()` in `app.py`.

## Architecture Notes

- Shared simulation logic lives in `lorenz_modes.py` (`LorenzParticleSystem`).
- Mode A uses API endpoints:
  - `POST /api/lorenz/frame`
  - `POST /api/lorenz/reset`
- Mode B bypasses Flask entirely and runs its own render loop.

## Customize

- Adjust Lorenz math/projection in `lorenz_modes.py`.
- Modify Flask UI in `templates/index.html`, `static/styles.css`, and `static/main.js`.
- Extend native visualization in `run_native_lorenz_pygame()` in `lorenz_modes.py`.
