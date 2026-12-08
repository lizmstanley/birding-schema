# birding-schema

One description of the birding shapes that more than one codebase shares, and one set of test cases they all must pass. Today it serves two consumers:

- **birding-core** (TypeScript) in [birdspotter](https://github.com/lizmstanley/birdspotter), behind CBC Manager and CBC Scout.
- **QBird** (Python), a [QGIS plugin](https://github.com/lizmstanley/qbird) for eBird data and Christmas Bird Count tools.

Each consumer keeps its own logic in its own language. This repo keeps them from drifting apart.

## What's here

| Path | What |
|---|---|
| `schema/` | JSON Schema (draft 2020-12): `LatLng`, `CountCircle`, `CountArea`, `EbirdHotspot`, `EbirdObservation` |
| `cases/` | Test cases every consumer runs: circle from a center, which area a point falls in, and which eBird payloads to accept or reject. Each file states its rule in its `description`. |
| `cases/schema/` | Schemas for the case files |
| `generated/typescript/index.ts` | TypeScript types generated from `schema/` |
| `generated/python/birding_schema/` | Python frozen dataclasses generated from `schema/`, standard library only, Python 3.10+ |

Shapes:

- **Count circle:** a Christmas Bird Count circle is always 15 miles across, so its center defines it.
- **Count area:** a code, an optional label, and a GeoJSON polygon or multipolygon boundary.
- **eBird hotspot and observation:** the eBird API 2.0 fields the consumers read. eBird sends more fields, and the schemas allow them.

All case geometry is made up.

## Using it

- **TypeScript:** add a git dependency on a release tag, for example `"@lizmstanley/birding-schema": "github:lizmstanley/birding-schema#v0.1.0"`, then import types from `@lizmstanley/birding-schema/types` and read cases from `@lizmstanley/birding-schema/cases/<file>.json`.
- **Python:** copy `generated/python/birding_schema/` and `cases/` from a release tag into your project. QGIS plugins must ship their dependencies, so vendoring is the supported route. The dataclasses take only the schema's fields, so pick those fields out of an eBird payload before building one; eBird sends more.

Each consumer's test suite runs every case. A new case or a schema change is a new release tag; consumers move to it on their own schedule.

## Development

Requires [uv](https://docs.astral.sh/uv/) and Node 22.

```sh
uv sync
npm install
scripts/generate.sh   # regenerate both type outputs after editing schema/
```

Checks:

```sh
uv run ruff format --check
uv run ruff check
uv run mypy
uv run pytest
npm run typecheck
uv run shellcheck scripts/*.sh
```

The tests check every schema, check each case file against its case schema, confirm each payload case's verdict matches the schema, confirm each area-lookup answer against reference geometry, and confirm the circle rule accepts a true 7.5-mile-radius circle and rejects a wrong one. CI also fails when the generated types are out of date.

## License

Code, schemas, and cases: `GPL-2.0-or-later OR PolyForm-Noncommercial-1.0.0`, your choice. README: CC BY-NC 4.0. See [LICENSE.md](LICENSE.md).
