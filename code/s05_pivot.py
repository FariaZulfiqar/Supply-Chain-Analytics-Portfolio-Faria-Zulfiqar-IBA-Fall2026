"""Builds native PivotTables from the shipment fact table through LibreOffice (run with the system python that has `uno`)."""
import csv, subprocess, time, os, sys, uno
from pathlib import Path
from com.sun.star.beans import PropertyValue
from com.sun.star.table import CellAddress, CellRangeAddress

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"excel"/"MGT353_M3_Pivot_Analysis.xlsx"
LABEL="Illustrative model built from public information and synthetic data. Not company internal data."
def pv(n,v): p=PropertyValue(); p.Name=n; p.Value=v; return p

def main():
    proc=subprocess.Popen(["soffice","--headless","--norestore",'--accept=pipe,name=m3pivot;urp;'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        local=uno.getComponentContext(); res=local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver",local)
        for _ in range(60):
            try: ctx=res.resolve("uno:pipe,name=m3pivot;urp;StarOffice.ComponentContext"); break
            except Exception: time.sleep(1)
        desk=ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop",ctx)
        doc=desk.loadComponentFromURL("private:factory/scalc","_blank",0,(pv("Hidden",True),))
        rows=list(csv.reader(open(ROOT/"outputs"/"fact_lane_month.csv")))
        header=rows[0]; text={"month","echelon","lane_id","origin_id","destination_id"}
        data=[tuple(header)]+[tuple(v if header[i] in text else (float(v) if v!="" else 0.0) for i,v in enumerate(r)) for r in rows[1:]]
        sheets=doc.Sheets; fact=sheets.getByIndex(0); fact.Name="Fact"
        n,m=len(data),len(header)
        fact.getCellRangeByPosition(0,0,m-1,n-1).setDataArray(tuple(data))
        fact.getCellRangeByPosition(0,0,m-1,0).CharWeight=150
        for i in range(m): fact.Columns.getByIndex(i).Width=3200
        from com.sun.star.sheet.DataPilotFieldOrientation import ROW,COLUMN,PAGE,DATA
        from com.sun.star.sheet.GeneralFunction import SUM
        def pivot(name,title,rowf,colf,pagef,dataf):
            sh=doc.createInstance("com.sun.star.sheet.Spreadsheet"); sheets.insertByName(name,sh)
            sh=sheets.getByName(name)
            sh.getCellByPosition(0,0).String=title; sh.getCellByPosition(0,0).CharWeight=150; sh.getCellByPosition(0,1).String=LABEL
            tables=sh.getDataPilotTables(); d=tables.createDataPilotDescriptor()
            src=CellRangeAddress(); src.Sheet=0; src.StartColumn=0; src.StartRow=0; src.EndColumn=m-1; src.EndRow=n-1
            d.setSourceRange(src); fields=d.getDataPilotFields()
            def setf(col,orient,func=None):
                f=fields.getByIndex(header.index(col)); f.Orientation=orient
                if func is not None: f.Function=func
            for c in pagef: setf(c,PAGE)
            for c in rowf: setf(c,ROW)
            for c in colf: setf(c,COLUMN)
            for c in dataf: setf(c,DATA,SUM)
            a=CellAddress(); a.Sheet=sheets.ElementNames.index(name); a.Column=0; a.Row=5
            tables.insertNewByName("pt_"+name,a,d)
            for i in range(10): sh.Columns.getByIndex(i).Width=4200
        pivot("Freight_by_DC","Freight (PKR) and packs by origin and echelon",["origin_id"],[],["month","echelon"],["freight_pkr","shipped_packs"])
        pivot("Monthly_Volume","Packs shipped by month and echelon",["month"],["echelon"],["origin_id"],["shipped_packs"])
        pivot("OTIF_by_Zone","On-time, in-full and OTIF counts by destination (secondary: set echelon filter)",["destination_id"],[],["echelon","month"],["delivered_shipments","on_time","in_full","otif"])
        pivot("Lane_Cost","Freight and tonne-km by lane",["lane_id"],[],["echelon","month"],["freight_pkr","tonne_km","shipments"])
        doc.storeToURL(uno.systemPathToFileUrl(str(OUT)),(pv("FilterName","Calc MS Excel 2007 XML"),))
        doc.close(True)
        try: desk.terminate()
        except Exception: pass
    finally:
        time.sleep(2); proc.terminate()
    print("saved",OUT)
if __name__=="__main__": main()
