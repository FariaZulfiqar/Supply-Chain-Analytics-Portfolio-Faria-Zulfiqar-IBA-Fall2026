> **Illustrative model built from public information and synthetic data. Not company internal data.**

# Results, scenarios and sensitivity
## Plans
| plan | open_dcs | network_cost_pkr | total_landed_pkr | network_cost_per_pack | landed_cost_per_pack | annual_saving_vs_asis_pkr | service_within_window | expected_on_time | avg_dc_zone_km |
|---|---|---|---|---|---|---|---|---|---|
| As-is | DC-KHI / DC-LHE / DC-ISB / DC-PEW | 14847821.291 | 108208951.291 | 20.723 | 151.024 | 0.0 | 1.0 | 0.963 | 106.934 |
| LP: re-allocate (same 4 DCs) | DC-KHI / DC-LHE / DC-ISB / DC-PEW | 14846493.266 | 108207623.266 | 20.721 | 151.022 | 1328.026 | 1.0 | 0.963 | 106.934 |
| Recommended: Stage 1 | DC-KHI / DC-LHE / DC-ISB | 13818617.595 | 107179747.595 | 19.286 | 149.588 | 1029203.696 | 1.0 | 0.961 | 120.322 |
| MILP optimum | DC-KHI / DC-ISB / DC-MUL | 13092971.575 | 106454101.575 | 18.274 | 148.575 | 1754849.717 | 1.0 | 0.953 | 159.872 |

Re-allocating flows on the same four DCs (LP) saves only PKR 1,328: the as-is zone assignment is already close to least cost. Savings come from the footprint.

## Scenarios (baseline vs improved decision)
| scenario_id | scenario | design | response | economic_cost_pkr | network_cost_pkr | fill_rate | service_within_window | open_dcs |
|---|---|---|---|---|---|---|---|---|
| S0 | Base case | As-is rules | Rules | 108208951.291 | 14847821.291 | 1.0 | 1.0 | DC-KHI / DC-LHE / DC-ISB / DC-PEW |
| S0 | Base case | Recommended: Stage 1 | Flows re-optimised | 107179747.595 | 13818617.595 | 1.0 | 1.0 | DC-KHI / DC-LHE / DC-ISB |
| S0 | Base case | MILP optimum (base) | Flows re-optimised | 106454101.575 | 13092971.575 | 1.0 | 1.0 | DC-KHI / DC-ISB / DC-MUL |
| S0 | Base case | Full redesign for scenario | Footprint and flows re-optimised | 106454101.575 | 13092971.575 | 1.0 | 1.0 | DC-KHI / DC-ISB / DC-MUL |
| S1 | Fuel +15% | As-is rules | Rules | 108636612.089 | 15275482.089 | 1.0 | 1.0 | DC-KHI / DC-LHE / DC-ISB / DC-PEW |
| S1 | Fuel +15% | Recommended: Stage 1 | Flows re-optimised | 107615968.31 | 14254838.31 | 1.0 | 1.0 | DC-KHI / DC-LHE / DC-ISB |
| S1 | Fuel +15% | MILP optimum (base) | Flows re-optimised | 106880853.882 | 13519723.882 | 1.0 | 1.0 | DC-KHI / DC-ISB / DC-MUL |
| S1 | Fuel +15% | Full redesign for scenario | Footprint and flows re-optimised | 106880853.882 | 13519723.882 | 1.0 | 1.0 | DC-KHI / DC-ISB / DC-MUL |
| S2 | Demand +20% | As-is rules | Rules | 128582903.944 | 16592747.944 | 1.0 | 1.0 | DC-KHI / DC-LHE / DC-ISB / DC-PEW |
| S2 | Demand +20% | Recommended: Stage 1 | Flows re-optimised | 127577841.114 | 15587685.114 | 1.0 | 1.0 | DC-KHI / DC-LHE / DC-ISB |
| S2 | Demand +20% | MILP optimum (base) | Capacity breach: zone split-sourced | 126827295.214 | 14837139.214 | 1.0 | 1.0 | DC-KHI / DC-ISB / DC-MUL |
| S2 | Demand +20% | Full redesign for scenario | Footprint and flows re-optimised | 127314341.372 | 15324185.372 | 1.0 | 1.0 | DC-KHI / DC-LHE / DC-PEW |
| S5 | Volume freight discount | As-is rules | Rules | 107907138.237 | 14546008.237 | 1.0 | 1.0 | DC-KHI / DC-LHE / DC-ISB / DC-PEW |
| S5 | Volume freight discount | Recommended: Stage 1 | Flows re-optimised | 106744770.267 | 13383640.267 | 1.0 | 1.0 | DC-KHI / DC-LHE / DC-ISB |
| S5 | Volume freight discount | MILP optimum (base) | Flows re-optimised | 105950167.637 | 12589037.637 | 1.0 | 1.0 | DC-KHI / DC-ISB / DC-MUL |
| S5 | Volume freight discount | Full redesign for scenario | Footprint and flows re-optimised | 105950167.637 | 12589037.637 | 1.0 | 1.0 | DC-KHI / DC-ISB / DC-MUL |
| S3 | Plant outage (Korangi, 1 peak month) | As-is rules | No response | 113878731.767 | 14317700.736 | 0.946 | 1.0 | DC-KHI / DC-LHE / DC-ISB / DC-PEW |
| S3 | Plant outage (Korangi, 1 peak month) | As-is rules | Response: Landhi 2nd shift + pre-built stock | 108879547.758 | 15166516.726 | 1.0 | 1.0 | DC-KHI / DC-LHE / DC-ISB / DC-PEW |
| S3 | Plant outage (Korangi, 1 peak month) | Recommended: Stage 1 | No response | 112730054.729 | 13134756.96 | 0.946 | 1.0 | DC-KHI / DC-LHE / DC-ISB |
| S3 | Plant outage (Korangi, 1 peak month) | Recommended: Stage 1 | Response: Landhi 2nd shift + pre-built stock | 107881259.813 | 14133962.031 | 0.999 | 1.0 | DC-KHI / DC-LHE / DC-ISB |
| S3 | Plant outage (Korangi, 1 peak month) | MILP optimum (base) | No response | 111987397.322 | 12419771.944 | 0.946 | 1.0 | DC-KHI / DC-ISB / DC-MUL |
| S3 | Plant outage (Korangi, 1 peak month) | MILP optimum (base) | Response: Landhi 2nd shift + pre-built stock | 107142946.35 | 13423320.96 | 0.999 | 1.0 | DC-KHI / DC-ISB / DC-MUL |
| S4 | One DC unavailable (worst case, full year) | As-is rules | KHI lost; Rules (revert to Karachi) | 120324771.249 | 17158420.854 | 0.913 | 0.616 | DC-LHE / DC-ISB / DC-PEW |
| S4 | One DC unavailable (worst case, full year) | As-is rules | KHI lost; Response: re-optimise + standby DC-SUK | 110783315.97 | 17422185.97 | 1.0 | 0.744 | DC-LHE / DC-ISB / DC-PEW / DC-SUK |
| S4 | One DC unavailable (worst case, full year) | Recommended: Stage 1 | KHI lost; Design only | 110954829.162 | 17593699.162 | 1.0 | 0.663 | DC-LHE / DC-ISB |
| S4 | One DC unavailable (worst case, full year) | Recommended: Stage 1 | KHI lost; Response: re-optimise + standby DC-SUK | 109823762.288 | 16462632.288 | 1.0 | 0.744 | DC-LHE / DC-ISB / DC-SUK |
| S4 | One DC unavailable (worst case, full year) | MILP optimum (base) | KHI lost; Design only | 129928550.692 | 11986002.675 | 0.783 | 0.69 | DC-ISB / DC-MUL |
| S4 | One DC unavailable (worst case, full year) | MILP optimum (base) | KHI lost; Response: re-optimise + standby DC-SUK | 109939412.196 | 14917313.768 | 0.985 | 0.744 | DC-ISB / DC-MUL / DC-SUK |

