# Reproduction
Source/data-only research, not a ROM or implementation. The full report is REPORT.md and 18-row machine-readable matrix problem_matrix.csv. The two Python scripts run without a ROM emulator. Python 3, numpy, scipy.optimize.milp (HiGHS). Input exact hashes and Drive IDs in REPORT.md. Fetch and extract MAT ZIP into `MAT/`, XXII source ZIP into `XXII/delivery/`, frame ZIP into `XXII/frames/`, bus ZIPs into `XXII/bus1/` and `XXII/bus2/`. Preserve original relative paths. Then:

```
python analyze.py MAT XXII results.json > run.log
python constraints.py MAT XXII constraints.json > constraints.log
```

Results include source/ROM hashes, 470 manifest entries, 25,200 matched frames per candidate, full P1 bitmask comparison, stratification, scheduling model, 9 MILPs, audio/arrow witnesses, graph connectivity, 640-frame raw bus ledger and warning cancellation classes. `results.json` preliminary combat-only scheduling is deliberately superseded by `constraints.json` equal-admission model; neither is physical output. Masks derive from archived physical controls; no new emulator execution. Output scripts do not modify input. Model assumptions and caveats in REPORT.md. `SHA256SUMS.txt` covers all research package entries other than itself. No ROM bytes in delivery. All three archived ROMs stay protected.
