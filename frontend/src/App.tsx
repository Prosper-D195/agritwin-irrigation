import { useState } from "react";
import { ApiError, evaluateDecision } from "./api/client";
import { DecisionCard } from "./components/DecisionCard";
import { ParcelleMap, type GeoJsonFeatureCollection } from "./components/ParcelleMap";
import { TwinChart } from "./components/TwinChart";
import type { DecisionResponse, MesurePayload } from "./types/api";

const DEFAULT_PAYLOAD: MesurePayload = {
  capteur_id: 1,
  parcelle_id: 1,
  humidite_sol_pct: 22.0,
  temperature_c: 31.0,
  vent_kmh: 8.0,
  pluie_prevue_12h_mm: 0.0,
  probabilite_pluie: 0.1,
  et0_mm: 5.0,
  heure_locale: 6,
  derniere_mesure_at: "2026-12-19T06:00:00Z",
};

export function App() {
  const [apiKey, setApiKey] = useState("");
  const [decision, setDecision] = useState<DecisionResponse | null>(null);
  const [history, setHistory] = useState<
    Array<{ label: string; humiditeH24: number; et0Mm: number; eauEconomiseeL: number }>
  >([]);
  const [geojson, setGeojson] = useState<GeoJsonFeatureCollection | null>(null);
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  async function handleEvaluate() {
    setLoading(true);
    setErrorMessage(null);
    try {
      const result = await evaluateDecision(DEFAULT_PAYLOAD, apiKey);
      setDecision(result);
      setHistory((prev) => [
        ...prev,
        {
          label: new Date().toLocaleTimeString(),
          humiditeH24: result.humidite_predite_h24_pct,
          et0Mm: DEFAULT_PAYLOAD.et0_mm,
          eauEconomiseeL: result.eau_economisee_l,
        },
      ]);
    } catch (err) {
      if (err instanceof ApiError) {
        if (err.status === 401) {
          setErrorMessage("Erreur 401 : clé API invalide ou manquante.");
        } else if (err.status === 422) {
          setErrorMessage("Erreur 422 : données de mesure invalides.");
        } else {
          setErrorMessage(`Erreur API (${err.status}).`);
        }
      } else {
        setErrorMessage("Impossible de joindre l'API backend.");
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <h1>AgriTwin-Irrigation</h1>

      <div>
        <label htmlFor="api-key-input">Clé API (X-API-Key)</label>
        <input
          id="api-key-input"
          type="password"
          value={apiKey}
          onChange={(e) => setApiKey(e.target.value)}
        />
        <button type="button" onClick={handleEvaluate} disabled={loading}>
          {loading ? "Chargement..." : "Évaluer l'irrigation"}
        </button>
      </div>

      {errorMessage && <p role="alert">{errorMessage}</p>}

      {!decision && !errorMessage && !loading && (
        <p>Aucune décision évaluée pour le moment.</p>
      )}

      {decision && <DecisionCard decision={decision} />}

      <TwinChart series={history} />

      <ParcelleMap geojson={geojson} onImportGeoJson={setGeojson} />
    </main>
  );
}

export default App;