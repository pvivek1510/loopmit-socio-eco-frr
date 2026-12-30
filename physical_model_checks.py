"""Recalculate central numerical checks in main.tex; no network access needed."""
import math
import pandas as pd
x=pd.read_csv('evidence_scoring_sheet.csv').set_index('corridor')
capex_inr_per_km=352*10_000_000
annuity=.08/(1-(1+.08)**-30)
fixed_per_km=capex_inr_per_km*(annuity+.015)
energy_fare=.042*7
annual_break_even=fixed_per_km/(4.4-energy_fare)
print('annual break-even both directions',round(annual_break_even))
for name in ['Bengaluru–Hyderabad','Ahmedabad–Delhi']:
 r=x.loc[name];annual=r.demand_observed_annual_both_directions
 print(name, 'air journeys',int(annual),'30% capture',round(.30*annual),
       'time saving min',round(r.time_modelled_saved_minutes,2),
       'cost-recovery fare INR/pkm',round(fixed_per_km/(.30*annual)+energy_fare,2),
       'air-market ratio',round(annual_break_even/annual,2))
assert math.isclose(annual_break_even,89_009_392.4801,abs_tol=1)
assert math.isclose(x.loc['Ahmedabad–Delhi','environment_modelled_avoided_operating_co2_kt_30pct_air_capture'],74.093403,abs_tol=.001)
# Published design comparisons are different configurations, not Indian observations.
reference_low_wh=43.71       # Radeck et al. 2024, Table 7
promoter_low_wh=42.0          # Hardt preliminary specification
hirde_high_wh=707.0/3.6      # Hirde et al. 2023, kJ to Wh
print('low-case difference relative to independent design %',round(100*abs(reference_low_wh-promoter_low_wh)/reference_low_wh,2))
print('high-case published conversion Wh/pkm',round(hirde_high_wh,2))
assert abs(reference_low_wh-promoter_low_wh)/reference_low_wh < .05
assert abs(hirde_high_wh-196)<0.5
