#!/usr/bin/env bash
# Regenerates the TypeScript and Python types from schema/. CI fails when the committed copies differ.
set -euo pipefail

repo="$(realpath -- "$(dirname -- "${BASH_SOURCE[0]}")/..")"

node "$repo/scripts/generate-types.mjs" "$repo/schema" "$repo/generated/typescript/index.ts"

rm -rf -- "$repo/generated/python/birding_schema"
uv run --directory "$repo" datamodel-codegen \
  --input "$repo/schema" \
  --input-file-type jsonschema \
  --output-model-type dataclasses.dataclass \
  --target-python-version 3.10 \
  --frozen-dataclasses \
  --keyword-only \
  --disable-timestamp \
  --formatters ruff-format \
  --output "$repo/generated/python/birding_schema"
