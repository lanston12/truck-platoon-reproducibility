# Sparse NACK Feedback for Relay Selection in Vehicle Platoons

[Download the complete replication package](https://github.com/lanston12/truck-platoon-reproducibility/raw/refs/heads/twc-sparse-nack/TWC_Platoon_Reproduction.zip) · [SHA-256 checksum](./TWC_Platoon_Reproduction.zip.sha256)

The named ZIP contains all 48 files, including source code, derived traffic spacings, seven CSV tables, twelve numerical logs and a file manifest. Extract it before running the commands below. The manuscript and author information are outside this package.

This archive reproduces the finite code searches, noncoherent feedback calculations and groupcast simulations for a leader and a string of followers. The principal four-tone design is C4. A shared decision can identify an eligible relay even when it cannot identify every missing receiver.

## Run from the root of the extracted archive

Use Python 3.12 on Linux or WSL. The simulation and search builds also need a C++17 compiler with OpenMP support. Install the pinned packages in a clean environment.

```sh
python3 -m pip install -r requirements.txt
python3 reproduce/run.py --check
python3 reproduce/run.py --figures
```

The first check verifies finite constructions and diagnostics. The second command regenerates the five vector PDFs in `figures/` from the codebook and archived numerical data, including a check of the two compatible loss patterns and their common relay in Fig. 1.

## Recalculate

Run `python3 reproduce/run.py` to calibrate the assignments, simulate the wireless channels, regenerate the plots and check the seven CSV tables. Use `python3 reproduce/run.py --full` to include the longer minimum-bin searches. Unresolved searches retain that label. The two commands are alternatives.

The files under `reproduce/reference/` contain numerical tables and console outputs. New simulation tables go to `reproduce/`. The comparison in `verify.py` uses relative tolerance 1e-8 and absolute tolerance 1e-15 for numeric fields. Small library-dependent changes in random draws or a tied decision can affect an entire row.

See `reproduce/README.md` inside the archive for the source map, model variants and traffic-data provenance. The included spacing arrays support offline execution. NGSIM provides traffic geometry only. All packet outcomes are simulated.


## Verify the download

The SHA-256 digest of `TWC_Platoon_Reproduction.zip` is

```text
0318c223b0a426de85bf23a30f25de45c3b841aec102ca251c03b5cf2a35af08
```
