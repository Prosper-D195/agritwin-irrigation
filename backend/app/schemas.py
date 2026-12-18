from datetime import datetime
from enum import Enum
from typing import Any, Literal
from pydantic import BaseModel, Field


class ActionDecision(str, Enum):
    ARROSER = "ARROSER"
    REPORTE_HEURE_FRAICHE = "REPORTE_HEURE_FRAICHE"
    BLOQUE_PLUIE = "BLOQUE_PLUIE"
    OPTIMAL = "OPTIMAL"


class ParcelleImportGeoJSON(BaseModel):
    nom: str = Field(..., min_length=1, max_length=120)
    culture: str = Field(..., min_length=1, max_length=80)
    type_sol: str = Field(..., min_length=1, max_length=60)
    debit_pompe_l_min: float = Field(..., gt=0)
    geometry: dict[str, Any]


class CapteurCreate(BaseModel):
    parcelle_id: int
    code: str = Field(..., min_length=1, max_length=64)
    longitude: float = Field(..., ge=-180, le=180)
    latitude: float = Field(..., ge=-90, le=90)


class MesureCapteurIn(BaseModel):
    capteur_id: int
    parcelle_id: int
    humidite_sol_pct: float = Field(..., ge=0, le=100)
    temperature_c: float = Field(..., ge=-10, le=65)
    vent_kmh: float = Field(default=0.0, ge=0, le=200)
    pluie_prevue_12h_mm: float = Field(default=0.0, ge=0, le=500)
    probabilite_pluie: float = Field(default=0.0, ge=0, le=1)
    et0_mm: float = Field(default=5.0, ge=0, le=25)
    heure_locale: int = Field(default=7, ge=0, le=23)
    derniere_mesure_at: datetime | None = None


class DecisionResponse(BaseModel):
    parcelle_id: int
    action: ActionDecision
    duree_sec: int = Field(..., ge=0)
    humidite_predite_h24_pct: float = Field(..., ge=0, le=100)
    eau_economisee_l: float = Field(..., ge=0)
    statut_capteur: Literal["EN_LIGNE", "HORS_LIGNE"]
    justification: str