Full list of single-DC losses: outputs/dc_loss_matrix.csv.

## Top-five assumption sensitivity
| design | rank | parameter | low_multiplier | high_multiplier | saving_low_pkr | saving_base_pkr | saving_high_pkr |
|---|---|---|---|---|---|---|---|
| MILP optimum (base) | 1 | DC fixed cost (all sites) | 0.7 | 1.3 | 1232849.72 | 1754849.72 | 2276849.72 |
| MILP optimum (base) | 2 | Lahore DC fixed cost | 0.7 | 1.3 | 1250849.72 | 1754849.72 | 2258849.72 |
| MILP optimum (base) | 3 | Peshawar DC fixed cost | 0.7 | 1.3 | 1412849.72 | 1754849.72 | 2096849.72 |
| MILP optimum (base) | 4 | Multan DC fixed cost | 0.7 | 1.3 | 2078849.72 | 1754849.72 | 1430849.72 |
| MILP optimum (base) | 5 | Freight rate | 0.7 | 1.4 | 1750811.98 | 1754849.72 | 1760233.36 |
| Recommended: Stage 1 | 1 | DC fixed cost (all sites) | 0.7 | 1.3 | 687203.7 | 1029203.7 | 1371203.7 |
| Recommended: Stage 1 | 2 | Peshawar DC fixed cost | 0.7 | 1.3 | 687203.7 | 1029203.7 | 1371203.7 |
| Recommended: Stage 1 | 3 | Freight rate | 0.7 | 1.4 | 1067247.78 | 1029203.7 | 978478.26 |
| Recommended: Stage 1 | 4 | Demand volume | 0.6 | 1.2 | 1074625.43 | 1029203.7 | 1005062.83 |
| Recommended: Stage 1 | 5 | Road circuity 1.10-1.40 | 0.92 | 1.17 | 1039771.5 | 1029203.7 | 1008068.1 |

