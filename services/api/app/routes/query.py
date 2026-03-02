from fastapi import APIRouter, Query
from app.services.db import fetchone, fetchall

router = APIRouter()

@router.get("/vehicle-by-vin")
def vehicle_by_vin(vin: str = Query(..., min_length=11, max_length=17)):
    row = fetchone("SELECT * FROM vehicle WHERE vin = %(vin)s", {"vin": vin})
    return {"vehicle": row}

@router.get("/dtc")
def dtc(code: str = Query(..., min_length=3, max_length=10)):
    row = fetchone("SELECT * FROM dtc_master WHERE code = %(code)s", {"code": code.upper()})
    symptoms = fetchall("SELECT symptom, weight FROM dtc_symptom WHERE dtc_master_id=%(id)s", {"id": row["id"]}) if row else []
    causes = fetchall("SELECT cause, weight FROM dtc_probable_cause WHERE dtc_master_id=%(id)s", {"id": row["id"]}) if row else []
    return {"dtc": row, "symptoms": symptoms, "causes": causes}

@router.get("/part-search")
def part_search(q: str = Query(..., min_length=2, max_length=80)):
    rows = fetchall(
        "SELECT * FROM part_master WHERE name ILIKE %(q)s OR part_type ILIKE %(q)s LIMIT 25",
        {"q": f"%{q}%"},
    )
    return {"results": rows}
