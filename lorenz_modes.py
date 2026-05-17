from __future__ import annotations

import math
import random
import threading
import time
from dataclasses import dataclass
from typing import Any


@dataclass
class LorenzParams:
    sigma: float = 10.0
    rho: float = 28.0
    beta: float = 8.0 / 3.0


class LorenzParticleSystem:
    """Reusable Lorenz particle system for both web and native modes."""

    def __init__(self, count: int = 900, params: LorenzParams | None = None) -> None:
        self.params = params or LorenzParams()
        self.particles: list[dict[str, float]] = []
        self.count = 0
        self.reset(count=count)

    def reset(self, count: int | None = None) -> None:
        if count is not None:
            self.count = max(50, int(count))
        self.particles = []
        for _ in range(self.count):
            self.particles.append(
                {
                    "x": random.uniform(-18.0, 18.0),
                    "y": random.uniform(-24.0, 24.0),
                    "z": random.uniform(5.0, 45.0),
                    "size": random.uniform(0.8, 2.2),
                    "hue_offset": random.uniform(-16.0, 16.0),
                }
            )

    def configure(self, *, sigma: float, rho: float, beta: float, count: int) -> None:
        self.params = LorenzParams(sigma=float(sigma), rho=float(rho), beta=float(beta))
        if count != self.count:
            self.reset(count=count)

    def step(self, dt: float, speed: float) -> None:
        step_dt = max(0.0001, min(0.02, dt)) * max(0.1, speed)
        sigma = self.params.sigma
        rho = self.params.rho
        beta = self.params.beta
        for particle in self.particles:
            x = particle["x"]
            y = particle["y"]
            z = particle["z"]
            dx = sigma * (y - x)
            dy = x * (rho - z) - y
            dz = x * y - beta * z
            particle["x"] = x + dx * step_dt
            particle["y"] = y + dy * step_dt
            particle["z"] = z + dz * step_dt

    def projected_points(self, width: int, height: int, phase: float) -> list[list[float]]:
        spread = min(width, height) / 38.0
        angle_y = phase * 0.28
        cos_y = math.cos(angle_y)
        sin_y = math.sin(angle_y)
        camera = 230.0
        points: list[list[float]] = []
        for particle in self.particles:
            x = particle["x"]
            y = particle["y"]
            z = particle["z"]
            rx = x * cos_y - z * sin_y
            rz = x * sin_y + z * cos_y
            depth_scale = 9.0 + rz * 0.26
            perspective = camera / (camera + depth_scale)
            px = width * 0.5 + rx * perspective * spread
            py = height * 0.5 + y * perspective * spread * 0.7
            size = max(0.4, particle["size"] * perspective * 1.8)
            hue = 190.0 + ((z + 32.0) * 2.2 + particle["hue_offset"]) % 70.0
            alpha = 0.85
            points.append([px, py, size, hue, alpha])
        return points


def run_flask_lorenz_server(host: str = "127.0.0.1", port: int = 5000, debug: bool = True) -> None:
    """
    Mode A:
    Python computes Lorenz particles server-side; browser JS only renders points.
    """
    from flask import Flask, jsonify, render_template, request

    app = Flask(__name__, template_folder="templates", static_folder="static")
    simulator = LorenzParticleSystem()
    lock = threading.Lock()
    last_time = time.perf_counter()

    @app.get("/")
    def index() -> str:
        return render_template("index.html")

    @app.post("/api/lorenz/frame")
    def lorenz_frame() -> Any:
        nonlocal last_time
        payload = request.get_json(silent=True) or {}
        width = max(64, int(payload.get("width", 1280)))
        height = max(64, int(payload.get("height", 720)))
        phase = float(payload.get("phase", 0.0))

        settings = payload.get("settings", {})
        count = int(settings.get("count", simulator.count))
        speed = float(settings.get("speed", 1.0))
        sigma = float(settings.get("sigma", simulator.params.sigma))
        rho = float(settings.get("rho", simulator.params.rho))
        beta = float(settings.get("beta", simulator.params.beta))

        now = time.perf_counter()
        dt = now - last_time
        last_time = now

        with lock:
            simulator.configure(sigma=sigma, rho=rho, beta=beta, count=count)
            simulator.step(dt=dt, speed=speed)
            points = simulator.projected_points(width=width, height=height, phase=phase)

        return jsonify({"points": points})

    @app.post("/api/lorenz/reset")
    def lorenz_reset() -> Any:
        payload = request.get_json(silent=True) or {}
        count = int(payload.get("count", simulator.count))
        with lock:
            simulator.reset(count=count)
        return jsonify({"ok": True, "count": simulator.count})

    app.run(host=host, port=port, debug=debug)


def run_native_lorenz_pygame(width: int = 1280, height: int = 720) -> None:
    """
    Mode B:
    Fully native Python Lorenz renderer with pygame (no browser/JS).
    """
    try:
        import pygame
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "pygame is required for native mode. Install it with: pip install pygame"
        ) from exc

    pygame.init()
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Lorenz Attractor - Native Python Mode")
    clock = pygame.time.Clock()

    simulator = LorenzParticleSystem(count=900, params=LorenzParams(10.0, 28.0, 8.0 / 3.0))
    trail_alpha = 20  # 0-255; lower means longer trails.
    speed = 1.0
    phase = 0.0
    running = True

    fade_surface = pygame.Surface((width, height))
    fade_surface.set_alpha(trail_alpha)
    fade_surface.fill((1, 1, 5))

    while running:
        dt = clock.tick(60) / 1000.0
        phase += dt
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    simulator.reset()
                elif event.key == pygame.K_UP:
                    speed = min(3.0, speed + 0.1)
                elif event.key == pygame.K_DOWN:
                    speed = max(0.2, speed - 0.1)

        simulator.step(dt=dt, speed=speed)
        points = simulator.projected_points(width=width, height=height, phase=phase)

        screen.blit(fade_surface, (0, 0))
        for px, py, radius, hue, alpha in points:
            sat = 0.95
            light = 0.62
            color = _hsl_to_rgb(hue / 360.0, sat, light, alpha)
            pygame.draw.circle(screen, color, (int(px), int(py)), max(1, int(radius)))

        pygame.display.flip()

    pygame.quit()


def _hsl_to_rgb(h: float, s: float, l: float, alpha: float) -> tuple[int, int, int]:
    r, g, b = _hls_to_rgb(h, l, s)
    blend = max(0.2, min(1.0, alpha))
    return (int(r * 255 * blend), int(g * 255 * blend), int(b * 255 * blend))


def _hls_to_rgb(h: float, l: float, s: float) -> tuple[float, float, float]:
    if s == 0.0:
        return (l, l, l)
    q = l * (1 + s) if l < 0.5 else l + s - l * s
    p = 2 * l - q
    return (
        _hue_to_rgb(p, q, h + 1 / 3),
        _hue_to_rgb(p, q, h),
        _hue_to_rgb(p, q, h - 1 / 3),
    )


def _hue_to_rgb(p: float, q: float, t: float) -> float:
    if t < 0:
        t += 1
    if t > 1:
        t -= 1
    if t < 1 / 6:
        return p + (q - p) * 6 * t
    if t < 1 / 2:
        return q
    if t < 2 / 3:
        return p + (q - p) * (2 / 3 - t) * 6
    return p
