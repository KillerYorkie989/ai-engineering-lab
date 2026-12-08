"use strict";

// Backend worst case is (max_retries + 1) * provider timeout (defaults: 3 * 30s).
// The client waits slightly longer so the backend's own timeout error can arrive first.
const CLIENT_TIMEOUT_MS = 100000;
const HEALTH_INTERVAL_MS = 15000;

// Only these server messages are shown verbatim; anything else becomes a generic error.
const SAFE_DETAILS = new Set([
  "The AI provider failed to process the request",
  "The AI provider rejected the service credentials",
  "The AI provider is rate limiting requests; retry later",
  "The AI provider quota is exhausted",
  "The AI provider timed out",
  "The AI provider is unreachable",
  "The AI provider returned an error",
  "The AI provider returned an invalid response",
]);
const GENERIC_ERROR = "Something went wrong while generating a response. Please try again.";

const $ = (id) => document.getElementById(id);
const el = {
  prompt: $("prompt"), counter: $("counter"), generate: $("generate"), clear: $("clear"),
  copy: $("copy"), status: $("status"), output: $("output"), health: $("health-badge"),
  providerBadge: $("provider-badge"), provider: $("m-provider"), input: $("m-input"),
  outputTokens: $("m-output"), total: $("m-total"), cost: $("m-cost"), duration: $("m-duration"),
};
let loading = false;

function setStatus(state, message) {
  el.status.dataset.state = state;
  el.status.textContent = message;
}

function fmtNumber(value) {
  return Number.isFinite(value) ? value.toLocaleString() : "N/A";
}

function fmtCost(value) {
  return Number.isFinite(value) ? "$" + value.toFixed(6) : "N/A";
}

function resetMetrics() {
  for (const node of [el.provider, el.input, el.outputTokens, el.total, el.cost, el.duration]) {
    node.textContent = "N/A";
  }
}

function updateControls() {
  const len = el.prompt.value.length;
  el.counter.textContent = len + " / 2000";
  el.counter.classList.toggle("limit", len >= 2000);
  el.generate.disabled = loading || el.prompt.value.trim().length === 0;
  el.generate.textContent = loading ? "Generating..." : "Generate response";
  el.copy.disabled = el.output.hidden || !el.output.textContent;
}

function showMetrics(data, durationMs) {
  const usage = data.usage || {};
  el.provider.textContent = typeof data.provider === "string" ? data.provider : "N/A";
  el.input.textContent = fmtNumber(usage.input_tokens);
  el.outputTokens.textContent = fmtNumber(usage.output_tokens);
  el.total.textContent = fmtNumber(usage.total_tokens);
  el.cost.textContent = fmtCost(data.estimated_cost_usd);
  el.duration.textContent = (durationMs / 1000).toFixed(2) + " s";
}

function errorMessage(status, body) {
  if (status === 422) return "The prompt was rejected. It must be 1 to 2,000 characters.";
  const detail = body && body.detail;
  if (typeof detail === "string" && SAFE_DETAILS.has(detail)) return detail;
  return GENERIC_ERROR;
}

async function generate() {
  if (loading) return;
  const prompt = el.prompt.value;
  if (!prompt.trim()) return;

  loading = true;
  el.output.hidden = true;
  el.output.textContent = "";
  resetMetrics();
  setStatus("loading", "Generating response...");
  updateControls();

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), CLIENT_TIMEOUT_MS);
  const started = performance.now();
  try {
    const res = await fetch("/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt }),
      signal: controller.signal,
    });
    const duration = performance.now() - started;
    let body = null;
    try { body = await res.json(); } catch { /* non-JSON body */ }

    if (!res.ok) {
      el.duration.textContent = (duration / 1000).toFixed(2) + " s";
      setStatus("error", errorMessage(res.status, body));
    } else if (!body || typeof body.response !== "string") {
      setStatus("error", GENERIC_ERROR);
    } else {
      el.output.textContent = body.response; // text only, never innerHTML
      el.output.hidden = false;
      showMetrics(body, duration);
      setStatus("success", "Response received.");
    }
  } catch (err) {
    el.duration.textContent = ((performance.now() - started) / 1000).toFixed(2) + " s";
    if (err && err.name === "AbortError") {
      setStatus("error", "The request timed out in your browser after " + CLIENT_TIMEOUT_MS / 1000 + " seconds. The backend may still be processing it.");
    } else {
      setStatus("error", "Backend unavailable: could not reach the server.");
      checkHealth();
    }
  } finally {
    clearTimeout(timer);
    loading = false;
    updateControls();
  }
}

async function checkHealth() {
  try {
    const res = await fetch("/health");
    const body = res.ok ? await res.json() : null;
    const ok = body && body.status === "healthy";
    el.health.dataset.state = ok ? "ok" : "down";
    el.health.textContent = "Backend: " + (ok ? "healthy" : "unavailable");
  } catch {
    el.health.dataset.state = "down";
    el.health.textContent = "Backend: unavailable";
  }
}

async function loadProvider() {
  try {
    const res = await fetch("/playground/config");
    const body = res.ok ? await res.json() : null;
    el.providerBadge.textContent = "Provider: " + (body && typeof body.provider === "string" ? body.provider : "N/A");
  } catch {
    el.providerBadge.textContent = "Provider: N/A";
  }
}

el.prompt.addEventListener("input", updateControls);
el.generate.addEventListener("click", generate);
el.clear.addEventListener("click", () => {
  if (loading) return;
  el.prompt.value = "";
  el.output.hidden = true;
  el.output.textContent = "";
  resetMetrics();
  setStatus("idle", "Enter a prompt and press Generate.");
  updateControls();
  el.prompt.focus();
});
el.copy.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(el.output.textContent);
    el.copy.textContent = "Copied";
  } catch {
    el.copy.textContent = "Copy failed";
  }
  setTimeout(() => { el.copy.textContent = "Copy response"; }, 1500);
});
document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    el.prompt.value = chip.dataset.prompt;
    updateControls();
    el.prompt.focus();
  });
});

updateControls();
checkHealth();
loadProvider();
setInterval(checkHealth, HEALTH_INTERVAL_MS);
