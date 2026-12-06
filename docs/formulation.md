> **Illustrative model built from public information and synthetic data. Not company internal data.**

# Model formulation
Sets: plants p (2), DC sites j (6), zones k (13). Planning year Dec 2025 - Nov 2026.

## As-is dispatch rules
- R1 four DCs stock Surbex-Z (KHI, LHE, ISB, PEW).
- R2 each zone is served by its Assignment 1 regional DC.
- R3 if that DC is lost the zone moves to Karachi (to Lahore if Karachi is lost).
- R4 Korangi supplies; Landhi takes its contract minimum plus any overflow.
- R5 demand above peak DC or plant capacity is unmet.
- Shipment history: three order lines per distributor per week; weekly lot-for-lot replenishment, about 5% of trips from Landhi.

## Transportation LP (fixed footprint)
min Σ (v_p + f_pj) x_pj + Σ (h_j + g_jk) z_jk
- Σ_j z_jk = D_k (demand); Σ_p x_pj = Σ_k z_jk (flow balance)
- φ Σ_j x_pj ≤ 12 Cap_p; Σ_j x_pj ≥ 12 Min_p
- φ Σ_k z_jk ≤ 12 Thr_j; z_jk = 0 if the lane breaches the zone window; x, z ≥ 0
- φ = peak month / average month = 1.241

## Location-allocation MILP
Adds o_j ∈ {0,1} (open) and y_jk ∈ {0,1} (single sourcing):

min Σ (v_p + f_pj) x_pj + Σ (h_j + g_jk) D_k y_jk + Σ (12 F_j + H̃_j) o_j
- Σ_j y_jk = 1; y_jk ≤ o_j; φ Σ_k D_k y_jk ≤ 12 Thr_j o_j; plus the LP supply constraints.
- H̃_j is a linear estimate of holding cost. Exact safety stock is concave (square root), so the MILP result is **verified by solving every one of the 63 DC subsets and costing each exactly**.
- Volume-discount scenario adds a binary per primary lane.
- Disruptions allow unmet demand (penalty = lost margin) and out-of-window service (soft penalty).
- Single-DC-loss response, identical for every design: re-optimise and activate the best one unused site as a standby.
- Solver: PuLP 2.9 with CBC, relative gap 0.02% on network cost, 3-second limit per solve. The constant production base is left out of the objective.

## Inventory link (Assignment 1)
SS_j = z sqrt(L_j σ_j² + d_j² σ_L²); σ_j² = Σ zone variances (A1 pool variance split by demand share). Cycle stock Q/2 with Q = min(EOQ, 12 days), rounded up to 100. Holding = (Q/2 + SS) x 130 x 22%. Candidate Multan uses Lahore lead time; Sukkur uses Karachi.
The network plan assumes the Assignment 1 **recommended** inventory policy; the shipment history reflects the **current** policy (hence short shipments).

## Freight, lead time, service
Rate/pack = terminal charge + tariff/t-km x 0.125/1000 x road km. Fuel: rate x (1 + 0.45 x (fuel multiplier - 1)). Road km = haversine x 1.2. Lead days = 1 + ceil(km/400). Expected on-time uses the generator's assumed delay probability and is not observed performance.
