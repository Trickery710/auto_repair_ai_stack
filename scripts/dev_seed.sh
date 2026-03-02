#!/usr/bin/env bash
set -euo pipefail

curl -s http://localhost:8080/health | jq
curl -s -X POST http://localhost:8080/jobs/seed-demo | jq
