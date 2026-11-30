# Blind Brane 5D Interferometer (`ibm_marrakesh`)

A synthetic 5-dimensional quantum spacetime built on five superconducting qubits of IBM Quantum's 156-qubit Heron processor (`ibm_marrakesh`), testing whether a **strictly blind 3D observer**—forbidden from ever measuring the 4th and 5th dimensions—can prove the existence and **Golden-Ratio ($1 : \varphi$)** compactified geometry of two hidden extra dimensions purely from the interference shadows they cast back into 3D space.

> **Grounded Note:** This experiment does not probe physical extra dimensions in our real universe. Rather, it implements a controlled 5-qubit synthetic spacetime to experimentally demonstrate how non-Markovian coherent quantum return from unmeasured degrees of freedom creates negative interferometric contrast that is impossible under one-way decoherence or classical information loss.

![Blind Brane 5D Interferometer Results](results/blind_brane_5d_ibm_marrakesh_dc6rfguq4uuc73ac2kqg_plot.png)

## Key Findings (Live `ibm_marrakesh` Hardware)

| Metric | Live `ibm_marrakesh` Result |
| :--- | :--- |
| **Backend** | `ibm_marrakesh` (156 qubits; Mode C mapped to physical qubits `[85, 86, 87, 97, 107]`) |
| **IBM Quantum Job ID** | `dc6rfguq4uuc73ac2kqg` |
| **Batch Size** | 22 circuits × 2,048 shots (45,056 total shots) |
| **Wave Match vs. Exact 5D Theory** | **`r = 0.9982`** (Pearson correlation) |
| **Effective Visibility Factor** | **`88.0%`** (scaled RMSE = `0.0301`, mean 3D subspace purity = `93.2%`) |
| **Deepest Negative Plunge** | **`V(1.257) = -0.4493 ± 0.0205`** (**`21.9σ` below zero**; ideal theory `-0.5195`) |
| **Uneven Golden-Ratio Revivals** | `+0.3012` at `t = 2.513` vs. `+0.5397` at `t = 4.608` (`1.79×` observed vs. `1.81×` theory) |
| **Broken $2\pi$ Return** | **`V(2\pi) = -0.2473`** (still negative after a full $360^\circ$ loop in Dim 4; theory `-0.3030`) |
| **Control A (Sealed 3D Universe)** | Flat near `+1.0` (mean **`+0.9610`**) |
| **Control B (Infinite Bulk / One-Way Leak)** | Flat near `0.0` (mean **`+0.0270`**) |
| **QPU Charge Time** | 14 seconds (`0.227695` resource units) |
| **Software** | `qiskit 2.6.2`, `qiskit-ibm-runtime 0.52.1` |

## How the Synthetic 5D Universe Works

Five adjacent qubits are arranged along a linear chain:

```text
q3 (Dim 4, unmeasured) ── q0 (Vis X) ── q1 (Vis Y) ── q2 (Vis Z) ── q4 (Dim 5, unmeasured)
```

- **Visible 3D Brane (`q0, q1, q2`):** Entangled into a 3-qubit GHZ state $\frac{1}{\sqrt{2}}(|000\rangle + |111\rangle)$. The detector measures **only** these three qubits into the 3-bit classical register `vis`.
- **Hidden 2D Bulk (`q3, q4`):** Coupled to the brane edges via controlled rotations $\text{CRY}(\theta)$ with $\theta = 120^\circ = 2\pi/3$. Phase twists $P(t)$ on `q3` and $P(\varphi t)$ on `q4` (with $\varphi = \frac{1+\sqrt{5}}{2} \approx 1.618034$) curl the two hidden dimensions into incommensurate loops locked in the Golden Ratio.
- **Visible Contrast Observable:** Measured strictly on the 3 visible qubits:

$$V(t) = \frac{N_{000} - N_{010}}{N_{000} + N_{010}}$$

In **Mode C (Curled-Up Golden-Ratio 5D Bulk)**, tracing out the unmeasured bulk yields three interfering incommensurate frequencies:

$$V(t) = \frac{1}{16} + \frac{3}{16}\cos(t) + \frac{3}{16}\cos(\varphi t) + \frac{9}{16}\cos\big((1 + \varphi)t\big)$$

Because one-way information loss (Control B) and incoherent noise can only damp $V(t)$ toward `0.0`, crossing zero down to **`-0.4493`** (`21.9σ < 0`) proves that coherent quantum phase exited the 3D brane, accumulated the Golden-Ratio geometry inside the two unmeasured qubits, and bounced back inverted.

## Live QPU Measurement Summary

### Controls A & B

| Cosmos Mode | `t = 0.00` | `t = π` | `t = 2π` | Mean `V` |
| :--- | ---: | ---: | ---: | ---: |
| **Control A: Sealed 3D Universe** (expect `+1.0`) | `+0.9746` | `+0.9500` | `+0.9583` | **`+0.9610`** |
| **Control B: Infinite Bulk / One-Way Leak** (expect `0.0`) | `+0.0389` | `-0.0141` | `+0.0563` | **`+0.0270`** |

