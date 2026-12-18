from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    api_key: str = "change-me-agritwin-secret"
    max_duration_sec: int = 600
    sensor_timeout_min: int = 30
    polling_interval_sec: int = 10

    rain_block_mm: float = 5.0
    rain_block_prob: float = 0.60
    heat_temp_c: float = 32.0
    wind_max_kmh: float = 20.0
    moisture_low_pct: float = 28.0
    moisture_high_pct: float = 42.0

    database_url: str = "postgresql://agritwin:change-me@db:5432/agritwin_db"
    mqtt_host: str = "mosquitto"
    mqtt_port: int = 1883
    open_meteo_url: str = "https://api.open-meteo.com/v1/forecast"
    onnx_model_path: str = "ml_training/modele_humidite.onnx"


settings = Settings()