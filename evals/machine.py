"""The "Machine:" line for check-script report headers.

Reports from the laptop and the gaming desktop must never be mixed up, so each
report says which machine it ran on. The machine is worked out from the GPU name
that nvidia-smi reports, matched against the `machines` section of config.yaml.
No hostname is written: the reports are committed to a public repository.
The line also gives the power state (plugged in or on battery, from psutil),
since a laptop on battery may run slower (M2.3: an unexplained slow hour), and
the Ollama version (Groq fallback fix: Ollama updated itself before the claim
run, m2_4_claims_run_diagnosis_2026-11-29.md).
"""

import subprocess

import httpx
import psutil

from leo.config import load_config

# The Ollama version guard's note for this run (evals/ollama_guard.py), shown
# after the version; None when the script did not run the guard.
OLLAMA_CHECK: dict[str, str | None] = {"note": None}

SMI_QUERY = ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"]


# Ask nvidia-smi for "name, total memory" of the first GPU; None if it cannot be run.
def read_gpu() -> str | None:
    try:
        out = subprocess.run(SMI_QUERY, check=False, capture_output=True, text=True,
                             timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    lines = out.stdout.strip().splitlines()
    return lines[0].strip() if out.returncode == 0 and lines else None


# The Ollama server's version from GET /api/version, e.g. "0.40.19";
# None if the server cannot be reached or gives no version.
def read_ollama_version() -> str | None:
    url = load_config().llm.primary.base_url.rstrip("/") + "/api/version"
    try:
        return httpx.get(url, timeout=5).json().get("version")
    except (httpx.HTTPError, ValueError, AttributeError):
        return None


# The label whose GPU text appears in the GPU name, or "unknown" when none matches.
def machine_label(gpu: str, machines: dict[str, str]) -> str:
    for label, gpu_text in machines.items():
        if gpu_text.lower() in gpu.lower():
            return label
    return "unknown"


# The power state: "plugged in (battery 100 %)", "on battery (63 %)",
# "no battery reported" (a desktop) or "unknown".
def power_state(battery) -> str:
    if battery is None:
        return "no battery reported"
    if battery.power_plugged is None:
        return "unknown"
    if battery.power_plugged:
        return f"plugged in (battery {battery.percent:.0f} %)"
    return f"on battery ({battery.percent:.0f} %)"


# The header line, e.g. "Machine: laptop (GPU: NVIDIA GeForce GTX 1650, 4096 MiB);
# power: plugged in (battery 100 %); Ollama: 0.40.19"; after the version guard
# ran, its note follows, e.g. "Ollama: 0.40.21 (expected 0.40.21: match)".
def machine_line(gpu_reader=read_gpu, machines: dict[str, str] | None = None,
                 battery_reader=psutil.sensors_battery,
                 ollama_reader=read_ollama_version) -> str:
    machines = load_config().machines if machines is None else machines
    version = ollama_reader()
    power = (f"; power: {power_state(battery_reader())}"
             f"; Ollama: {version or 'not reachable'}")
    if OLLAMA_CHECK["note"]:
        power += f" ({OLLAMA_CHECK['note']})"
    gpu = gpu_reader()
    if gpu is None:
        return "Machine: unknown (nvidia-smi not found or failed)" + power
    return f"Machine: {machine_label(gpu, machines)} (GPU: {gpu})" + power
