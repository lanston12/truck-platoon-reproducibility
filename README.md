# Decentralized braking under model mismatch

This release reproduces the offline numerical studies of report distance, clearance, local braking decisions and four-hop timing. The package includes the verified numerical core and all additional inputs. It excludes hardware-in-the-loop (HIL) results, photographs, board logs, firmware and the manuscript.

## Run

Extract the distribution once and open a terminal in the directory containing `reproduce_m6.py`. Leave the inner ZIP intact. Use Python 3.12 in a fresh environment with assertions enabled.

```sh
python -m pip install -r requirements.txt
python -B reproduce_m6.py
```

The driver verifies the input digests, creates a new `replay-*` directory alongside the script and prints its path. It unpacks the original numerical core into that directory, verifies its own input manifest, runs the studies, simulates the communication schedule and checks the figure data. A complete run takes several minutes and ends with `PASS. All offline stages.` No network is required after dependency installation. Use a short directory path on Windows.

- `python -B reproduce_m6.py --verify-only` checks the outer numerical inputs and files inside the core ZIP.
- `python -B reproduce_m6.py --timing-only` runs just the simulated four-hop experiment and control cases.
- The core ZIP retains its historical name so that the archived inputs are byte-identical across revisions. Its internal README contains a detailed inventory, input sources and independent checks. The code uses archived simulation channels and peak tables. It requires no commercial simulator or hardware. Proprietary model decks and complete native histories are outside this release.
- The reference environment uses Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8.

## Map from the paper to a fresh output directory

| Result | Path or file | Numerical check |
|---|---|---|
| Local selection and clearance design | results/independent_theory.json, results/joint_design.csv | 10,560 direct selection tests and 720 orders at seven budgets |
| Two simultaneous service requirements | results/M3_policy.json, results/M3_verified.json | 497,068 admissions and 474,426 joint requests |
| Travel envelopes and sampling | results/LP_check.json, results/service_stress.csv, results/M3_minimax.csv | 156 programs and 1,101 target pairs in the sampling study |
| Fig. 1(b) | fusion/results/figure1.csv | Nominal and joint counts change from 18 and 4 to 1 and 0 for order 26 |
| Fig. 2 | figures/m4_transfer.pdf, fusion/results/reading_error.csv | Speed records, aligned travel and sensitivity of a fixed sampling schedule |
| Fig. 3 | figures/decisions.pdf, fusion/results/software_flip.csv, budgets.csv and radii.csv in that same results directory | 10,496 versus 12,032 withheld requests at 12 bits |
| Delay and clearance sensitivity | fusion/results/coding.json, contract_margin.csv and margin_witness.csv | 76,300 recoverable decisions and 88,980 requests losing joint feasibility |
| Relay and model information | fusion/results/critical.csv, readers.csv, fault_check.csv and checked.json | 12 orders require reverse messages and 7,922,176 repetition-code cases pass |
| Fig. 5 | figures/timing.pdf, timing/statistics.csv, timing/counts.csv and per-profile CSVs | Triple-copy arrival P99 of 2.595 ms, guarded readiness P99 of 2.790 ms, maximum adjacent skew of 7.89 microseconds |
| Command offset | offset_brackets.csv | Per-grid and unanimous pass/fail brackets for internal and queued delays |

Plots reproduce the numerical panels. Typography can differ from the publication artwork. Timing-only mode places its PDF directly in the new output directory. Figure 4 and the experimental tables describe the physical bench and are excluded.

## Numerical inputs and interpretation

- The core checks the recorded data, ordered response tables, endpoint policies, logical bit inversions and sampling designs. Order indices start at zero. Preserve leading zeros in mode, placement and floor words. A budget counts logical reports or bits across links, excluding forward fields, framing and admission.
- The two closure CSVs in `inputs` are thinned plotting vertices for order 24 computed from simulated responses. Use `closure_peaks.csv` for extrema and event times on the original simulation grid. Row order is frozen, then relay. The edge index starts at zero. The offset file contains simulated peak closure by response implementation (0 for NN, 3 for QQ), integration step and imposed offset. These four files are archived simulation summaries. The program checks them and regenerates the panels and pass/fail brackets.
- The timing model treats release as zero. Each hop starts after a reserved 50 microsecond computation slot. The terminal computation precedes a 150 microsecond guard. A 3 ms deadline is checked before dispatch. The primary design uses three copies per link at 0.20 ms per slot. Four logical inputs, 256 inversion patterns and four timing realizations give 4096 trials. Inversion patterns test logic and carry no assumed bit error probability.
- For profile j starting at 1, the Park-Miller seed is 260519 + 1009j. Tasks take 35 to 49 microseconds. A copy occupies a fraction 0.78 + 0.12U + 0.09V of a slot with a trial-wide load U and per-copy V from the uniform stream. The common and local dispatch offsets are uniform over 0 to 3 and 0 to 8 microseconds respectively. Each trial's skew is the largest absolute adjacent latch difference. Percentiles use the nearest rank. Finite late arrivals enter timing statistics. Only accepted trials enter latch statistics. Missing frames are counted separately from timeouts.
- A 20 m model threshold and the simulated dispatch model do not certify physical stopping performance or board execution time.

The original data notes in `data/README.md`, `independent/README.md` and `measured/README.md` inside the core apply. MAN TruckScenes v1.2 extracts and adaptations are credited to MAN Truck & Bus SE under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Third-party rights remain with their respective providers.
