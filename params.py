"""Shared parameters. Tags: REAL (public, see docs/evidence_pack.md), ASSUMED, DERIVED, SYNTHETIC."""
import numpy as np
SEED=42
START="2023-12-01"; DAYS=1096          # 2023-12-01 .. 2026-11-30 (36 months)
TRAIN_END=366                           # first 12 months = calibration window (no look-ahead)
LABEL="Illustrative model built from public information and synthetic data. Not company internal data."
BOM_VERSION="1.0"; FG="SBZ30"; TAB_PER_PACK=30   # REAL: 30-tablet pack
PRICE_TRADE=288.0      # ASSUMED net trade price PKR/pack (REAL retail ~PKR 400; trade = 72% of retail)
FG_COST=130.0          # ASSUMED standard cost/pack (materials roll-up ~PKR 100 + conversion ~30)
MARGIN=PRICE_TRADE-FG_COST
H_RATE=0.22            # ASSUMED annual holding rate, range 0.16-0.28
BLOCK_COST=60.0        # ASSUMED PKR per bottle of delayed production
EMERG_PREMIUM=0.35     # ASSUMED expedite premium on emergency buys
CAP=3600               # ASSUMED line capacity packs/working day (≈60% utilisation at base demand)
LOST_FRAC=0.6          # ASSUMED share of unmet FG demand lost (rest backordered)
DCS=[("DC-KHI","Karachi DC","Sindh",700,1),("DC-LHE","Lahore DC","Punjab",650,2),
     ("DC-ISB","Islamabad DC","Punjab/ICT",300,2),("DC-PEW","Peshawar DC","KP",200,3)]  # mean demand/day ASSUMED
# id,name,class,uom,qty/tablet (mg; each for packaging),scrap,cost PKR/uom,supplier,origin,promisedLT,reliability ratio,LT cv,MOQ,lot,criticality,shelf days,order cost,store
MATS=[
("M01","B-vitamin blend (B1,B2,B6,B12,niacinamide,Ca-pantothenate,folic acid)","Imported API/premix","kg",170.162,0.04,6000,"S01","Import (EU/China)",45,1.15,0.22,25,25,"High",365,12000,"PLANT-RM"),
("M02","Ascorbic acid, coated (Vitamin C)","Imported API/premix","kg",500.0,0.03,1350,"S02","Import (China)",40,1.12,0.20,500,25,"High",730,12000,"PLANT-RM"),
("M03","Vitamin E acetate powder 50% (30 IU/tablet)","Imported API/premix","kg",60.0,0.03,4200,"S03","Import (EU)",45,1.12,0.20,50,25,"Medium",730,12000,"PLANT-RM"),
("M04","Zinc sulfate monohydrate","Local excipient/mineral","kg",100.0,0.02,950,"S04","Local distributor",14,1.10,0.15,100,25,"Medium",1095,3500,"PLANT-RM"),
("M05","Microcrystalline cellulose (filler/binder)","Local excipient/mineral","kg",150.0,0.02,720,"S05","Local distributor",21,1.10,0.15,200,25,"Low",1095,3500,"PLANT-RM"),
("M06","Magnesium stearate (lubricant)","Local excipient/mineral","kg",8.0,0.02,1150,"S05","Local distributor",21,1.10,0.15,25,25,"Low",1095,3500,"PLANT-RM"),
("M07","Film-coating premix","Imported API/premix","kg",30.0,0.08,3900,"S06","Import (EU/India)",35,1.12,0.20,50,25,"Medium",730,12000,"PLANT-RM"),
("M08","HDPE bottle, 30-tablet","Packaging","each",1.0,0.015,14.0,"S07","Local converter",10,1.10,0.12,20000,5000,"High",1825,3500,"PLANT-PM"),
("M09","Cap with induction seal liner","Packaging","each",1.0,0.015,6.5,"S07","Local converter",10,1.10,0.12,20000,5000,"High",1825,3500,"PLANT-PM"),
("M10","Printed carton + leaflet","Packaging","each",1.0,0.01,11.0,"S08","Local printer",12,1.12,0.15,10000,2500,"High",1095,3500,"PLANT-PM"),
("M11","Tablet press punch & die set (MRO)","MRO spare (intermittent)","each",0,0.0,480000,"S09","OEM import",60,1.15,0.25,1,1,"High",3650,25000,"PLANT-MRO"),
]
def per_pack(m):   # gross usage per FG pack in material UOM
    return m[4]*TAB_PER_PACK*1e-6 if m[3]=="kg" else m[4]
SUPPLIERS={"S01":"Vitamin Blend Supplier A (synthetic)","S02":"Ascorbic Acid Supplier B (synthetic)","S03":"Vitamin E Supplier C (synthetic)",
"S04":"Mineral Distributor D (synthetic)","S05":"Excipient Distributor E (synthetic)","S06":"Coating Premix Supplier F (synthetic)",
"S07":"Plastic Converter G (synthetic)","S08":"Carton Printer H (synthetic)","S09":"Press Tooling OEM I (synthetic)"}
PUNCH_LIFE=7.0e6; PUNCH_CV=0.12          # ASSUMED tablets per punch/die set
def D(date): return int((np.datetime64(date)-np.datetime64(START))/np.timedelta64(1,"D"))
DISRUPT=[("S01",D("2024-08-20"),D("2024-10-05"),25),("S02",D("2025-03-01"),D("2025-04-15"),20),
         ("S01",D("2025-08-10"),D("2025-09-20"),28),("S07",D("2025-06-01"),D("2025-06-25"),10),
         ("S06",D("2026-02-01"),D("2026-03-10"),22)]
EXTRA_DISRUPT=[("S01",D("2026-01-10"),D("2026-03-10"),30),("S02",D("2026-01-10"),D("2026-03-10"),30)]  # scenario only
OBSOLETE_DAY=D("2025-06-01")   # carton artwork/regulatory label change
