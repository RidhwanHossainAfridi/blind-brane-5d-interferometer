"""Blind Brane Interferometer: Synthetic 5D Golden-Ratio Extra Dimensions on IBM QPU.

Runs 22 circuits (3 Sealed 3D controls + 3 One-Way Leak controls + 16 Golden-Ratio
5D Echo points) strictly measuring only the 3 visible "brane" qubits while leaving
the 2 hidden "bulk" qubits unobserved.

Usage:
    python blind_brane_5d.py           # Run live on ibm_marrakesh (or least-busy 5+ qubit QPU)
    python blind_brane_5d.py --sim     # Verify locally on AerSimulator (0s QPU usage)
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
import qiskit
import qiskit_ibm_runtime
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager

from ibm_quantum import get_service

# Compatible with both qiskit-ibm-runtime >=0.50 and earlier 0.4x releases
try:
    from qiskit_ibm_runtime.executor_sampler import Sampler
except ImportError:
    from qiskit_ibm_runtime import SamplerV2 as Sampler

RESULTS_DIR = Path(__file__).resolve().parent / "results"
PHI = (1.0 + np.sqrt(5.0)) / 2.0  # Golden Ratio (~1.618034)
THETA_LEAK = 2.0 * np.pi / 3.0    # 120-degree partial coupling into the hidden bulk
SHOTS = 2048

CONTROL_TS = [0.0, float(np.pi), float(2.0 * np.pi)]
ECHO_TS = [float(t) for t in np.linspace(0.0, 2.0 * np.pi, 16)]


def build_cosmos_circuit(mode: str, t: float) -> QuantumCircuit:
    """Build one synthetic 5D cosmos circuit.

    Linear adjacency: q3 (Dim 4) -- q0 (Vis X) -- q1 (Vis Y) -- q2 (Vis Z) -- q4 (Dim 5).
    The blind observer ONLY measures q0, q1, q2 into the 3-bit classical register `vis`.
    """
    q = QuantumRegister(5, "q")
    vis = ClassicalRegister(3, "vis")
    qc = QuantumCircuit(q, vis, name=f"{mode}_t{t:.2f}")

    # 1. Create a coherent 3D visible universe (3-qubit GHZ fabric on q0, q1, q2)
    qc.h(1)
    qc.cx(1, 0)
    qc.cx(1, 2)

    # 2. Dimensional Coupling (Wave leaks into hidden 4th & 5th dimensions)
    if mode == "one_way_leak":
        qc.cx(0, 3)
        qc.cx(2, 4)
    elif mode == "golden_5d_echo":
        qc.cry(THETA_LEAK, 0, 3)
        qc.cry(THETA_LEAK, 2, 4)

    qc.barrier()

    # 3. Curled-Up Hidden Geometry Twist (strictly inside the unmeasured bulk!)
    qc.p(t, 3)          # 4th dimension loop phase
    qc.p(PHI * t, 4)    # 5th dimension Golden-Ratio loop phase

    qc.barrier()

    # 4. Dimensional Bounce-Back (only happens if extra dimensions are compactified)
    if mode == "golden_5d_echo":
        qc.cry(-THETA_LEAK, 0, 3)
        qc.cry(-THETA_LEAK, 2, 4)

    # 5. Uncompute the 3D visible fabric to check interference
    qc.cx(1, 2)
    qc.cx(1, 0)
    qc.h(1)

    # Measure ONLY the 3 visible qubits (q3 and q4 remain completely unobserved)
    qc.measure(q[0], vis[0])
    qc.measure(q[1], vis[1])
    qc.measure(q[2], vis[2])
    return qc


def theory_contrast(t: float) -> float:
    """Exact theoretical Visible Contrast V(t) for Mode C (Golden-Ratio 5D Bulk)."""
    c = np.cos(THETA_LEAK / 2.0) ** 2
    s = np.sin(THETA_LEAK / 2.0) ** 2
    return float(c**2 + c * s * np.cos(t) + c * s * np.cos(PHI * t) + s**2 * np.cos((1.0 + PHI) * t))


def extract_metrics(counts: dict[str, int]) -> tuple[float, float, float, int, int, int]:
    """Compute Visible Contrast V, standard error, subspace purity, and key counts."""
    total = int(sum(counts.values()))
    n000 = int(counts.get("000", 0))
    n010 = int(counts.get("010", 0))
    valid = n000 + n010
    contrast = (n000 - n010) / valid if valid > 0 else 0.0
    # Binomial standard error for V = 2p - 1 over `valid` post-selected counts
    std_err = float(np.sqrt(max(0.0, 1.0 - contrast**2) / valid)) if valid > 0 else 0.0
    subspace_purity = valid / total if total > 0 else 0.0
    return contrast, std_err, subspace_purity, n000, n010, total


def ascii_bar(v: float, width: int = 24) -> str:
    """Render an ASCII bar chart from -1.0 to +1.0."""
    mid = width // 2
    pos = int(round((v + 1.0) / 2.0 * width))
    pos = max(0, min(width, pos))
    bar = [" "] * (width + 1)
    bar[mid] = "|"
    if pos >= mid:
        for i in range(mid + 1, pos + 1):
            bar[i] = "+"
    else:
        for i in range(pos, mid):
            bar[i] = "-"
    bar[pos] = "*"
    return "".join(bar)


def build_experiment_suite() -> tuple[list[tuple[str, float]], list[QuantumCircuit]]:
    """Build the 22-circuit Blind Brane 5D experiment specification and circuits."""
    jobs_spec = (
        [("sealed_3d", t) for t in CONTROL_TS]
        + [("one_way_leak", t) for t in CONTROL_TS]
        + [("golden_5d_echo", t) for t in ECHO_TS]
    )
    circuits = [build_cosmos_circuit(mode, t) for mode, t in jobs_spec]
    return jobs_spec, circuits


def run_local_simulation() -> None:
    """Run all 22 circuits locally on AerSimulator to verify logic and theory match."""
    from qiskit_aer import AerSimulator

    jobs_spec, circuits = build_experiment_suite()
    sim = AerSimulator()
    print(f"Running local AerSimulator verification ({len(circuits)} circuits x {SHOTS} shots)...")
    counts_list = [sim.run(qc, shots=SHOTS).result().get_counts() for qc in circuits]
    _print_summary(jobs_spec, counts_list)


def _print_summary(
    jobs_spec: list[tuple[str, float]],
    counts_list: list[dict[str, int]],
) -> dict:
    """Print the formatted terminal tables and return structured summary metrics."""
    print("\n=== CONTROL 1: SEALED 3D UNIVERSE (Expect flat near +1.0) ===")
    sealed_records = []
    for i in range(3):
        t = jobs_spec[i][1]
        v, se, pur, n0, n1, tot = extract_metrics(counts_list[i])
        sealed_records.append(
            {
                "t": t,
                "theory_V": 1.0,
                "live_V": v,
                "std_err_V": se,
                "subspace_purity": pur,
                "n000": n0,
                "n010": n1,
                "total_shots": tot,
                "counts": {k: int(val) for k, val in counts_list[i].items()},
            }
        )
        print(f"  t={t:5.2f} | Live V={v:+.4f} | Purity={pur*100:5.1f}% | 000:{n0:4d} 010:{n1:4d}")

    print("\n=== CONTROL 2: INFINITE BULK / ONE-WAY LEAK (Expect flat near 0.0) ===")
    leak_records = []
    for idx, i in enumerate(range(3, 6)):
        t = jobs_spec[i][1]
        v, se, pur, n0, n1, tot = extract_metrics(counts_list[i])
        leak_records.append(
            {
                "t": t,
                "theory_V": 0.0,
                "live_V": v,
                "std_err_V": se,
                "subspace_purity": pur,
                "n000": n0,
                "n010": n1,
                "total_shots": tot,
                "counts": {k: int(val) for k, val in counts_list[i].items()},
            }
        )
        print(f"  t={t:5.2f} | Live V={v:+.4f} | Purity={pur*100:5.1f}% | 000:{n0:4d} 010:{n1:4d}")

    print("\n=== MODE C: CURLED-UP GOLDEN-RATIO 5D ECHO (Blind 3D Shadow) ===")
    print(f"{'t (rad)':>7} | {'Theory':>7} | {'Live QPU':>8} | {'Purity':>6} | -1.0         0.0         +1.0")
    print("-" * 72)
    echo_records = []
    live_echo = []
    theory_echo = []
    for i in range(6, 22):
        t = jobs_spec[i][1]
        th = theory_contrast(t)
        v, se, pur, n0, n1, tot = extract_metrics(counts_list[i])
        live_echo.append(v)
        theory_echo.append(th)
        echo_records.append(
            {
                "t": t,
                "theory_V": th,
                "live_V": v,
                "std_err_V": se,
                "subspace_purity": pur,
                "n000": n0,
                "n010": n1,
                "total_shots": tot,
                "counts": {k: int(val) for k, val in counts_list[i].items()},
            }
        )
        print(f"{t:7.3f} | {th:+7.4f} | {v:+8.4f} | {pur*100:5.1f}% | [{ascii_bar(v)}]")

    corr = float(np.corrcoef(theory_echo, live_echo)[0, 1])
    min_idx = int(np.argmin(live_echo))
    min_v = live_echo[min_idx]
    min_t = echo_records[min_idx]["t"]
    min_se = echo_records[min_idx]["std_err_V"]
    neg_sigma = abs(min_v) / min_se if min_v < 0 and min_se > 0 else 0.0

    # Estimate effective visibility damping factor alpha via least-squares fit V_live ≈ alpha * V_theory
    th_arr = np.array(theory_echo)
    lv_arr = np.array(live_echo)
    visibility_scale = float(np.dot(th_arr, lv_arr) / np.dot(th_arr, th_arr))
    rmse_raw = float(np.sqrt(np.mean((lv_arr - th_arr) ** 2)))
    rmse_scaled = float(np.sqrt(np.mean((lv_arr - visibility_scale * th_arr) ** 2)))

    print("-" * 72)
    print(f"Deepest Negative Plunge: {min_v:+.4f} +/- {min_se:.4f} at t={min_t:.3f} ({neg_sigma:.1f} sigma below 0)")
    print(f"Wave Match Correlation (Live vs Exact 5D Golden-Ratio Theory): r = {corr:.4f}")
    print(f"Effective Visibility Factor: {visibility_scale*100:.1f}% (Scaled RMSE: {rmse_scaled:.4f})")

    return {
        "control_sealed_3d": sealed_records,
        "control_one_way_leak": leak_records,
        "mode_c_golden_5d_echo": echo_records,
        "summary": {
            "sealed_mean_V": float(np.mean([r["live_V"] for r in sealed_records])),
            "sealed_mean_purity": float(np.mean([r["subspace_purity"] for r in sealed_records])),
            "leak_mean_V": float(np.mean([r["live_V"] for r in leak_records])),
            "leak_mean_purity": float(np.mean([r["subspace_purity"] for r in leak_records])),
            "echo_mean_purity": float(np.mean([r["subspace_purity"] for r in echo_records])),
            "deepest_negative_V": min_v,
            "deepest_negative_t": min_t,
            "deepest_negative_std_err": min_se,
            "deepest_negative_sigma_below_zero": neg_sigma,
            "pearson_r_vs_theory": corr,
            "visibility_scale_factor": visibility_scale,
            "rmse_vs_ideal_theory": rmse_raw,
            "rmse_vs_scaled_theory": rmse_scaled,
            "broken_2pi_return_live_V": echo_records[-1]["live_V"],
            "broken_2pi_return_theory_V": echo_records[-1]["theory_V"],
        },
    }


def run_live_qpu() -> Path:
    """Execute the 22-circuit Blind Brane 5D experiment on IBM Quantum and save JSON results."""
    service = get_service()
    try:
        backend = service.backend("ibm_marrakesh")
    except Exception:
        backend = service.least_busy(operational=True, simulator=False, min_num_qubits=5)
    print(f"Running Blind Brane 5D Experiment on: {backend.name} ({backend.num_qubits} qubits)")

    jobs_spec, circuits = build_experiment_suite()

    # Transpile aggressively for a low-noise 5-qubit chain and run in 1 batch
    pm = generate_preset_pass_manager(backend=backend, optimization_level=3)
    isa_circuits = pm.run(circuits)

    # Summarize transpiled hardware footprint (before submitting)
    sample_isa = isa_circuits[7]  # Representative Mode C circuit (non-zero t)
    active_qubits = sorted({sample_isa.find_bit(qb).index for inst in sample_isa.data for qb in inst.qubits})
    print(
        f"Transpiled Mode C sample -> physical qubits {active_qubits}, "
        f"depth={sample_isa.depth()}, ops={dict(sample_isa.count_ops())}",
        flush=True,
    )

    sampler = Sampler(mode=backend)
    job = sampler.run(isa_circuits, shots=SHOTS)
    job_id = job.job_id()
    print(f"Submitted Job ID: {job_id} ({len(circuits)} circuits x {SHOTS:,} shots)...", flush=True)
    result = job.result()
    now_utc = datetime.now(timezone.utc)
    now_local = now_utc.astimezone()

    counts_list = [result[i].data.vis.get_counts() for i in range(len(circuits))]
    parsed = _print_summary(jobs_spec, counts_list)

    # Collect QPU usage & remaining quota
    job_usage_s = None
    try:
        job_usage_s = job.usage()
        print(f"Job QPU usage (s): {job_usage_s}")
    except Exception as exc:
        print(f"Job usage unavailable: {exc}")

    job_usage_metrics = None
    try:
        job_usage_metrics = job.metrics().get("usage")
        print(f"Job usage metrics: {job_usage_metrics}")
    except Exception as exc:
        print(f"Job metrics unavailable: {exc}")

    account_usage = None
    try:
        account_usage = service.usage()
        print(
            f"Account quota: consumed={account_usage.get('usage_consumed_seconds')}s / "
            f"{account_usage.get('usage_limit_seconds')}s "
            f"(remaining={account_usage.get('usage_remaining_seconds')}s)"
        )
    except Exception as exc:
        print(f"Account usage unavailable: {exc}")

    # Record transpilation metadata for each circuit
    transpile_meta = []
    for idx, ((mode, t), isa_c) in enumerate(zip(jobs_spec, isa_circuits)):
        aq = sorted({isa_c.find_bit(qb).index for inst in isa_c.data for qb in inst.qubits})
        transpile_meta.append(
            {
                "index": idx,
                "mode": mode,
                "t": t,
                "active_physical_qubits": aq,
                "depth": int(isa_c.depth()),
                "ops": {k: int(v) for k, v in isa_c.count_ops().items()},
            }
        )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = RESULTS_DIR / f"blind_brane_5d_{backend.name}_{job_id}.json"
    payload = {
        "experiment": "Blind Brane Interferometer (5D Golden-Ratio Extra Dimensions)",
        "timestamp_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "timestamp_local": now_local.isoformat(timespec="seconds"),
        "parameters": {
            "phi": float(PHI),
            "theta_leak_rad": float(THETA_LEAK),
            "theta_leak_deg": 120.0,
            "num_circuits": len(circuits),
            "shots_per_circuit": SHOTS,
            "total_shots": SHOTS * len(circuits),
            "optimization_level": 3,
        },
        "backend": {
            "name": backend.name,
            "num_qubits": int(backend.num_qubits),
            "channel": service.channel,
            "plan": "open",
        },
        "job": {
            "job_id": job_id,
        },
        "transpilation": transpile_meta,
        "data": parsed,
        "usage": {
            "qpu_charge_time_seconds": job_usage_s,
            "resource_units": (job_usage_metrics or {}).get("value"),
            "quota_consumed_seconds": (account_usage or {}).get("usage_consumed_seconds"),
            "quota_limit_seconds": (account_usage or {}).get("usage_limit_seconds"),
            "quota_remaining_seconds": (account_usage or {}).get("usage_remaining_seconds"),
        },
        "versions": {
            "qiskit": qiskit.__version__,
            "qiskit_ibm_runtime": qiskit_ibm_runtime.__version__,
        },
    }
    json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Saved structured JSON results to: {json_path}")
    return json_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Blind Brane 5D Golden-Ratio Interferometer")
    parser.add_argument("--sim", action="store_true", help="Verify locally on AerSimulator (0s QPU time)")
    args = parser.parse_args()
    if args.sim:
        run_local_simulation()
    else:
        run_live_qpu()
