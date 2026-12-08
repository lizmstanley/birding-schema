/* Generated from schema/ by scripts/generate-types.mjs. Do not edit. */

/**
 * [lng, lat] in decimal degrees.
 *
 * @minItems 2
 * @maxItems 2
 *
 * This interface was referenced by `CountArea`'s JSON-Schema
 * via the `definition` "Position".
 */
export type Position = number[];
/**
 * @minItems 4
 *
 * This interface was referenced by `CountArea`'s JSON-Schema
 * via the `definition` "LinearRing".
 */
export type LinearRing = Position[];

/**
 * One area of a count circle that a team covers.
 *
 * This interface was referenced by `BirdingSchema`'s JSON-Schema
 * via the `definition` "count-area".
 */
export interface CountArea {
  code: string;
  label?: string | null;
  /**
   * GeoJSON (RFC 7946) polygon or multipolygon, positions as [lng, lat].
   */
  boundary: Polygon | MultiPolygon;
}
/**
 * This interface was referenced by `CountArea`'s JSON-Schema
 * via the `definition` "Polygon".
 */
export interface Polygon {
  type: "Polygon";
  /**
   * @minItems 1
   */
  coordinates: LinearRing[];
}
/**
 * This interface was referenced by `CountArea`'s JSON-Schema
 * via the `definition` "MultiPolygon".
 */
export interface MultiPolygon {
  type: "MultiPolygon";
  /**
   * @minItems 1
   */
  coordinates: LinearRing[][];
}
/**
 * A Christmas Bird Count circle. Every count circle is 15 miles across, so its center defines it.
 *
 * This interface was referenced by `BirdingSchema`'s JSON-Schema
 * via the `definition` "count-circle".
 */
export interface CountCircle {
  center: LatLng;
}
/**
 * A point in decimal degrees (WGS 84).
 *
 * This interface was referenced by `BirdingSchema`'s JSON-Schema
 * via the `definition` "lat-lng".
 */
export interface LatLng {
  lat: number;
  lng: number;
}
/**
 * The eBird API 2.0 hotspot fields both cores read. eBird sends more fields; they are allowed and ignored.
 *
 * This interface was referenced by `BirdingSchema`'s JSON-Schema
 * via the `definition` "ebird-hotspot".
 */
export interface EbirdHotspot {
  locId: string;
  locName: string;
  lat: number;
  lng: number;
  numSpeciesAllTime?: number;
  latestObsDt?: string;
}
/**
 * The eBird API 2.0 observation fields both cores read. eBird omits howMany when a species was marked present without a count. eBird sends more fields; they are allowed and ignored.
 *
 * This interface was referenced by `BirdingSchema`'s JSON-Schema
 * via the `definition` "ebird-observation".
 */
export interface EbirdObservation {
  speciesCode: string;
  comName: string;
  sciName: string;
  locId: string;
  locName: string;
  obsDt: string;
  howMany?: number;
  lat: number;
  lng: number;
  subId: string;
  obsValid?: boolean;
}
