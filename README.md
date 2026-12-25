# Information and clearance for decentralized braking

Offline reproduction package for the six-vehicle study. This branch is independent of the material on the default branch.

**[Download the simulation package (ZIP)](https://github.com/lanston12/truck-platoon-reproducibility/raw/refs/heads/tcyb-m4/TCYB_M4_Simulation.zip)** · [SHA-256 checksum](SHA256SUMS.txt)

## Run

Extract the ZIP and open a terminal in the directory containing reproduce.py. Use Python 3.12 in a fresh environment.

    python -m pip install -r requirements.txt
    python -B reproduce.py

To check the inputs alone, run `python -B reproduce.py --verify-only`. The full run normally takes several minutes and ends with PASS. The README inside the package maps each test to its outputs.

## Coverage

- Local selection checked against direct search over three binary agents.
- Joint clearance and communication design checked by enumeration across 720 orders and seven budgets.
- Travel envelopes, measurement schedules, and transfer across response sets.
- Offline comparison of heterogeneous delays, reverse reports, scenario indicators, and simulated link errors.

The delay analysis reuses archived numerical outputs. No commercial simulator or controller board is needed. This package excludes hardware-in-the-loop results and the manuscript. It does not include native vehicle models or proprietary executables.

See the input notes inside the archive for credits and terms. MAN TruckScenes extracts and adaptations are credited to MAN Truck & Bus SE under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Third-party terms remain in effect.
