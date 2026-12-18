from pathlib import Path
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType


def generate_synthetic_dataset(n_samples: int = 3000, seed: int = 42) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)

    humidite = rng.uniform(8.0, 65.0, size=n_samples)
    temperature = rng.uniform(20.0, 46.0, size=n_samples)
    vent = rng.uniform(0.0, 35.0, size=n_samples)
    pluie_12h = rng.exponential(scale=3.0, size=n_samples).clip(0.0, 60.0)
    et0 = rng.uniform(2.5, 10.5, size=n_samples)

    X = np.column_stack([humidite, temperature, vent, pluie_12h, et0]).astype(np.float32)

    delta = (
        pluie_12h * 1.1
        - et0 * 1.4
        - np.maximum(0.0, temperature - 30.0) * 0.25
        - vent * 0.08
        + rng.normal(0.0, 1.2, size=n_samples)
    )
    y = np.clip(humidite + delta, 0.0, 100.0).astype(np.float32)
    return X, y


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    onnx_path = out_dir / "modele_humidite.onnx"

    X, y = generate_synthetic_dataset()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestRegressor(n_estimators=80, max_depth=12, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    print(f"MAE test (humidité h+24): {mae:.2f} %")

    initial_type = [("float_input", FloatTensorType([None, 5]))]
    onnx_model = convert_sklearn(model, initial_types=initial_type, target_opset=17)
    onnx_path.write_bytes(onnx_model.SerializeToString())
    print(f"Modèle exporté: {onnx_path}")


if __name__ == "__main__":
    main()