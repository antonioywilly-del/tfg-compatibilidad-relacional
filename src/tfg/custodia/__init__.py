"""Custodia persistente de ensayo y gestor operativo TEST. Sin respuestas de estudio reales."""
from .config import CONTRATO_VERSION, ENTORNO_TEST, ConfigCustodia
from .store import Custodia, ErrorCustodia

__all__ = [
    "CONTRATO_VERSION",
    "ENTORNO_TEST",
    "ConfigCustodia",
    "Custodia",
    "ErrorCustodia",
]
