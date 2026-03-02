from __future__ import annotations
import os
import json
import zipfile
import requests
from lxml import etree

from app.config import NHTSA_VPIC_BASE
from app.db import execute, fetchone, fetchall
from app.graph import sync_minimal_graph

# -----------------------------
# Helpers
# -----------------------------
def _normalize_vin(vin: str) -> str:
    return vin.strip().upper()

def _vpic_decode(vin: str) -> dict:
    # NHTSA vPIC: /DecodeVinValuesExtended/{vin}?format=json
    url = f"{NHTSA_VPIC_BASE}/DecodeVinValuesExtended/{vin}?format=json"
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    data = r.json()
    # vPIC returns {"Results":[{...}], "Count":1, ...}
    results = (data or {}).get("Results") or []
    return results[0] if results else {}

def _upsert_vehicle_from_vpic(vin: str, v: dict):
    make = v.get("Make") or None
    model = v.get("Model") or None
    year = v.get("ModelYear") or None
    trim = v.get("Trim") or None
    body = v.get("BodyClass") or None
    drive = v.get("DriveType") or None

    # Try infer engine basics
    eng_code = v.get("EngineModel") or v.get("EngineConfiguration") or None
    disp = v.get("DisplacementL") or None
    cyl = v.get("EngineCylinders") or None
    fuel = v.get("FuelTypePrimary") or None
    trans = v.get("TransmissionStyle") or None
    gears = v.get("TransmissionSpeeds") or None

    execute(
        """INSERT INTO vehicle (vin, make, model, model_year, trim, body_class, drive_type)
           VALUES (%(vin)s,%(make)s,%(model)s,%(year)s,%(trim)s,%(body)s,%(drive)s)
           ON CONFLICT (vin) DO UPDATE SET
             make=EXCLUDED.make,
             model=EXCLUDED.model,
             model_year=EXCLUDED.model_year,
             trim=EXCLUDED.trim,
             body_class=EXCLUDED.body_class,
             drive_type=EXCLUDED.drive_type,
             updated_at=NOW()
        """,
        {"vin": vin, "make": make, "model": model, "year": int(year) if str(year).isdigit() else None, "trim": trim, "body": body, "drive": drive},
    )

    # Engine upsert (best-effort)
    if disp or cyl or fuel or eng_code:
        execute(
            """INSERT INTO engine (code, displacement_l, cylinders, fuel_type, aspiration, manufacturer, notes)
               VALUES (%(code)s,%(disp)s,%(cyl)s,%(fuel)s,%(asp)s,%(mfg)s,%(notes)s)
               ON CONFLICT (code, displacement_l, cylinders, fuel_type) DO NOTHING
            """,
            {
                "code": eng_code,
                "disp": float(disp) if disp not in (None, "") else None,
                "cyl": int(cyl) if str(cyl).isdigit() else None,
                "fuel": fuel,
                "asp": v.get("EngineConfiguration") or None,
                "mfg": v.get("Manufacturer") or None,
                "notes": v.get("EngineModel") or None,
            },
        )

    # Transmission upsert (best-effort)
    if trans or gears:
        execute(
            """INSERT INTO transmission (code, transmission_type, gears, notes)
               VALUES (%(code)s,%(type)s,%(gears)s,%(notes)s)
               ON CONFLICT (code, transmission_type, gears) DO NOTHING
            """,
            {
                "code": v.get("TransmissionModel") or None,
                "type": trans,
                "gears": int(gears) if str(gears).isdigit() else None,
                "notes": v.get("TransmissionManufacturer") or None,
            },
        )

# -----------------------------
# Tasks (called by RQ)
# -----------------------------
def vin_decode(vin: str):
    vin = _normalize_vin(vin)
    decoded = _vpic_decode(vin)
    _upsert_vehicle_from_vpic(vin, decoded)
    return {"vin": vin, "decoded_keys": list(decoded.keys())}