### Mode C: Curled-Up Golden-Ratio 5D Bulk (16-Point Scan)

| `t (rad)` | Ideal Theory | Live `ibm_marrakesh` | Purity | `000` | `010` |
| ---: | ---: | ---: | ---: | ---: | ---: |
| `0.000` | `+1.0000` | `+0.8798 ± 0.0108` | `94.2%` | 1,814 | 116 |
| `0.419` | `+0.6367` | `+0.5831 ± 0.0187` | `92.3%` | 1,496 | 394 |
| `0.838` | `-0.1000` | `-0.0148 ± 0.0230` | `92.1%` | 929 | 957 |
| **`1.257`** | **`-0.5195`** | **`-0.4493 ± 0.0205`** | `92.9%` | **524** | **1,379** |
| `1.676` | `-0.3075` | `-0.2580 ± 0.0222` | `92.5%` | 703 | 1,192 |
| `2.094` | `+0.1789` | `+0.2362 ± 0.0224` | `91.8%` | 1,162 | 718 |
| **`2.513`** | **`+0.3359`** | **`+0.3012 ± 0.0218`** | `93.2%` | **1,242** | **667** |
| `2.932` | `-0.0156` | `-0.0068 ± 0.0228` | `93.7%` | 953 | 966 |
| `3.351` | `-0.4460` | `-0.3742 ± 0.0213` | `92.4%` | 592 | 1,300 |
| `3.770` | `-0.4126` | `-0.3323 ± 0.0216` | `92.7%` | 634 | 1,265 |
| `4.189` | `+0.1174` | `+0.1185 ± 0.0228` | `92.7%` | 1,062 | 837 |
| **`4.608`** | **`+0.6084`** | **`+0.5397 ± 0.0194`** | `92.3%` | **1,455** | **435** |
| `5.027` | `+0.5351` | `+0.4758 ± 0.0202` | `92.8%` | 1,402 | 498 |
| `5.445` | `-0.0322` | `-0.0191 ± 0.0230` | `92.0%` | 924 | 960 |
| `5.864` | `-0.4808` | `-0.4331 ± 0.0207` | `92.7%` | 538 | 1,360 |
| **`6.283`** | **`-0.3030`** | **`-0.2473 ± 0.0221`** | `93.8%` | **723** | **1,198** |

## Circuit Snapshots

### Logical Circuits (All Three Cosmoses)
![Logical Circuits](results/circuits/blind_brane_5d_ibm_marrakesh_dc6rfguq4uuc73ac2kqg_logical.png)

### Exact Transpiled ISA Circuits Executed on `ibm_marrakesh`
Pulled directly from Job `dc6rfguq4uuc73ac2kqg` (Mode C compiled to 12 `cz` gates, depth 31, zero SWAPs on physical qubits `[85, 86, 87, 97, 107]`):

![Transpiled ISA Circuits](results/circuits/blind_brane_5d_ibm_marrakesh_dc6rfguq4uuc73ac2kqg_isa.png)

## Artifacts & Raw Data

- **Full Experimental Report:** [results/blind_brane_5d_ibm_marrakesh_dc6rfguq4uuc73ac2kqg.md](results/blind_brane_5d_ibm_marrakesh_dc6rfguq4uuc73ac2kqg.md)
- **Raw Counts & Metrics (JSON):** [results/blind_brane_5d_ibm_marrakesh_dc6rfguq4uuc73ac2kqg.json](results/blind_brane_5d_ibm_marrakesh_dc6rfguq4uuc73ac2kqg.json)
- **ASCII Circuit Diagrams:** [results/circuits/blind_brane_5d_ibm_marrakesh_dc6rfguq4uuc73ac2kqg_circuits.txt](results/circuits/blind_brane_5d_ibm_marrakesh_dc6rfguq4uuc73ac2kqg_circuits.txt)
- **OpenQASM 3 (Mode C Logical):** [results/circuits/blind_brane_5d_ibm_marrakesh_dc6rfguq4uuc73ac2kqg_mode_c_logical.qasm](results/circuits/blind_brane_5d_ibm_marrakesh_dc6rfguq4uuc73ac2kqg_mode_c_logical.qasm)
- **OpenQASM 3 (Mode C Transpiled ISA):** [results/circuits/blind_brane_5d_ibm_marrakesh_dc6rfguq4uuc73ac2kqg_mode_c_isa.qasm](results/circuits/blind_brane_5d_ibm_marrakesh_dc6rfguq4uuc73ac2kqg_mode_c_isa.qasm)

## Reproducing the Experiment

1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # Linux / macOS:
   # source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Run locally for free on `AerSimulator` (0s QPU usage, no API key needed):
   ```bash
   python blind_brane_5d.py --sim
   ```
3. To run live on IBM Quantum hardware, copy `.env.example` to `.env`, add your IBM Quantum Platform API key, and run:
   ```bash
   python blind_brane_5d.py
   ```
4. To regenerate plots, circuit snapshots, and the Markdown report from saved job results:
   ```bash
   python document_blind_brane_5d.py
   ```

## License

MIT — see [LICENSE](LICENSE).
