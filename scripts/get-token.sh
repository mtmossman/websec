#!/usr/bin/env bash
# Usage (from the server or your tower):
#   export LAB_HOST=192.168.1.50
#   TOKEN=$(./scripts/get-token.sh alice alice-pass)
#   curl -H "Authorization: Bearer $TOKEN" http://$LAB_HOST:5000/documents
#
# Uses the OAuth "password" grant (direct access grant). Fine for a lab,
# deprecated in OAuth 2.1. Part of Lab 2: explain why.
set -euo pipefail
user="${1:?username}"
pass="${2:?password}"
host="${LAB_HOST:-localhost}"

curl -s -X POST "http://${host}:8080/realms/lab/protocol/openid-connect/token" \
  -d grant_type=password \
  -d client_id=docapp \
  -d "username=${user}" \
  -d "password=${pass}" \
  | python3 -c 'import sys, json; print(json.load(sys.stdin)["access_token"])'
