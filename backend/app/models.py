from datetime import datetime
from geoalchemy2 import Geometry
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Parcelle(Base):
    __tablename__ = "parcelles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nom: Mapped[str] = mapped_column(String(120), nullable=False)
    culture: Mapped[str] = mapped_column(String(80), nullable=False)
    type_sol: Mapped[str] = mapped_column(String(60), nullable=False)
    debit_pompe_l_min: Mapped[float] = mapped_column(Float, nullable=False)
    geom: Mapped[str] = mapped_column(Geometry("POLYGON", srid=4326), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    capteurs: Mapped[list["Capteur"]] = relationship(back_populates="parcelle", cascade="all, delete-orphan")


class Capteur(Base):
    __tablename__ = "capteurs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    parcelle_id: Mapped[int] = mapped_column(ForeignKey("parcelles.id", ondelete="CASCADE"), nullable=False)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    geom: Mapped[str] = mapped_column(Geometry("POINT", srid=4326), nullable=False)
    derniere_mesure_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    parcelle: Mapped["Parcelle"] = relationship(back_populates="capteurs")