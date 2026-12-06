"""Single source of every hand-set parameter. Tags: REAL / DERIVED / ASSUMED / SYNTHETIC (see docs/assumptions_register.csv)."""
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
DATA=ROOT/"data"; UP=DATA/"upstream_assignment1"; OUT=ROOT/"outputs"
SEED=42
LABEL="Illustrative model built from public information and synthetic data. Not company internal data."
REPO="https://github.com/FariaZulfiqar/Supply-Chain-Analytics-Portfolio-Faria-Zulfiqar-IBA-Fall2026"
GITHUB=REPO+"/tree/main/03-Network"
SKU="SBZ30"; BOM_VERSION="1.0"
SHIP_START="2024-12-01"; END="2026-11-30"           # 24 months of shipments
PLAN_START="2025-12-01"                              # planning year = latest 12 months

# --- pack conversions (BOM v1.0 tablet mass is DERIVED; packaging masses ASSUMED)
TABLETS=30; CORE_MG=988.2; COAT_MG=30.0
BOTTLE_G=22.0; CAP_G=5.0; CARTON_G=12.0; SHIPPER_SHARE_G=5.0
PACK_GROSS_KG=(TABLETS*(CORE_MG+COAT_MG)/1000+BOTTLE_G+CAP_G+CARTON_G+SHIPPER_SHARE_G)/1000
PACK_M3=0.0005; VOLUMETRIC_KG_PER_M3=250
CHARGE_KG=max(PACK_GROSS_KG,PACK_M3*VOLUMETRIC_KG_PER_M3)   # chargeable kg per pack
PACKS_PER_SHIPPER=48

# --- geography (approximate city coordinates)
CIRCUITY=1.20; KM_PER_DAY=400; PROCESS_DAYS=1
# id, name, type, city, region, lat, lon, status, tag, note
PLANTS=[("PLT-KOR","Korangi plant","plant","Karachi","Sindh",24.836,67.130,"existing","REAL site / ASSUMED Surbex-Z line","Plot 13, Sector 20, Korangi Industrial Area (ABOT Annual Report 2025)"),
        ("PLT-LAN","Landhi plant","plant","Karachi","Sindh",24.853,67.215,"existing","REAL site / ASSUMED backup line","Hyderabad Road, Landhi (ABOT Annual Report 2025)")]
IMPORTS=[("IMP-PQ","Port Qasim","import_point","Karachi","Sindh",24.780,67.340,"upstream only","REAL location / ASSUMED usage","Imported vitamin inputs; raw materials are procurement flows, not distributed here")]
DCS=[("DC-KHI","Karachi DC","dc","Karachi","Sindh",24.880,67.080,"existing","ASSUMED (carried from Assignment 1; no Karachi warehouse listed in AR 2025)",""),
     ("DC-LHE","Lahore DC","dc","Lahore","Punjab",31.390,74.190,"existing","REAL warehouse / ASSUMED Surbex-Z role","16 km Shahpur Kanjran, Multan Road (AR 2025)"),
     ("DC-ISB","Islamabad DC","dc","Islamabad","ICT",33.660,73.040,"existing","REAL warehouse / ASSUMED Surbex-Z role","Plot 136, Street 9, I-10/3 (AR 2025)"),
     ("DC-PEW","Peshawar DC","dc","Peshawar","KP",34.010,71.580,"existing","ASSUMED (AR 2025 lists a sales office, not a warehouse)","Carried from Assignment 1"),
     ("DC-MUL","Multan DC","dc","Multan","Punjab",30.180,71.520,"candidate","REAL warehouse / candidate for Surbex-Z","Khanewal Road (AR 2025)"),
     ("DC-SUK","Sukkur DC","dc","Sukkur","Sindh",27.705,68.857,"candidate","SPECULATIVE candidate location","Not a known Abbott site")]
EXISTING=["DC-KHI","DC-LHE","DC-ISB","DC-PEW"]
# zone id, name, province, lat, lon, parent (Assignment-1 DC demand pool), share of that pool, service window days, distributors
ZONES=[("Z-KHI","Karachi","Sindh",24.930,67.060,"DC-KHI",0.68,2,9),("Z-HYD","Hyderabad","Sindh",25.396,68.357,"DC-KHI",0.14,2,4),
       ("Z-SUK","Sukkur-Larkana","Sindh",27.700,68.860,"DC-KHI",0.11,3,3),("Z-QTA","Quetta","Balochistan",30.180,66.975,"DC-KHI",0.07,3,2),
       ("Z-LHE","Lahore","Punjab",31.520,74.360,"DC-LHE",0.40,2,9),("Z-GUJ","Gujranwala-Sialkot","Punjab",32.190,74.190,"DC-LHE",0.18,2,5),
       ("Z-FSD","Faisalabad","Punjab",31.420,73.090,"DC-LHE",0.19,2,5),("Z-MUL","Multan","Punjab",30.200,71.470,"DC-LHE",0.14,2,4),
       ("Z-BWP","Bahawalpur-RYK","Punjab",29.395,71.683,"DC-LHE",0.09,2,3),
       ("Z-RWP","Rawalpindi-Islamabad","Punjab/ICT",33.600,73.050,"DC-ISB",0.76,2,6),("Z-HAZ","Abbottabad-Hazara","KP",34.150,73.220,"DC-ISB",0.24,2,2),
       ("Z-PEW","Peshawar","KP",34.015,71.575,"DC-PEW",0.62,2,4),("Z-MRD","Mardan-Swat","KP",34.200,72.040,"DC-PEW",0.38,2,3)]

# --- supply (ASSUMED capacities; Korangi 3,600 packs/day carried from Assignment 1)
WORKDAYS=26
SUPPLY={"PLT-KOR":dict(cap_month=3600*WORKDAYS,var_cost=130.0,min_month=30000),
        "PLT-LAN":dict(cap_month=1000*WORKDAYS,var_cost=136.0,min_month=3000)}

# --- DC economics: fixed cost is the share allocated to Surbex-Z space and staff, PKR/month (ASSUMED)
#            fixed/month, handling PKR/pack, throughput cap packs/month, storage cap packs
DC_COST={"DC-KHI":(150000,2.4,45000,60000),"DC-LHE":(140000,2.5,48000,60000),"DC-ISB":(125000,2.7,32000,45000),
         "DC-PEW":(95000,2.8,15000,30000),"DC-MUL":(90000,2.5,26000,35000),"DC-SUK":(80000,2.9,15000,25000)}
# --- freight (ASSUMED; base = fuel index 1.00 at diesel PKR 340/L, REAL on 2 Dec 2026)
DIESEL_PKR_L=340.0; FUEL_SHARE=0.45
PRIMARY_TKM=60.0; SECONDARY_TKM=90.0       # PKR per chargeable tonne-km, temperature-controlled part load
PRIMARY_TERMINAL=0.60; SECONDARY_DROP=1.10  # fixed PKR/pack per lane
PRIMARY_MIN=6000.0; SECONDARY_MIN=250.0     # minimum charge per trip / per drop
PRIMARY_TRUCK_PACKS=8000; SECONDARY_VAN_PACKS=3000
DISCOUNT_RATE=0.12; DISCOUNT_THRESHOLD=200000   # packs per primary lane per year (scenario only)
# --- inventory (carried from Assignment 1)
FG_COST=130.0; H_RATE=0.22; Z98=2.0537; LOST_MARGIN=158.0
Q_M2={"DC-KHI":9000,"DC-LHE":8200,"DC-ISB":3800,"DC-PEW":2600}
PEAK_FACTOR_NOTE="peak month / average month, DERIVED from planning-year demand"
