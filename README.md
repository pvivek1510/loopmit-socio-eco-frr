# LoopMIT Socio-Economic FRR

Reproducibility files for the study of 18 Indian city pairs for passenger Hyperloop. The input CSVs record the evidence, model assumptions and source provenance.

Run in this directory with Python 3:

```sh
python -m pip install -r requirements.txt
python score.py
python physical_model_checks.py
python shortlist_public_funding.py
python berth_test.py
```

- `score.py` computes baseline scores and tests candidate pools, weights, access and emissions assumptions.
- `physical_model_checks.py` checks journey times, emissions and fare recovery.
- `shortlist_public_funding.py` calculates the shortlisted corridors’ annual operator funding gaps.
- `berth_test.py` runs the illustrative boarding-berth simulation with a fixed random seed.
- `shortlist_service_comparison.csv` records timetable inputs. `shortlist_time_benefit.csv` records the illustrative time-benefit calculation.
