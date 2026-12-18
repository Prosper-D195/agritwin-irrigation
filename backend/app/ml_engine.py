from pathlib import Path
import numpy as np
import onnxruntime as ort
from app.config import settings


class MoisturePredictor:
    def __init__(self, model_path: str | None = None) -> None:
        path = Path(model_path or settings.onnx_model_path)
        self._session: ort.InferenceSession | None = None
        if path.exists():
            self._session = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])

    @property
    def is_loaded(self) -> bool:
        return self._session is not None

    def predict_h24(
        self,
        humidite_sol_pct: float,
        temperature_c: float,
        vent_kmh: float,
        pluie_prevue_12h_mm: float,
        et0_mm: float,
    ) -> float:
        if self._session is not None:
            features = np.array(
                [[humidite_sol_pct, temperature_c, vent_kmh, pluie_prevue_12h_mm, et0_mm]],
                dtype=np.float32,
            )
            input_name = self._session.get_inputs()[0].name
            pred = self._session.run(None, {input_name: features})[0]
            value = float(np.asarray(pred).reshape(-1)[0])
            return round(min(max(value, 0.0), 100.0), 2)

        # Repli déterministe si l'artefact ONNX n'est pas encore généré
        delta = (pluie_prevue_12h_mm * 1.1) - (et0_mm * 1.4) - (max(0.0, temperature_c - 30.0) * 0.25) - (vent_kmh * 0.08)
        return round(min(max(humidite_sol_pct + delta, 0.0), 100.0), 2)