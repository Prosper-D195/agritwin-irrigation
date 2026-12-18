from datetime import datetime, timedelta, timezone
from app.config import settings
from app.ml_engine import MoisturePredictor
from app.schemas import ActionDecision, DecisionResponse, MesureCapteurIn


def is_sensor_online(last_seen: datetime | None, now: datetime | None = None) -> bool:
    if last_seen is None:
        return False
    current_time = now or datetime.now(timezone.utc)
    if last_seen.tzinfo is None:
        last_seen = last_seen.replace(tzinfo=timezone.utc)
    return (current_time - last_seen) <= timedelta(minutes=settings.sensor_timeout_min)


def evaluate_irrigation(
    mesure: MesureCapteurIn,
    debit_pompe_l_min: float,
    predictor: MoisturePredictor | None = None,
    now: datetime | None = None,
) -> DecisionResponse:
    engine = predictor or MoisturePredictor()
    online = is_sensor_online(mesure.derniere_mesure_at, now=now)
    statut_capteur = "EN_LIGNE" if online else "HORS_LIGNE"

    predicted_h24 = engine.predict_h24(
        humidite_sol_pct=mesure.humidite_sol_pct,
        temperature_c=mesure.temperature_c,
        vent_kmh=mesure.vent_kmh,
        pluie_prevue_12h_mm=mesure.pluie_prevue_12h_mm,
        et0_mm=mesure.et0_mm,
    )

    debit_sec = max(debit_pompe_l_min, 0.1) / 60.0
    baseline_duree = min(settings.max_duration_sec, int((settings.moisture_high_pct - mesure.humidite_sol_pct) * 18))
    baseline_duree = max(baseline_duree, 0)

    # 1. Blocage pluie prévue
    if (
        mesure.pluie_prevue_12h_mm >= settings.rain_block_mm
        and mesure.probabilite_pluie >= settings.rain_block_prob
    ):
        eau_economisee = round(baseline_duree * debit_sec, 2)
        return DecisionResponse(
            parcelle_id=mesure.parcelle_id,
            action=ActionDecision.BLOQUE_PLUIE,
            duree_sec=0,
            humidite_predite_h24_pct=predicted_h24,
            eau_economisee_l=eau_economisee,
            statut_capteur=statut_capteur,
            justification=(
                f"Pluie prévue ({mesure.pluie_prevue_12h_mm:.1f} mm, "
                f"probabilité {mesure.probabilite_pluie:.0%}) supérieure aux seuils configurés."
            ),
        )

    # 2. Humidité déjà satisfaisante
    if mesure.humidite_sol_pct >= settings.moisture_high_pct:
        return DecisionResponse(
            parcelle_id=mesure.parcelle_id,
            action=ActionDecision.OPTIMAL,
            duree_sec=0,
            humidite_predite_h24_pct=predicted_h24,
            eau_economisee_l=0.0,
            statut_capteur=statut_capteur,
            justification=(
                f"Humidité du sol ({mesure.humidite_sol_pct:.1f}%) déjà dans la plage cible "
                f"(>= {settings.moisture_high_pct:.0f}%)."
            ),
        )

    # 3. Besoin d'irrigation : report si chaleur ou vent forts
    if mesure.humidite_sol_pct < settings.moisture_low_pct:
        if mesure.temperature_c >= settings.heat_temp_c or mesure.vent_kmh >= settings.wind_max_kmh:
            eau_economisee = round(baseline_duree * debit_sec * 0.25, 2)
            return DecisionResponse(
                parcelle_id=mesure.parcelle_id,
                action=ActionDecision.REPORTE_HEURE_FRAICHE,
                duree_sec=0,
                humidite_predite_h24_pct=predicted_h24,
                eau_economisee_l=eau_economisee,
                statut_capteur=statut_capteur,
                justification=(
                    f"Sol sec ({mesure.humidite_sol_pct:.1f}%), mais conditions défavorables "
                    f"(T={mesure.temperature_c:.1f}°C, vent={mesure.vent_kmh:.1f} km/h)."
                ),
            )

        manque_pct = settings.moisture_high_pct - mesure.humidite_sol_pct
        duree_sec = min(settings.max_duration_sec, max(60, int(manque_pct * 20)))
        return DecisionResponse(
            parcelle_id=mesure.parcelle_id,
            action=ActionDecision.ARROSER,
            duree_sec=duree_sec,
            humidite_predite_h24_pct=predicted_h24,
            eau_economisee_l=0.0,
            statut_capteur=statut_capteur,
            justification=(
                f"Humidité sous le seuil ({mesure.humidite_sol_pct:.1f}% < {settings.moisture_low_pct:.0f}%) "
                f"avec fenêtre météo favorable."
            ),
        )

    return DecisionResponse(
        parcelle_id=mesure.parcelle_id,
        action=ActionDecision.OPTIMAL,
        duree_sec=0,
        humidite_predite_h24_pct=predicted_h24,
        eau_economisee_l=0.0,
        statut_capteur=statut_capteur,
        justification=(
            f"Humidité intermédiaire ({mesure.humidite_sol_pct:.1f}%) acceptable sans déclenchement."
        ),
    )