const canvas = document.getElementById("scene");
const context = canvas.getContext("2d");
const description = document.getElementById("description");

const controls = {
  example: document.getElementById("example"),
  count: document.getElementById("count"),
  speed: document.getElementById("speed"),
  trail: document.getElementById("trail"),
  sigma: document.getElementById("sigma"),
  rho: document.getElementById("rho"),
  beta: document.getElementById("beta"),
  reset: document.getElementById("reset"),
};

let width = 0;
let height = 0;
let currentPoints = [];
let frameRequestInFlight = false;
let phase = 0;

function resizeCanvas() {
  width = window.innerWidth;
  height = window.innerHeight;
  const ratio = window.devicePixelRatio || 1;
  canvas.width = Math.floor(width * ratio);
  canvas.height = Math.floor(height * ratio);
  canvas.style.width = `${width}px`;
  canvas.style.height = `${height}px`;
  context.setTransform(ratio, 0, 0, ratio, 0, 0);
}

description.textContent = "Lorenz attractor computed in Python, rendered in canvas.";

function currentUiValues() {
  return {
    count: Number(controls.count.value),
    speed: Number(controls.speed.value),
    trail: Number(controls.trail.value),
    sigma: Number(controls.sigma.value),
    rho: Number(controls.rho.value),
    beta: Number(controls.beta.value),
  };
}

async function requestFrame() {
  if (frameRequestInFlight) {
    return;
  }
  frameRequestInFlight = true;
  try {
    const response = await fetch("/api/lorenz/frame", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        width,
        height,
        phase,
        settings: currentUiValues(),
      }),
    });
    if (!response.ok) {
      return;
    }
    const payload = await response.json();
    if (Array.isArray(payload.points)) {
      currentPoints = payload.points;
    }
  } catch (_error) {
    // Keep rendering previous points when server is unavailable.
  } finally {
    frameRequestInFlight = false;
  }
}

function drawPoints() {
  for (let i = 0; i < currentPoints.length; i += 1) {
    const point = currentPoints[i];
    const x = point[0];
    const y = point[1];
    const size = point[2];
    const hue = point[3];
    const alpha = point[4];
    context.fillStyle = `hsla(${hue}, 95%, 68%, ${alpha})`;
    context.beginPath();
    context.arc(x, y, Math.max(0.4, size), 0, Math.PI * 2);
    context.fill();
  }
}

async function resetParticles() {
  currentPoints = [];
  await fetch("/api/lorenz/reset", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ count: Number(controls.count.value) }),
  });
}

function animate() {
  const ui = currentUiValues();
  phase += 0.016 * ui.speed;
  context.fillStyle = `rgba(1, 1, 5, ${ui.trail})`;
  context.fillRect(0, 0, width, height);
  requestFrame();
  drawPoints();
  requestAnimationFrame(animate);
}

controls.reset.addEventListener("click", resetParticles);
controls.count.addEventListener("change", resetParticles);
window.addEventListener("resize", resizeCanvas);

resizeCanvas();
resetParticles();
requestAnimationFrame(animate);
