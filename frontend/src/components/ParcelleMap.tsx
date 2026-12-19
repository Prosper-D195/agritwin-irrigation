import { useEffect, useRef } from "react";
import L from "leaflet";

export interface GeoJsonGeometry {
  type: "Polygon" | "MultiPolygon";
  coordinates: unknown;
}

export interface GeoJsonFeatureCollection {
  type: "FeatureCollection";
  features: Array<{
    type: "Feature";
    properties?: Record<string, unknown>;
    geometry: GeoJsonGeometry;
  }>;
}

interface Props {
  geojson?: GeoJsonFeatureCollection | null;
  onImportGeoJson?: (data: GeoJsonFeatureCollection) => void;
}

export function ParcelleMap({ geojson, onImportGeoJson }: Props) {
  const mapContainerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);
  const layerRef = useRef<L.GeoJSON | null>(null);

  useEffect(() => {
    if (!mapContainerRef.current || mapRef.current) return;

    const map = L.map(mapContainerRef.current).setView([14.7167, -17.4677], 13);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
    }).addTo(map);

    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
      layerRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    if (layerRef.current) {
      layerRef.current.remove();
      layerRef.current = null;
    }

    if (geojson && geojson.features.length > 0) {
      const layer = L.geoJSON(geojson as unknown as GeoJSON.GeoJsonObject).addTo(map);
      layerRef.current = layer;
      const bounds = layer.getBounds();
      if (bounds.isValid()) {
        map.fitBounds(bounds, { padding: [20, 20] });
      }
    }
  }, [geojson]);

  function handleFileChange(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file || !onImportGeoJson) return;

    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(String(reader.result)) as GeoJsonFeatureCollection;
        if (parsed.type === "FeatureCollection" && Array.isArray(parsed.features)) {
          onImportGeoJson(parsed);
        }
      } catch {
        // Fichier GeoJSON invalide ignoré côté UI
      }
    };
    reader.readAsText(file);
  }

  function handleExport() {
    if (!geojson) return;
    const blob = new Blob([JSON.stringify(geojson, null, 2)], {
      type: "application/geo+json",
    });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "parcelle_export.geojson";
    link.click();
    URL.revokeObjectURL(url);
  }

  return (
    <section aria-label="Carte parcelle">
      <div style={{ display: "flex", gap: "0.5rem", marginBottom: "0.5rem" }}>
        <label>
          Importer GeoJSON
          <input type="file" accept=".geojson,application/json" onChange={handleFileChange} />
        </label>
        <button type="button" onClick={handleExport} disabled={!geojson}>
          Exporter GeoJSON
        </button>
      </div>
      <div
        ref={mapContainerRef}
        data-testid="parcelle-map-canvas"
        style={{ height: "320px", width: "100%" }}
      />
    </section>
  );
}