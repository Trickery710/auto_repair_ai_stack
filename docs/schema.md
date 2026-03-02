# Schema overview

This stack uses **Postgres** for canonical data and **Neo4j** for relationship-heavy traversals.

## Postgres (canonical)
- `vehicle`, `engine`, `transmission`, `vehicle_variant`: normalized vehicle identity
- `dtc_master`, `dtc_oem_variant`, `dtc_symptom`, `dtc_probable_cause`: DTC meaning + signals
- `part_master`, `part_oem`, `part_aftermarket`, `part_cross_reference`, `part_fitment`: parts + interchange + fitment
- `assembly`, `assembly_component`: assembly tree and EPC position indexes (bridge to graph)
- `repair_procedure`, `repair_verified_fix`, `repair_failure_rate`: procedures + verified fixes + rates
- `recall_event`, `complaint_cluster`: public signals (NHTSA scaffolding)
- `pid_mapping`, `sensor_pid_mapping`, `live_data_pattern`: OBD live data modeling
- `doc_chunk`: RAG-ready chunks + embeddings

## Neo4j (relationship overlays)
Recommended node types:
- `Vehicle`, `Variant`, `Engine`, `Transmission`
- `DTC`, `Symptom`, `Cause`
- `Part`, `Assembly`, `Component`
- `Recall`, `ComplaintTopic`
Edges:
- `(:Vehicle)-[:HAS_VARIANT]->(:Variant)`
- `(:Variant)-[:HAS_ENGINE]->(:Engine)`
- `(:DTC)-[:POINTS_TO {weight}]->(:Cause)`
- `(:DTC)-[:LIKELY_PART {weight}]->(:Part)`
- `(:Assembly)-[:CONTAINS]->(:Part)`
- `(:Vehicle)-[:HAS_RECALL]->(:Recall)`

The worker includes a minimal `graph_upsert.py` helper you can expand.