def seed_demo():
    # Seed minimal DTCs and parts to validate end-to-end queries + graph sync.
    execute(
        """INSERT INTO dtc_master (code, system_category, subsystem, generic_description, severity_level, driveability_impact, emissions_related)
           VALUES
             ('P0606','Powertrain','PCM','ECM/PCM Processor Fault',5,TRUE,TRUE),
             ('P1518','Powertrain','TAC','TAC Module Serial Data',4,TRUE,FALSE)
           ON CONFLICT (code) DO NOTHING
        """,
        {}
    )

    execute(
        """INSERT INTO part_master (part_type, name, description)
           VALUES
             ('PCM','Powertrain Control Module','Engine/Powertrain control computer'),
             ('TAC','Throttle Actuator Control Module','Controls electronic throttle body'),
             ('GROUND','Chassis Ground','Ground point / strap')
           ON CONFLICT DO NOTHING
        """,
        {}
    )

    # Map causes/symptoms (very small demo)
    dtc = fetchone("SELECT id FROM dtc_master WHERE code='P0606'")
    if dtc:
        execute("INSERT INTO dtc_symptom (dtc_master_id, symptom, weight) VALUES (%(id)s,'No crank / stall while driving',1.0) ON CONFLICT DO NOTHING", {"id": dtc["id"]})
        execute("INSERT INTO dtc_probable_cause (dtc_master_id, cause, weight) VALUES (%(id)s,'PCM internal failure',0.7) ON CONFLICT DO NOTHING", {"id": dtc["id"]})
        execute("INSERT INTO dtc_probable_cause (dtc_master_id, cause, weight) VALUES (%(id)s,'Power/ground issue to PCM',0.3) ON CONFLICT DO NOTHING", {"id": dtc["id"]})

    return {"seeded": True}

def import_aces(path: str):
    # Minimal ACES parser scaffold.
    # Real ACES includes VCdb, PCdb, Qdb, and Apps sections.
    # Here we demonstrate parsing a subset of "App" fitments if present.
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")

    def _handle_xml(xml_path: str):
        tree = etree.parse(xml_path)
        root = tree.getroot()
        nsmap = root.nsmap.copy()
        # try find any "App" nodes regardless of ns
        apps = root.findall(".//*[local-name()='App']")
        imported = 0
        for app in apps[:5000]:  # safety cap
            # ACES often uses references like BaseVehicleID etc.
            base_vehicle = app.get("baseVehicleID") or app.get("BaseVehicleID")
            part_type = "UNKNOWN"
            name = "ACES Part"
            # Insert a placeholder row (in real parser, map to part number + VCdb vehicle)
            execute(
                """INSERT INTO part_master (part_type, name, description)
                   VALUES (%(pt)s,%(name)s,%(desc)s)
                   ON CONFLICT DO NOTHING
                """,
                {"pt": part_type, "name": name, "desc": f"Imported placeholder from ACES; baseVehicleID={base_vehicle}"}
            )
            imported += 1
        return {"imported_placeholders": imported, "note": "Implement full ACES mapping to part_fitment + interchange."}

    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path, "r") as z:
            # pick first xml
            xmls = [n for n in z.namelist() if n.lower().endswith(".xml")]
            if not xmls:
                raise ValueError("No XML found in ZIP.")
            tmp = "/tmp/aces.xml"
            with open(tmp, "wb") as f:
                f.write(z.read(xmls[0]))
            return _handle_xml(tmp)
    else:
        return _handle_xml(path)

def sync_graph():
    vehicles = fetchall("SELECT vin, make, model, model_year FROM vehicle WHERE vin IS NOT NULL LIMIT 2000")
    dtcs = fetchall("SELECT code, generic_description FROM dtc_master LIMIT 5000")
    sync_minimal_graph(vehicles, dtcs)
    return {"synced": {"vehicles": len(vehicles), "dtcs": len(dtcs)}}
