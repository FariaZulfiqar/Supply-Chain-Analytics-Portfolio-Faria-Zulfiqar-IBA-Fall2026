"""KPI catalogue (formula, grain, filters, exclusions, double-counting risk)."""
import pandas as pd
from params import OUT
K=[("Network cost (PKR/yr)","primary freight + secondary freight + handling + DC fixed + inventory holding","plan x year","Planning year Dec-2025 to Nov-2026","Production, order cost, minimum charges, one-off costs","Do not add safety-stock value on top of holding cost"),
("Total landed cost (PKR/yr)","production + network cost","plan x year","Planning year","Taxes, trade margin","Production is counted once at the plant, not again at the DC"),
("Network cost per pack","network cost / packs served","plan x year","Served packs only","Unmet demand","Do not average per-lane ratios"),
("Economic cost","total landed cost + unmet packs x PKR 288 (revenue forgone)","scenario x design","Scenarios with unmet demand","Backorder recovery","Equals landed cost when nothing is unmet"),
("Annual saving vs as-is","as-is network cost - plan network cost","plan x year","Same demand and rates","One-off exit/set-up cost (shown separately)","Compare like-for-like assumptions only"),
("Freight cost per tonne-km","SUM(freight PKR) / SUM(chargeable tonnes x road km)","lane x month","Dashboard filters","In-transit rows included (freight is incurred)","Ratio of sums, never mean of ratios; chargeable (volumetric) not gross weight"),
("On-time %","delivered shipments with delivered_date <= promised_date / delivered shipments","shipment","Delivered only","In-transit (open) rows","Primary and secondary shown separately: same packs move on both"),
("In-full %","delivered shipments with shipped >= ordered and damage <= max(1, 1% of ordered) / delivered","shipment","Delivered only","In-transit rows","Short shipments reflect Assignment-1 current inventory policy"),
("OTIF %","delivered shipments that are on time AND in full / delivered","shipment","Delivered only","In-transit rows","Not the product of the two percentages"),
("Primary fleet utilisation","packs shipped / (trips x 8,000)","lane x month","Primary echelon","Secondary part-load drops","Capacity counted once per trip"),
("DC utilisation","annual DC throughput / (12 x monthly capacity); peak = x peak factor","DC x year","Open DCs","Closed DCs","Throughput = outbound only (do not add inbound)"),
("Plant utilisation","plant dispatch / capacity","plant x year","-","Other products on the line","Capacity is Surbex-Z line time only (ASSUMED)"),
("Service coverage","demand within the zone's service window / total demand","plan x year","-","-","Demand-weighted, not zone count"),
("Expected on-time (plan)","demand-weighted modelled probability of delivery within window","plan","Secondary leg","Stock availability","A model assumption, not observed performance"),
("Fill rate (scenario)","served packs / demand","scenario x design","-","-","Differs from Assignment-1 daily fill rate (annual network view)"),
("Safety stock (packs)","Z x SQRT(L x sigma_d^2 + d^2 x sigma_L^2), pooled by DC","DC","Open DCs","Plant stock","Variances add across zones; standard deviations do not"),
("Shipments (count)","COUNT of shipment_id","shipment","Dashboard filters","-","Primary rows are replenishment trips, secondary are distributor drops: never add packs across echelons"),
("Fixed-cost exposure","12 x monthly fixed cost of open DCs","plan","-","Lease break penalties beyond ASSUMED exit cost","Product-allocated share only")]
def main():
    pd.DataFrame([(a,b,c,f"Filters: {d}. Excludes: {e}",f) for a,b,c,d,e,f in K],columns=["KPI","Formula","Grain","Filters_and_exclusions","Double_counting_risk"]).to_csv(OUT/"kpi_catalogue.csv",index=False)
if __name__=="__main__": main()
