from neo4j import GraphDatabase
from app.config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD

_driver = None

def driver():
    global _driver
    if _driver is None:
        _driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    return _driver

def upsert_vehicle(tx, vin: str, make: str | None, model: str | None, year: int | None):
    tx.run(
        """MERGE (v:Vehicle {vin:$vin})
           SET v.make = COALESCE($make, v.make),
               v.model = COALESCE($model, v.model),
               v.year = COALESCE($year, v.year)
        """,
        vin=vin, make=make, model=model, year=year
    )

def link_vehicle_dtc(tx, vin: str, dtc: str):
    tx.run(
        """MATCH (v:Vehicle {vin:$vin})
           MERGE (d:DTC {code:$dtc})
           MERGE (v)-[:HAS_DTC]->(d)
        """,
        vin=vin, dtc=dtc
    )

def sync_minimal_graph(vehicles: list[dict], dtcs: list[dict]):
    d = driver()
    with d.session() as s:
        for v in vehicles:
            s.execute_write(upsert_vehicle, v.get("vin"), v.get("make"), v.get("model"), v.get("model_year"))
        for drow in dtcs:
            # ensure DTC nodes exist
            s.run("MERGE (d:DTC {code:$code}) SET d.desc=$desc", code=drow["code"], desc=drow.get("generic_description"))
