BIS_STANDARDS_DB = {
    "ceiling fan": {"code": "IS 374:2019", "title": "Electric Ceiling Type Fans", "order": "Mandatory QCO (DPIIT)", "category": "Electrical"},
    "pvc insulated": {"code": "IS 694:2010", "title": "PVC Insulated Cables for Working Voltages up to 1100V", "order": "Mandatory QCO", "category": "Electrical"},
    "copper cable": {"code": "IS 694:2010", "title": "PVC Insulated Cables for Working Voltages up to 1100V", "order": "Mandatory QCO", "category": "Electrical"},
    "xlpe cable": {"code": "IS 7098 (Part 1):1988", "title": "Crosslinked Polyethylene Insulated Thermoplastic Sheathed Cables", "order": "Mandatory QCO", "category": "Electrical"},
    "transformer": {"code": "IS 1180 (Part 1):2014", "title": "Outdoor Type Oil Immersed Distribution Transformers", "order": "Mandatory QCO", "category": "Electrical"},
    "smart meter": {"code": "IS 16444 (Part 1):2015", "title": "AC Static Direct Connected Watthour Smart Meter", "order": "Mandatory QCO", "category": "Electrical"},
    "mcb": {"code": "IS/IEC 60898-1:2015", "title": "Circuit-Breakers for Overcurrent Protection", "order": "Mandatory QCO", "category": "Electrical"},
    "led street light": {"code": "IS 10322 (Part 5/Sec 3):2012", "title": "Luminaires for Road and Street Lighting", "order": "Mandatory CRS (MeitY)", "category": "Electronics & IT"},
    "led bulb": {"code": "IS 16102 (Part 1):2012", "title": "Self-Ballasted LED Lamps for General Lighting Services", "order": "Mandatory CRS (MeitY)", "category": "Electronics & IT"},
    "solar pv": {"code": "IS 14286:2010 / IEC 61215", "title": "Crystalline Silicon Terrestrial Photovoltaic (PV) Modules", "order": "Mandatory QCO (MNRE)", "category": "Renewable Energy"},
    "solar inverter": {"code": "IS 16221 (Part 2):2015", "title": "Safety of Power Converters for Use in Photovoltaic Power Systems", "order": "Mandatory QCO (MNRE)", "category": "Renewable Energy"},
    "steel bar": {"code": "IS 1786:2008", "title": "High Strength Deformed Steel Bars and Wires for Concrete Reinforcement", "order": "Mandatory QCO (Ministry of Steel)", "category": "Civil & Steel"},
    "fe 500": {"code": "IS 1786:2008", "title": "High Strength Deformed Steel Bars and Wires for Concrete Reinforcement", "order": "Mandatory QCO (Ministry of Steel)", "category": "Civil & Steel"},
    "structural steel": {"code": "IS 2062:2011", "title": "Hot Rolled Medium and High Tensile Structural Steel", "order": "Mandatory QCO (Ministry of Steel)", "category": "Civil & Steel"},
    "cement": {"code": "IS 269:2015 / IS 1489", "title": "Ordinary Portland / Portland Pozzolana Cement", "order": "Mandatory QCO (DPIIT)", "category": "Civil & Steel"},
    "upvc pipe": {"code": "IS 4985:2000", "title": "Unplasticized PVC Pipes for Potable Water Supplies", "order": "Mandatory QCO", "category": "Civil & Steel"},
    "oxygen cylinder": {"code": "IS 7285 (Part 2):2017", "title": "Seamless Steel Cylinders for Permanent and Liquefiable Gases", "order": "Mandatory QCO (PESO/DPIIT)", "category": "Medical"},
    "surgical glove": {"code": "IS 13422:1992", "title": "Disposable Surgical Rubber Gloves", "order": "Mandatory QCO", "category": "Medical"},
    "autoclave": {"code": "IS 3829 (Part 1):1999", "title": "Horizontal Cylindrical High Speed Steam Sterilizers", "order": "Mandatory QCO", "category": "Medical"},
    "ppe kit": {"code": "IS 17423:2020", "title": "Medical Textiles - Bio-Protective Coveralls", "order": "Mandatory QCO", "category": "Medical"},
    "helmet": {"code": "IS 4151:2015", "title": "Protective Helmets for Two Wheeler Riders", "order": "Mandatory QCO", "category": "Safety"},
    "fire extinguisher": {"code": "IS 15683:2018", "title": "Portable Fire Extinguishers - Performance and Construction", "order": "Mandatory QCO", "category": "Safety"},
}

def query_bis_registry(item_name: str) -> dict:
    name_lower = item_name.lower()
    for keyword, record in BIS_STANDARDS_DB.items():
        if keyword in name_lower:
            return {"matched": True, "keyword": keyword, **record}
    return {"matched": False, "code": "Requires Live Verification", "title": "Not in local QCO cache", "order": "Check BIS Portal", "category": "General"}
