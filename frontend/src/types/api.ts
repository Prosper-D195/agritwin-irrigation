export type ActionDecision =
  | "ARROSER"
  | "BLOQUE_PLUIE"
  | "REPORTE_HEURE_FRAICHE"
  | "OPTIMAL";

export interface DecisionResponse {
  parcelle_id: number;
  action: ActionDecision;
  duree_sec: number;
  humidite_predite_h24_pct: number;
  eau_economisee_l: number;
  statut_capteur: "EN_LIGNE" | "HORS_LIGNE";
  justification: string;
}

export interface MesurePayload {
  capteur_id: number;
  parcelle_id: number;
  humidite_sol_pct: number;
  temperature_c: number;
  vent_kmh: number;
  pluie_prevue_12h_mm: number;
  probabilite_pluie: number;
  et0_mm: number;
  heure_locale: number;
  derniere_mesure_at: string;
}

export interface HealthResponse {
  status: string;
  onnx_loaded: boolean;
}