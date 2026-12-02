# Limitations
- All operational data are synthetic; conclusions illustrate method, not ABOT performance.
- Single simulation seed (42): results are one realisation; non-monotone cells in the sensitivity grid reflect disruption timing. Run multiple seeds before relying on any number.
- BOM is illustrative; strengths are from public listings that differ slightly; excipients, overages and supply forms are assumed.
- Savings are dominated by avoided shortage cost, which uses an assumed margin (PKR 158/pack) and delay penalty; with shortage excluded, the policies cost about the same.
- Demand is a single-SKU model; no cross-SKU line scheduling, batch-size constraints, expiry-driven FEFO at DCs, or regulatory holds beyond a 3-day QA lag.
- Normal-demand safety stock and EOQ fail for intermittent items (M11 handled with Poisson), perishable items (shelf-life cap only), and when demand and lead time are correlated (here disruptions raise lead time independently of demand). The improved policy is calibrated on 12 months that already contain one supplier disruption, which inflates lead-time variance for M01.
- Production demand for materials depends on the finished-goods policy (dependent demand), so material statistics from the baseline understate lumpiness if FG lot sizes grow.
- Scenario 'improved' parameters are re-planned analytically using the stressed assumptions (management responds); the baseline is left unchanged.
- Power Query connections and PivotTables must be created in desktop Excel; KPI_SUMIFS reproduces them with formulas.
