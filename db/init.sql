-- Auto Repair AI Stack schema (Postgres + pgvector)
-- Designed for: vehicle normalization + parts + fitment + DTC intelligence + verified fixes + embeddings.

CREATE EXTENSION IF NOT EXISTS vector;

-- -----------------------------
-- Vehicle normalization
-- -----------------------------
CREATE TABLE IF NOT EXISTS vehicle (
  id BIGSERIAL PRIMARY KEY,
  vin VARCHAR(17) UNIQUE,
  make TEXT,
  model TEXT,
  model_year INT,
  trim TEXT,
  body_class TEXT,
  drive_type TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS vehicle_variant (
  id BIGSERIAL PRIMARY KEY,
  vehicle_id BIGINT REFERENCES vehicle(id) ON DELETE CASCADE,
  engine_id BIGINT,
  transmission_id BIGINT,
  platform TEXT,
  notes TEXT,
  UNIQUE(vehicle_id, engine_id, transmission_id, platform)
);

CREATE TABLE IF NOT EXISTS engine (
  id BIGSERIAL PRIMARY KEY,
  code TEXT,
  displacement_l REAL,
  cylinders INT,
  fuel_type TEXT,
  aspiration TEXT,
  manufacturer TEXT,
  notes TEXT,
  UNIQUE(code, displacement_l, cylinders, fuel_type)
);

CREATE TABLE IF NOT EXISTS transmission (
  id BIGSERIAL PRIMARY KEY,
  code TEXT,
  transmission_type TEXT,
  gears INT,
  notes TEXT,
  UNIQUE(code, transmission_type, gears)
);

-- -----------------------------
-- DTC intelligence
-- -----------------------------
CREATE TABLE IF NOT EXISTS dtc_master (
  id BIGSERIAL PRIMARY KEY,
  code VARCHAR(10) UNIQUE NOT NULL,
  system_category TEXT,
  subsystem TEXT,
  generic_description TEXT,
  severity_level INT CHECK (severity_level BETWEEN 1 AND 5),
  driveability_impact BOOLEAN,
  emissions_related BOOLEAN,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS dtc_oem_variant (
  id BIGSERIAL PRIMARY KEY,
  dtc_master_id BIGINT REFERENCES dtc_master(id) ON DELETE CASCADE,
  oem TEXT NOT NULL,
  oem_description TEXT,
  notes TEXT,
  UNIQUE(dtc_master_id, oem)
);

CREATE TABLE IF NOT EXISTS dtc_symptom (
  id BIGSERIAL PRIMARY KEY,
  dtc_master_id BIGINT REFERENCES dtc_master(id) ON DELETE CASCADE,
  symptom TEXT NOT NULL,
  weight REAL DEFAULT 1.0
);

CREATE TABLE IF NOT EXISTS dtc_probable_cause (
  id BIGSERIAL PRIMARY KEY,
  dtc_master_id BIGINT REFERENCES dtc_master(id) ON DELETE CASCADE,
  cause TEXT NOT NULL,
  weight REAL DEFAULT 1.0
);

-- -----------------------------
-- Parts, cross references, fitment
-- -----------------------------
CREATE TABLE IF NOT EXISTS part_master (
  id BIGSERIAL PRIMARY KEY,
  part_type TEXT NOT NULL,         -- e.g., PCM, TAC Module, MAP Sensor
  name TEXT NOT NULL,
  description TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS part_oem (
  id BIGSERIAL PRIMARY KEY,
  part_master_id BIGINT REFERENCES part_master(id) ON DELETE CASCADE,
  oem TEXT NOT NULL,               -- GM, Ford, etc.
  oem_part_number TEXT NOT NULL,
  notes TEXT,
  UNIQUE(oem, oem_part_number)
);

CREATE TABLE IF NOT EXISTS part_aftermarket (
  id BIGSERIAL PRIMARY KEY,
  part_master_id BIGINT REFERENCES part_master(id) ON DELETE CASCADE,
  brand TEXT NOT NULL,
  sku TEXT NOT NULL,
  upc TEXT,
  notes TEXT,
  UNIQUE(brand, sku)
);

CREATE TABLE IF NOT EXISTS part_cross_reference (
  id BIGSERIAL PRIMARY KEY,
  from_type TEXT NOT NULL,         -- 'OEM' or 'AFTERMARKET'
  from_value TEXT NOT NULL,
  to_type TEXT NOT NULL,
  to_value TEXT NOT NULL,
  confidence REAL DEFAULT 0.8,
  source TEXT,
  UNIQUE(from_type, from_value, to_type, to_value)
);

CREATE TABLE IF NOT EXISTS part_fitment (
  id BIGSERIAL PRIMARY KEY,
  part_master_id BIGINT REFERENCES part_master(id) ON DELETE CASCADE,
  make TEXT,
  model TEXT,
  model_year_from INT,
  model_year_to INT,
  engine_code TEXT,
  transmission_code TEXT,
  notes TEXT
);

-- -----------------------------
-- Assemblies (for graph bridging)
-- -----------------------------
CREATE TABLE IF NOT EXISTS assembly (
  id BIGSERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  description TEXT
);

CREATE TABLE IF NOT EXISTS assembly_component (
  id BIGSERIAL PRIMARY KEY,
  assembly_id BIGINT REFERENCES assembly(id) ON DELETE CASCADE,
  part_master_id BIGINT REFERENCES part_master(id) ON DELETE CASCADE,
  position_index TEXT, -- from EPC exploded view index
  notes TEXT,
  UNIQUE(assembly_id, part_master_id, position_index)
);

-- -----------------------------
-- Repair knowledge: procedures, verified fixes, analytics
-- -----------------------------
CREATE TABLE IF NOT EXISTS repair_procedure (
  id BIGSERIAL PRIMARY KEY,
  title TEXT NOT NULL,
  procedure_markdown TEXT,
  labor_time_hours REAL,
  safety_notes TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS repair_verified_fix (
  id BIGSERIAL PRIMARY KEY,
  dtc_master_id BIGINT REFERENCES dtc_master(id) ON DELETE SET NULL,
  part_master_id BIGINT REFERENCES part_master(id) ON DELETE SET NULL,
  vehicle_id BIGINT REFERENCES vehicle(id) ON DELETE SET NULL,
  summary TEXT NOT NULL,
  steps_markdown TEXT,
  verified BOOLEAN DEFAULT TRUE,
  outcome TEXT, -- resolved / improved / no-change
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS repair_failure_rate (
  id BIGSERIAL PRIMARY KEY,
  part_master_id BIGINT REFERENCES part_master(id) ON DELETE CASCADE,
  vehicle_make TEXT,
  vehicle_model TEXT,
  vehicle_year INT,
  rate REAL, -- 0..1
  sample_size INT DEFAULT 0,
  source TEXT,
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- -----------------------------
-- Public signal ingestion: recalls/complaints clusters
-- -----------------------------
CREATE TABLE IF NOT EXISTS recall_event (
  id BIGSERIAL PRIMARY KEY,
  nhtsa_campaign_number TEXT,
  make TEXT,
  model TEXT,
  model_year INT,
  component TEXT,
  summary TEXT,
  consequence TEXT,
  remedy TEXT,
  report_date DATE,
  source_url TEXT,
  UNIQUE(nhtsa_campaign_number, make, model, model_year)
);

CREATE TABLE IF NOT EXISTS complaint_cluster (
  id BIGSERIAL PRIMARY KEY,
  make TEXT,
  model TEXT,
  model_year INT,
  component TEXT,
  topic TEXT,
  count INT DEFAULT 0,
  last_seen DATE,
  notes TEXT
);

-- -----------------------------
-- PID mappings + live data patterns (for OBD/AI)
-- -----------------------------
CREATE TABLE IF NOT EXISTS pid_mapping (
  id BIGSERIAL PRIMARY KEY,
  pid TEXT NOT NULL,              -- e.g., 0C, 0D
  name TEXT NOT NULL,
  unit TEXT,
  formula TEXT,
  notes TEXT,
  UNIQUE(pid, name)
);

CREATE TABLE IF NOT EXISTS sensor_pid_mapping (
  id BIGSERIAL PRIMARY KEY,
  part_master_id BIGINT REFERENCES part_master(id) ON DELETE CASCADE,
  pid_mapping_id BIGINT REFERENCES pid_mapping(id) ON DELETE CASCADE,
  relationship TEXT, -- direct / inferred
  notes TEXT,
  UNIQUE(part_master_id, pid_mapping_id)
);

CREATE TABLE IF NOT EXISTS live_data_pattern (
  id BIGSERIAL PRIMARY KEY,
  dtc_master_id BIGINT REFERENCES dtc_master(id) ON DELETE CASCADE,
  pattern_name TEXT NOT NULL,
  pattern_json JSONB NOT NULL, -- rule thresholds, correlations
  notes TEXT
);

-- -----------------------------
-- Embeddings (RAG + semantic search)
-- -----------------------------
CREATE TABLE IF NOT EXISTS doc_chunk (
  id BIGSERIAL PRIMARY KEY,
  source TEXT NOT NULL,
  source_id TEXT,
  chunk_index INT,
  text TEXT NOT NULL,
  metadata JSONB DEFAULT '{}'::jsonb,
  embedding vector(384) -- default size for small local models; adjust as needed
);

CREATE INDEX IF NOT EXISTS idx_doc_chunk_embedding ON doc_chunk USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
CREATE INDEX IF NOT EXISTS idx_doc_chunk_source ON doc_chunk(source);
