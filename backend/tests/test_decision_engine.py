from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient
from app.config import settings
from app.decision_engine import evaluate_irrigation
from app.main import app
from app.schemas import ActionDecision, MesureCapteurIn

client = TestClient(app)


def _mesure(**overrides) -> MesureCapteurIn:
    base = {
        "capteur_id": 1,
        "parcelle_id": 1,
        "humidite_sol_pct": 22.0,
        "temperature_c": 29.0,
        "vent_kmh": 8.0,
        "pluie_prevue_12h_mm": 0.0,
        "probabilite_pluie": 0.0,
        "et0_mm": 5.0,
        "heure_locale": 7,
        "derniere_mesure_at": datetime.now(timezone.utc),
    }
    base.update(overrides)
    return MesureCapteurIn(**base)


def test_t01_api_rejects_missing_or_invalid_key() -> None:
    payload = _mesure().model_dump(mode="json")
    assert client.post("/decisions/evaluate", json=payload).status_code == 401
    assert (
        client.post(
            "/decisions/evaluate",
            json=payload,
            headers={"X-API-Key": "mauvaise-cle"},
        ).status_code
        == 401
    )


def test_t02_health_endpoint() -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_t03_blocks_when_rain_forecast_exceeds_thresholds() -> None:
    mesure = _mesure(pluie_prevue_12h_mm=12.0, probabilite_pluie=0.85)
    decision = evaluate_irrigation(mesure, debit_pompe_l_min=30.0)
    assert decision.action == ActionDecision.BLOQUE_PLUIE
    assert decision.duree_sec == 0
    assert decision.eau_economisee_l > 0


def test_t04_defers_when_hot_or_windy() -> None:
    mesure = _mesure(humidite_sol_pct=20.0, temperature_c=38.0, vent_kmh=24.0)
    decision = evaluate_irrigation(mesure, debit_pompe_l_min=30.0)
    assert decision.action == ActionDecision.REPORTE_HEURE_FRAICHE
    assert decision.duree_sec == 0


def test_t05_irrigates_when_dry_and_favorable() -> None:
    mesure = _mesure(humidite_sol_pct=19.0, temperature_c=27.0, vent_kmh=6.0)
    decision = evaluate_irrigation(mesure, debit_pompe_l_min=30.0)
    assert decision.action == ActionDecision.ARROSER
    assert 60 <= decision.duree_sec <= settings.max_duration_sec


def test_t06_optimal_when_moisture_high() -> None:
    mesure = _mesure(humidite_sol_pct=48.0)
    decision = evaluate_irrigation(mesure, debit_pompe_l_min=30.0)
    assert decision.action == ActionDecision.OPTIMAL
    assert decision.duree_sec == 0


def test_t07_marks_sensor_offline_after_timeout() -> None:
    old_ts = datetime.now(timezone.utc) - timedelta(minutes=settings.sensor_timeout_min + 15)
    mesure = _mesure(derniere_mesure_at=old_ts)
    decision = evaluate_irrigation(mesure, debit_pompe_l_min=30.0)
    assert decision.statut_capteur == "HORS_LIGNE"