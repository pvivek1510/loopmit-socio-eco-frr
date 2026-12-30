"""Compare operator funding gaps using the report's baseline assumptions."""
import csv
from pathlib import Path

root = Path(__file__).resolve().parent
with (root / "evidence_scoring_sheet.csv").open() as source:
    demand = {row["corridor"]: int(row["demand_observed_annual_both_directions"])
              for row in csv.DictReader(source)}
with (root / "corridor_distances.csv").open() as source:
    distance = {row["corridor"]: float(row["km"]) for row in csv.DictReader(source)}

capital_per_km = 352
recovery = 0.08 / (1 - 1.08 ** -30)
maintenance = 0.015
capture = 0.30
margin_per_passenger_km = 4.4 - 0.042 * 7
with (root / "shortlist_public_funding.csv").open("w", newline="") as output:
    writer = csv.writer(output)
    writer.writerow(["corridor", "route_km", "upfront_capital_crore_inr",
                     "annual_gap_with_capital_crore_inr",
                     "annual_gap_if_capital_is_publicly_funded_crore_inr"])
    for corridor in ["Ahmedabad–Delhi", "Hyderabad–Mumbai"]:
        length = 1.15 * distance[corridor]
        capital = capital_per_km * length
        annual_contribution = capture * demand[corridor] * margin_per_passenger_km * length / 10**7
        maintenance_gap = capital * maintenance - annual_contribution
        writer.writerow([corridor, f"{length:.2f}", f"{capital:.2f}",
                         f"{maintenance_gap + capital * recovery:.2f}", f"{maintenance_gap:.2f}"])
