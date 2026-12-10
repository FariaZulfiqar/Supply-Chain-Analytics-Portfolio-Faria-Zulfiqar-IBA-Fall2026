"""Every hand-set parameter of the Milestone 4 model.
Provenance tags: REAL (public source, see docs/evidence_pack.md), DERIVED, ASSUMED, SYNTHETIC (seed 42)."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA, UP, OUT, BOMDIR = ROOT/"data", ROOT/"data"/"upstream_m2", ROOT/"outputs", ROOT/"00_BOM"
DOCS, DASH, SHOTS, XL = ROOT/"docs", ROOT/"dashboards", ROOT/"screenshots", ROOT/"excel"
SEED = 42
LABEL = "Illustrative model built from public information and synthetic data. Not company internal data."
STUDENT, ERP = "Faria Zulfiqar", "28774"
REPO = "https://github.com/FariaZulfiqar/Supply-Chain-Analytics-Portfolio-Faria-Zulfiqar-IBA-Fall2026"
SKU, BOM_ID, BOM_VERSION = "SBZ30", "BOM-SBZ30-1.1", "1.1"
SITE_ID = "PLT-KOR"
START, CUTOFF = pd.Timestamp("2024-12-01"), pd.Timestamp("2026-11-30")
N_PO_LINES = 10_000
GST_GOODS, SST_SERVICES = 0.18, 0.15      # 18% REAL standard rate; 15% Sindh services rate ASSUMED
LOST_MARGIN_PACK = 158.0                  # PKR, carried from Milestone 2
HOLDING = 0.22                            # carried from Milestone 2

# USD/PKR monthly anchor points (path ASSUMED; Nov-2026 level 276.65 REAL, SBP mark-to-market 10 Nov 2026)
FX_USD = {"2024-11":278.0,"2025-03":280.0,"2025-07":284.5,"2025-10":281.2,"2026-01":280.0,"2026-05":278.8,"2026-11":276.65}
FX_EUR = {"2024-11":295.0,"2025-03":303.0,"2025-07":332.0,"2025-10":328.0,"2026-01":327.0,"2026-05":325.0,"2026-11":320.0}

# direct materials: releases per month, promised lead days, alternate supplier, alternate share (current practice)
DIRECT = {"M01":(5,45,"S10",0.05),"M02":(5,40,"S11",0.10),"M03":(4,45,"S12",0.00),"M04":(4,14,"S13",0.15),
          "M05":(4,21,"S14",0.10),"M06":(0.5,21,"S14",0.00),"M07":(2,35,"S15",0.00),
          "M08":(9,10,"S16",0.20),"M09":(9,10,"S16",0.20),"M10":(9,12,"S17",0.15),"M11":(0.25,60,"S18",0.00)}

# supplier: id -> (name, category, country, currency, terms_days, delay_ratio, delay_cv, reject_prob, partial_prob, discount_miss, price_error, response_days, price_factor)
SUP = {
"S01":("Vitamin Blend Supplier A","Imported API/premix","China","USD",60,1.01,.20,.035,.14,.10,.03,7,1.00),
"S02":("Ascorbic Acid Supplier B","Imported API/premix","China","USD",60,.94,.18,.025,.08,.08,.02,6,1.00),
"S03":("Vitamin E Supplier C","Imported API/premix","Germany","EUR",60,.93,.18,.015,.12,.05,.02,5,1.00),
"S04":("Mineral Distributor D","Local excipient/mineral","Pakistan","PKR",45,.86,.18,.030,.08,.12,.03,5,1.00),
"S05":("Excipient Distributor E","Local excipient/mineral","Pakistan","PKR",45,.84,.16,.018,.07,.10,.02,4,1.00),
"S06":("Coating Premix Supplier F","Imported API/premix","India/EU hub","USD",60,.96,.20,.022,.10,.07,.03,8,1.00),
"S07":("Plastic Converter G","Packaging","Pakistan","PKR",30,.90,.16,.045,.18,.18,.04,4,1.00),
"S08":("Carton Printer H","Packaging","Pakistan","PKR",30,.92,.20,.060,.12,.14,.05,3,1.00),
"S09":("Press Tooling OEM I","MRO spares","Germany","EUR",30,.95,.15,.010,.00,.00,.02,10,1.00),
"S10":("Vitamin Blend Alternate J","Imported API/premix","Switzerland","EUR",45,.86,.13,.012,.05,.04,.01,4,1.085),
"S11":("Ascorbic Acid Alternate K","Imported API/premix","China","USD",45,.92,.22,.040,.10,.08,.03,9,0.985),
"S12":("Vitamin E Alternate L","Imported API/premix","China","USD",45,.92,.22,.035,.09,.06,.03,9,0.965),
"S13":("Mineral Alternate M","Local excipient/mineral","Pakistan","PKR",30,.82,.15,.022,.06,.06,.02,4,1.04),
"S14":("Excipient Alternate N","Local excipient/mineral","Pakistan","PKR",30,.85,.16,.020,.06,.08,.02,5,1.035),
"S15":("Coating Alternate O","Imported API/premix","United Kingdom","USD",45,.88,.14,.012,.05,.04,.02,5,1.09),
"S16":("Plastic Alternate P","Packaging","Pakistan","PKR",45,.83,.13,.022,.07,.06,.02,3,1.045),
"S17":("Carton Alternate Q","Packaging","Pakistan","PKR",45,.85,.15,.030,.07,.07,.02,3,1.05),
"S18":("Tooling Alternate R","MRO spares","India","USD",30,1.05,.25,.050,.00,.05,.03,12,0.88),
}
def _fill(ids, cat, rows):
    for i,(nm,country,cur,terms,ratio,rej) in zip(ids,rows):
        SUP[i]=(nm,cat,country,cur,terms,ratio,.22,rej,.07,.09,.025,6,1.0)
_fill([f"S{i}" for i in range(19,31)],"MRO spares",[
 ("Pharma Machinery OEM 1","Germany","EUR",30,.96,.012),("Pharma Machinery OEM 2","Italy","EUR",45,1.02,.018),
 ("Filling Line OEM 3","China","USD",30,1.06,.040),("Instrumentation OEM 4","USA","USD",30,.94,.010),
 ("Karachi Engineering Works 1","Pakistan","PKR",30,.86,.045),("Karachi Engineering Works 2","Pakistan","PKR",30,.95,.055),
 ("Industrial Bearings Trader","Pakistan","PKR",30,.80,.020),("Electrical & Automation House","Pakistan","PKR",45,.84,.022),
 ("HVAC Parts Supplier","Pakistan","PKR",30,.90,.030),("Pneumatics Distributor","Pakistan","PKR",45,.82,.018),
 ("Water Systems Vendor","Pakistan","PKR",45,.92,.025),("General Hardware Store","Pakistan","PKR",30,.78,.035)])
_fill([f"S{i}" for i in range(31,39)],"Plant consumables",[
 ("Safety & Gowning Supplier 1","Pakistan","PKR",30,.82,.020),("Hygiene Chemicals Supplier","Pakistan","PKR",30,.84,.015),
 ("Corrugated Box Maker","Pakistan","PKR",45,.90,.040),("Film & Tape Converter","Pakistan","PKR",45,.86,.030),
 ("Filter Media Distributor","Pakistan","PKR",30,.88,.018),("Label & Ribbon Supplier","Pakistan","PKR",30,.84,.025),
 ("General Stores Trader","Pakistan","PKR",30,.80,.030),("Gowning Alternate Supplier","Pakistan","PKR",45,.95,.035)])
_fill([f"S{i}" for i in range(39,46)],"Lab consumables",[
 ("Analytical Reagent Importer 1","Germany","EUR",45,.97,.008),("Chromatography Supplier 2","USA","USD",30,.95,.010),
 ("Microbiology Media Importer","United Kingdom","USD",45,1.00,.018),("Karachi Lab Supplies 1","Pakistan","PKR",30,.84,.022),
 ("Karachi Lab Supplies 2","Pakistan","PKR",30,.90,.030),("Glassware Trader","Pakistan","PKR",30,.85,.028),
 ("Reference Standards Agent","Pakistan","PKR",30,1.02,.006)])
_fill([f"S{i}" for i in range(46,54)],"Outsourced services",[
 ("Calibration Services Co","Pakistan","PKR",30,.88,.015),("Contract Testing Laboratory","Pakistan","PKR",45,.98,.020),
 ("Maintenance Contractor 1","Pakistan","PKR",30,.92,.050),("Maintenance Contractor 2","Pakistan","PKR",30,1.00,.070),
 ("Pest Control Services","Pakistan","PKR",30,.80,.010),("Waste Disposal Services","Pakistan","PKR",45,.85,.010),
 ("Inbound Transport & Clearing Agent","Pakistan","PKR",30,.92,.025),("Validation Consultants","Pakistan","PKR",45,.96,.020)])

# indirect items: id, name, uom, std price PKR, equipment, criticality, typical qty, frequency weight, lead days
SPARES = [("SP01","Dispensing booth HEPA filter","each",38000,"EQ01","High",2,2,30),("SP02","Weigh-scale load cell","each",65000,"EQ01","High",1,.4,45),
("SP03","Sifter screen mesh","each",8500,"EQ02","Medium",3,4,14),("SP04","Blender seal kit","set",22000,"EQ02","High",1,2,28),
("SP05","Blender gearbox bearing","each",9800,"EQ02","High",2,2,10),("SP06","Press compression roller","each",145000,"EQ03","High",1,.35,60),
("SP07","Press cam track","each",98000,"EQ03","High",1,.35,60),("SP08","Turret lubricant (food grade)","litre",3200,"EQ03","Medium",5,5,14),
("SP09","Feeder paddle set","set",18500,"EQ03","High",1,2,30),("SP10","Spray nozzle kit","set",27000,"EQ04","High",2,2.5,35),
("SP11","Coating pan drive belt","each",7600,"EQ04","Medium",2,3,10),("SP12","Peristaltic pump tubing","metre",950,"EQ04","Medium",10,6,12),
("SP13","Inlet air filter","each",6400,"EQ04","Medium",4,5,10),("SP14","Counting sensor head","each",54000,"EQ05","High",1,1,45),
("SP15","Filler vibratory feeder tray","each",36000,"EQ05","High",1,.8,35),("SP16","Conveyor belt (filler)","each",12500,"EQ05","High",1,2.5,12),
("SP17","Induction sealer coil","each",72000,"EQ06","High",1,.6,45),("SP18","Sealer cooling fan","each",6800,"EQ06","Medium",2,2,8),
("SP19","Labeller print head","each",41000,"EQ07","High",1,1.2,30),("SP20","Cartoner suction cups","set",2900,"EQ07","Medium",4,5,10),
("SP21","Cartoner glue nozzle","each",4700,"EQ07","Medium",3,3,14),("SP22","Servo motor and drive","each",165000,"EQ07","High",1,.2,50),
("SP23","PLC input/output module","each",88000,"EQ05","High",1,.3,40),("SP24","Proximity sensor","each",3600,"EQ05","Medium",4,5,7),
("SP25","Pneumatic cylinder","each",8900,"EQ07","Medium",2,3,9),("SP26","Solenoid valve","each",5200,"EQ05","Medium",3,4,7),
("SP27","V-belts and couplings","set",2400,"EQ02","Low",4,6,5),("SP28","Gaskets and O-rings","set",1100,"EQ04","Low",6,8,5),
("SP29","Fasteners and fittings","lot",1800,"EQ01","Low",3,8,4),("SP30","HVAC pre-filter","each",1900,"EQ08","Medium",12,6,7),
("SP31","HVAC fan motor","each",46000,"EQ08","High",1,.5,21),("SP32","Purified-water RO membrane","each",58000,"EQ09","High",2,.6,40),
("SP33","UV lamp (water loop)","each",14500,"EQ09","High",2,1.5,25),("SP34","Air compressor service kit","set",24000,"EQ10","High",1,1.5,18),
("SP35","HPLC pump seal kit","set",31000,"EQ11","High",1,1.2,35)]
CONSUM = [("CN01","Nitrile gloves","box",1450,None,"Medium",20,9,7),("CN02","Hair nets and shoe covers","pack",650,None,"Low",25,8,7),
("CN03","Cleanroom coveralls","each",1250,None,"Medium",20,4,14),("CN04","Face masks","box",520,None,"Medium",30,7,7),
("CN05","Sanitiser (IPA 70%)","litre",780,None,"Medium",40,8,5),("CN06","Detergent for equipment cleaning","kg",920,None,"Medium",25,5,10),
("CN07","Lint-free wipes","pack",890,None,"Low",20,6,10),("CN08","Corrugated shipper (48 packs)","each",85,None,"High",1200,10,8),
("CN09","Shrink film","kg",640,None,"Medium",80,5,8),("CN10","BOPP tape","roll",160,None,"Low",120,5,6),
("CN11","Thermal transfer ribbon","roll",1150,None,"High",15,4,10),("CN12","Dust-collector filter bags","each",2600,None,"Medium",8,4,21),
("CN13","Desiccant sachets","pack",1750,None,"High",12,4,18),("CN14","Pallets","each",1900,None,"Low",20,3,7),
("CN15","Batch record stationery","pack",600,None,"Low",15,3,5),("CN16","Disposable sampling bags","pack",1350,None,"Low",10,4,12)]
LAB = [("LB01","HPLC columns","each",78000,"EQ11","High",1,1,40),("LB02","HPLC-grade solvents","litre",2900,"EQ11","High",12,9,25),
("LB03","Vitamin reference standards","vial",21000,"EQ11","High",2,3,45),("LB04","Analytical reagents","bottle",4300,None,"Medium",4,8,21),
("LB05","Microbiology culture media","bottle",8600,None,"High",3,4,30),("LB06","Petri dishes and swabs","pack",1250,None,"Medium",10,6,10),
("LB07","Volumetric glassware","each",1850,None,"Low",6,4,10),("LB08","Syringe filters","pack",5400,"EQ11","Medium",3,4,25),
("LB09","pH buffers and standards","set",3100,None,"Medium",3,4,15),("LB10","Dissolution tester consumables","set",9800,None,"Medium",1,2,30),
("LB11","Karl Fischer reagent","bottle",7200,None,"Medium",2,3,25),("LB12","Weighing boats and spatulas","pack",780,None,"Low",8,4,8)]
SERV = [("SV01","Instrument calibration visit","job",28000,"EQ11","High",1,5,10),("SV02","Contract laboratory testing","batch",19000,None,"High",2,5,12),
("SV03","Preventive maintenance - press and coater","job",46000,"EQ03","High",1,3,7),("SV04","Preventive maintenance - packaging line","job",34000,"EQ05","High",1,3,7),
("SV05","HVAC maintenance and filter integrity test","job",52000,"EQ08","High",1,2,10),("SV06","Pest control","visit",8500,None,"Low",1,2,5),
("SV07","Pharma waste disposal","trip",16500,None,"Medium",1,3,5),("SV08","Inbound clearing and transport","job",24000,None,"Medium",1,5,5),
("SV09","Process and cleaning validation support","job",95000,None,"Medium",1,.7,21)]
INDIRECT = {"MRO spares":(SPARES, .43, [f"S{i}" for i in range(19,31)]),
            "Plant consumables":(CONSUM, .34, [f"S{i}" for i in range(31,39)]),
            "Lab consumables":(LAB, .16, [f"S{i}" for i in range(39,46)]),
            "Outsourced services":(SERV, .07, [f"S{i}" for i in range(46,54)])}
EXTRA_EQUIP = [("EQ08","HVAC and dust extraction","Utility"),("EQ09","Purified water system","Utility"),
               ("EQ10","Compressed air system","Utility"),("EQ11","QA laboratory (HPLC and instruments)","Quality control")]
# disruption windows inside the 24 months, carried from Milestone 2 (supplier, from, to, extra delay days)
DISRUPT = [("S02","2025-03-01","2025-04-15",20),("S07","2025-06-01","2025-06-25",10),
           ("S01","2025-08-10","2025-09-20",28),("S06","2026-02-01","2026-03-10",22)]

# calibration: keep indirect spend allocated to one product line in proportion to direct material spend
def _scale(lst, price=1.0, qty=1.0):
    out=[]
    for r in lst:
        r=list(r); r[3]=int(round(r[3]*price,-1)); r[6]=max(1,int(round(r[6]*qty))); out.append(tuple(r))
    lst[:] = out
_scale(SPARES, price=0.55); _scale(LAB, price=0.65); _scale(CONSUM, price=0.8, qty=0.4)
CONSUM[7] = CONSUM[7][:6] + (60,) + CONSUM[7][7:]     # shippers: close to packs / 48