## What reverses the footprint
| parameter | direction | first_multiplier_that_changes_footprint | new_footprint | tested_to |
|---|---|---|---|---|
| DC fixed cost (all sites) | decrease | - | no change in tested range | 0.25 |
| DC fixed cost (all sites) | increase | - | no change in tested range | 3.0 |
| Lahore DC fixed cost | decrease | 0.7 | DC-KHI / DC-LHE / DC-PEW | 0.25 |
| Lahore DC fixed cost | increase | - | no change in tested range | 3.0 |
| Multan DC fixed cost | decrease | - | no change in tested range | 0.25 |
| Multan DC fixed cost | increase | 1.5 | DC-KHI / DC-LHE / DC-PEW | 3.0 |
| Peshawar DC fixed cost | decrease | 0.6 | DC-KHI / DC-LHE / DC-PEW | 0.25 |
| Peshawar DC fixed cost | increase | - | no change in tested range | 3.0 |
| Freight rate | decrease | - | no change in tested range | 0.25 |
| Freight rate | increase | - | no change in tested range | 3.0 |
| Handling cost | decrease | - | no change in tested range | 0.25 |
| Handling cost | increase | - | no change in tested range | 3.0 |
| Holding rate 16%-28% | decrease | - | no change in tested range | 0.25 |
| Holding rate 16%-28% | increase | - | no change in tested range | 3.0 |
| Road circuity 1.10-1.40 | decrease | - | no change in tested range | 0.25 |
| Road circuity 1.10-1.40 | increase | - | no change in tested range | 3.0 |
| Demand variability | decrease | - | no change in tested range | 0.25 |
| Demand variability | increase | - | no change in tested range | 3.0 |
| Fuel price | decrease | - | no change in tested range | 0.25 |
| Fuel price | increase | - | no change in tested range | 3.0 |
| Demand volume (capacity fixed) | decrease | 0.6 | DC-KHI / DC-PEW / DC-MUL | 0.25 |
| Demand volume (capacity fixed) | increase | 1.2 | DC-KHI / DC-LHE / DC-PEW | 1.2 |
| Business scale (demand and capacity together) | decrease | 0.5 | infeasible | 0.25 |
| Business scale (demand and capacity together) | increase | 7.0 | DC-KHI / DC-LHE / DC-ISB / DC-MUL | 10.0 |

## Trade-offs and risks
- Fewer DCs: lower fixed cost, longer last leg (107 km as-is, 120 km Stage 1, 160 km optimum) and slightly lower expected on-time.
- Resilience: fewer DCs leave fewer fallbacks. Loss of Karachi is the worst case for the three-DC designs.
- Stage 1 rule is managerial, not purely mathematical: Karachi + Lahore + Peshawar is cheaper than Stage 1 on assumed costs, but it closes the Islamabad site, a real Abbott warehouse whose shared cost may not be released.

## BOM v1.0 linkage
| measure | value | unit | basis |
|---|---|---|---|
| Tablets per pack | 30.0 | tablets | BOM v1.0 |
| Core + coating mass per tablet | 1018.2 | mg | DERIVED from BOM v1.0 |
| Gross shipped mass per pack | 0.0745 | kg | DERIVED (tablets) + ASSUMED (packaging mass) |
| Chargeable mass per pack | 0.125 | kg | max(gross, volumetric 0.5 L x 250 kg/m3) |
| Packs per shipper carton | 48.0 | packs | ASSUMED |
| Packs per tonne (gross) | 13414.536 | packs | DERIVED |
| Planning-year gross tonnage | 53.4123 | tonnes | DERIVED |
| Planning-year chargeable tonnage | 89.5626 | tonnes | DERIVED |
| Peak month shipper cartons | 1543.4792 | cartons | DERIVED |

Material check for the outage pre-build and peak month (BOM v1.0 net requirement incl. scrap):
| component_id | component | uom | lead_time_days | peak_month_requirement | outage_prebuild_12000_packs |
|---|---|---|---|---|---|
| M08 | HDPE bottle 30-tablet | each | 10.0 | 75215.2 | 12182.7 |
| M09 | Cap with induction seal | each | 10.0 | 75215.2 | 12182.7 |
| M10 | Printed carton + leaflet | each | 12.0 | 74835.4 | 12121.2 |
| M07 | Film-coating premix | kg | 35.0 | 72.5 | 11.7 |
| M01 | B-vitamin blend (B1,B2,B6,B12,niacinamide,Ca-pantothenate,folic acid) | kg | 45.0 | 394.0 | 63.8 |
| M02 | Ascorbic acid, coated (Vitamin C) | kg | 40.0 | 1145.7 | 185.6 |
| M03 | Vitamin E acetate powder 50% (30 IU/tablet) | kg | 45.0 | 137.5 | 22.3 |
| M04 | Zinc sulfate monohydrate | kg | 14.0 | 226.8 | 36.7 |
| M05 | Microcrystalline cellulose (filler/binder) | kg | 21.0 | 340.2 | 55.1 |
| M06 | Magnesium stearate (lubricant) | kg | 21.0 | 18.1 | 2.9 |

Material availability is checked here, not constrained inside the optimiser. The longest lead time is 45 days, so pre-build materials should be ordered in December 2026 to be ready for Ramadan 2027 (expected from about early February).
