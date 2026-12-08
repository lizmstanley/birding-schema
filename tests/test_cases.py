import json
import math
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from shapely.geometry import Point, shape

REPO = Path(__file__).resolve().parent.parent
SCHEMA_FILES = sorted(
    [*REPO.glob("schema/*.schema.json"), *REPO.glob("cases/schema/*.schema.json")]
)
SCHEMAS: dict[str, dict[str, Any]] = {
    path.name: json.loads(path.read_text()) for path in SCHEMA_FILES
}
REGISTRY: Registry[Any] = Registry().with_resources(
    (schema["$id"], Resource.from_contents(schema)) for schema in SCHEMAS.values()
)
METERS_PER_MILE = 1609.344

CASE_FILES = {
    "circle.json": "circle-cases.schema.json",
    "area-lookup.json": "area-lookup-cases.schema.json",
    "ebird-hotspot.json": "payload-cases.schema.json",
    "ebird-observation.json": "payload-cases.schema.json",
}
PAYLOAD_SCHEMAS = {
    "ebird-hotspot.json": "ebird-hotspot.schema.json",
    "ebird-observation.json": "ebird-observation.schema.json",
}


def load_cases(name: str) -> dict[str, Any]:
    cases: dict[str, Any] = json.loads((REPO / "cases" / name).read_text())
    return cases


def validator(schema_name: str) -> Draft202012Validator:
    return Draft202012Validator(SCHEMAS[schema_name], registry=REGISTRY)


@pytest.mark.parametrize("schema_name", sorted(SCHEMAS))
def test_schema_is_valid_draft_2020_12(schema_name: str) -> None:
    Draft202012Validator.check_schema(SCHEMAS[schema_name])


def test_every_case_file_has_a_case_schema() -> None:
    assert sorted(path.name for path in (REPO / "cases").glob("*.json")) == sorted(CASE_FILES)


@pytest.mark.parametrize(("case_file", "schema_name"), sorted(CASE_FILES.items()))
def test_case_file_matches_its_schema_with_unique_ids(case_file: str, schema_name: str) -> None:
    cases = load_cases(case_file)

    validator(schema_name).validate(cases)
    ids = [case["id"] for case in cases["cases"]]
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize(
    ("case_file", "case"),
    [
        pytest.param(case_file, case, id=f"{case_file}:{case['id']}")
        for case_file in sorted(PAYLOAD_SCHEMAS)
        for case in load_cases(case_file)["cases"]
    ],
)
def test_payload_case_verdict_agrees_with_schema(case_file: str, case: dict[str, Any]) -> None:
    is_valid = validator(PAYLOAD_SCHEMAS[case_file]).is_valid(case["payload"])

    assert is_valid is case["valid"]


AREA_LOOKUP = load_cases("area-lookup.json")


def area_rings(boundary: dict[str, Any]) -> list[list[list[float]]]:
    polygons = (
        [boundary["coordinates"]] if boundary["type"] == "Polygon" else boundary["coordinates"]
    )
    return [ring for polygon in polygons for ring in polygon]


@pytest.mark.parametrize("area", AREA_LOOKUP["areas"], ids=lambda area: area["code"])
def test_area_rings_are_closed(area: dict[str, Any]) -> None:
    assert all(ring[0] == ring[-1] for ring in area_rings(area["boundary"]))


@pytest.mark.parametrize("case", AREA_LOOKUP["cases"], ids=lambda case: case["id"])
def test_area_lookup_expectation_matches_reference_geometry(case: dict[str, Any]) -> None:
    point = Point(case["point"]["lng"], case["point"]["lat"])

    found = next(
        (area["code"] for area in AREA_LOOKUP["areas"] if shape(area["boundary"]).covers(point)),
        None,
    )

    assert found == case["expectedCode"]


CIRCLE = load_cases("circle.json")
EARTH_RADIUS_METERS = float(CIRCLE["earthRadiusKm"]) * 1000


def haversine_miles(a: tuple[float, float], b: tuple[float, float]) -> float:
    (lng1, lat1), (lng2, lat2) = (map(math.radians, a), map(math.radians, b))
    h = (
        math.sin((lat2 - lat1) / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin((lng2 - lng1) / 2) ** 2
    )
    meters = 2 * EARTH_RADIUS_METERS * math.asin(math.sqrt(h))
    return meters / METERS_PER_MILE


def spherical_circle(center: dict[str, float], radius_miles: float) -> list[tuple[float, float]]:
    lat1, lng1 = math.radians(center["lat"]), math.radians(center["lng"])
    angular = radius_miles * METERS_PER_MILE / EARTH_RADIUS_METERS
    ring = []
    for step in range(96):
        bearing = 2 * math.pi * step / 96
        lat2 = math.asin(
            math.sin(lat1) * math.cos(angular)
            + math.cos(lat1) * math.sin(angular) * math.cos(bearing)
        )
        lng2 = lng1 + math.atan2(
            math.sin(bearing) * math.sin(angular) * math.cos(lat1),
            math.cos(angular) - math.sin(lat1) * math.sin(lat2),
        )
        ring.append((math.degrees(lng2), math.degrees(lat2)))
    return [*ring, ring[0]]


def meets_circle_rule(center: dict[str, float], ring: list[tuple[float, float]]) -> bool:
    origin = (center["lng"], center["lat"])
    distinct = set(ring)
    return (
        ring[0] == ring[-1]
        and len(distinct) >= CIRCLE["minVertices"]
        and all(
            abs(haversine_miles(origin, vertex) - CIRCLE["radiusMiles"]) <= CIRCLE["toleranceMiles"]
            for vertex in distinct
        )
    )


@pytest.mark.parametrize("case", CIRCLE["cases"], ids=lambda case: case["id"])
def test_circle_rule_accepts_a_true_circle_and_rejects_a_wrong_radius(
    case: dict[str, Any],
) -> None:
    center = case["center"]

    assert meets_circle_rule(center, spherical_circle(center, CIRCLE["radiusMiles"]))
    assert not meets_circle_rule(center, spherical_circle(center, CIRCLE["radiusMiles"] + 0.1))
