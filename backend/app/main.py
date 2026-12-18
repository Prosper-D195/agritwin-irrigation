import hmac
from fastapi import Depends, FastAPI, Header, HTTPException, status
from app.config import settings
from app.decision_engine import evaluate_irrigation
from app.ml_engine import MoisturePredictor
from app.schemas import DecisionResponse, MesureCapteurIn

app = FastAPI(title="AgriTwin-Irrigation API", version="2.1.0")
predictor = MoisturePredictor()


def verify_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> None:
    if not x_api_key or not hmac.compare_digest(x_api_key, settings.api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Clé API invalide ou manquante",
        )


@app.get("/health")
def health() -> dict[str, str | bool]:
    return {
        "status": "ok",
        "onnx_loaded": predictor.is_loaded,
    }


@app.post("/decisions/evaluate", response_model=DecisionResponse, dependencies=[Depends(verify_api_key)])
def evaluate_decision(mesure: MesureCapteurIn, debit_pompe_l_min: float = 30.0) -> DecisionResponse:
    return evaluate_irrigation(mesure=mesure, debit_pompe_l_min=debit_pompe_l_min, predictor=predictor)