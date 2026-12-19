import type { DecisionResponse } from "../types/api";

interface Props {
  decision: DecisionResponse;
}

export function DecisionCard({ decision }: Props) {
  return (
    <section aria-label="Décision d'irrigation">
      <h2>Parcelle #{decision.parcelle_id}</h2>
      <p>Action : <strong>{decision.action}</strong></p>
      <p>Durée : {decision.duree_sec} s</p>
      <p>Prévision h+24 : {decision.humidite_predite_h24_pct.toFixed(1)} %</p>
      <p>Eau économisée : {decision.eau_economisee_l.toFixed(2)} L</p>
      <p>Capteur : {decision.statut_capteur}</p>
      <p>{decision.justification}</p>
    </section>
  );
}