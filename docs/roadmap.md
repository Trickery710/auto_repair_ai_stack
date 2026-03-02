# 6-month aggressive roadmap (realistic)

## Month 1: Backbone + VIN normalization
- Stand up this stack
- Implement VIN decode pipeline (vPIC) + caching
- Add vehicle variant normalization (engine/transmission inference)
- Seed initial `dtc_master` list (SAE) + your variant schema

## Month 2: Fitment & parts backbone
- Acquire licensed ACES/PIES or a manufacturer feed you’re allowed to ingest
- Implement full ACES parser (Apps + VCdb) into `part_fitment`
- Add interchange mapping (`part_cross_reference`)
- Build category taxonomy (your own table or use `part_master.part_type`)

## Month 3: Repair intelligence
- Build `dtc -> cause -> part` mapping from your experience + verified fixes
- Add `repair_verified_fix` workflow + evidence links (photos, invoices)
- Implement ranking model v1 (weights + heuristics)

## Month 4: Public signal layer
- NHTSA recalls ingestion
- Complaints clustering (topic modeling) into `complaint_cluster`
- Use signals to adjust probability ranking

## Month 5: Live data patterns (OBDPlus integration)
- Import available PIDs, map PIDs to parts and dtcs
- Add drive-test templates (idle 5s / 1000rpm 5s / 2000rpm 5s)
- Store time-series summaries + anomaly detection features

## Month 6: RAG + Agent layer
- Chunk ingestion from service manuals / your notes
- Add embeddings (local model) + vector search endpoints
- Add “Reasoning Agent” that outputs ranked causes + next tests + parts list
