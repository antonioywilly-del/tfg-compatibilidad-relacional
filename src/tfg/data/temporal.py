"""Reglas temporales de elegibilidad (DEC-039 y DEC-067) en calendario civil exacto.

Integrado desde tools/verify_f1_20_temporal_rules.py sin dependencias de tools/:
- Mínimo de 3 meses de calendario (hasta respuesta propia si vigente; hasta ruptura si finalizada).
- Máximo de 12 meses de calendario desde la ruptura hasta la respuesta propia (si finalizada).
- Referente de satisfacción global de la relación completa (DEC-067); sin ventana fija ni tarjeta.
- Sin puntos medios inventados ante fechas aproximadas (AAAA o AAAA-MM): clasificación en
  PASS / FAIL / REVIEW mediante extremos de intervalo.
"""
from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass
from datetime import date, datetime
import re
from zoneinfo import ZoneInfo

PASS = "PASS"
FAIL = "FAIL"
REVIEW = "REVIEW"
SATISFACTION_SCOPE = "relacion_completa"


@dataclass(frozen=True)
class Span:
    lo: date
    hi: date
    precision: str = "day"

    def __post_init__(self) -> None:
        if self.lo > self.hi:
            raise ValueError("Intervalo de fechas invertido.")

    def export(self) -> dict[str, str]:
        return {
            "lo": self.lo.isoformat(),
            "hi": self.hi.isoformat(),
            "precision": self.precision,
        }


def parse_span(value: object) -> Span:
    if isinstance(value, Span):
        return value
    if isinstance(value, (tuple, list)):
        if len(value) != 2:
            raise ValueError("Un intervalo de fechas requiere exactamente dos extremos.")
        return Span(date.fromisoformat(value[0]), date.fromisoformat(value[1]), "interval")
    if not isinstance(value, str):
        raise ValueError("Formato de fecha no soportado.")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        d = date.fromisoformat(value)
        return Span(d, d, "day")
    if re.fullmatch(r"\d{4}-\d{2}", value):
        year, month = map(int, value.split("-"))
        return Span(date(year, month, 1), date(year, month, monthrange(year, month)[1]), "month")
    if re.fullmatch(r"\d{4}", value):
        year = int(value)
        return Span(date(year, 1, 1), date(year, 12, 31), "year")
    raise ValueError(f"Precisión de fecha no soportada ({value!r}); no inventar punto medio.")


def add_months(d: date, months: int) -> date:
    if not isinstance(d, date) or isinstance(d, datetime) or type(months) is not int:
        raise ValueError("Se requiere una fecha civil y un entero de meses.")
    total_months = d.year * 12 + d.month - 1 + months
    year, month_zero = divmod(total_months, 12)
    month = month_zero + 1
    return date(year, month, min(d.day, monthrange(year, month)[1]))


def response_day(timestamp: str, study_timezone: str) -> Span:
    if not study_timezone:
        raise ValueError("Zona horaria del estudio no especificada.")
    dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("Marca temporal sin desplazamiento horario requiere revisión.")
    local_day = dt.astimezone(ZoneInfo(study_timezone)).date()
    return Span(local_day, local_day, "verified_timestamp_day")


def spans_overlap(a: Span, b: Span) -> bool:
    return max(a.lo, b.lo) <= min(a.hi, b.hi)


def combine_statuses(values: list[str]) -> str:
    return FAIL if FAIL in values else REVIEW if REVIEW in values else PASS


def duration_cut(start: Span, endpoint: Span) -> str:
    if endpoint.lo < start.hi:
        return REVIEW
    if endpoint.lo >= add_months(start.hi, 3):
        return PASS
    if endpoint.hi < add_months(start.lo, 3):
        return FAIL
    return REVIEW


def recency_cut(end: Span, response: Span) -> str:
    if response.lo < end.hi:
        return REVIEW
    if response.hi <= add_months(end.lo, 12):
        return PASS
    if response.lo > add_months(end.hi, 12):
        return FAIL
    return REVIEW


def evaluate_individual_temporal(record: dict) -> dict:
    """Evalúa los cortes de 3 y 12 meses de calendario para un miembro individual."""
    state = record.get("state")
    if state in ("vigente", "actual"):
        state = "current"
    elif state == "finalizada":
        state = "ended"
    if state not in ("current", "ended"):
        return {"status": REVIEW, "reason": "state unresolved"}

    try:
        start = parse_span(record["start"])
        resp = parse_span(record["response"])
        endpoint = parse_span(record["end"]) if state == "ended" else resp
    except (KeyError, ValueError, TypeError):
        return {"status": REVIEW, "reason": "date unresolved or invalid"}

    if resp.lo != resp.hi or (state == "current" and record.get("end")):
        return {"status": REVIEW, "reason": "response day or current status unresolved"}

    checks = {"minimum_3_calendar_months": duration_cut(start, endpoint)}
    if state == "ended":
        checks["maximum_12_calendar_months_at_own_response"] = recency_cut(endpoint, resp)

    return {
        "status": combine_statuses(list(checks.values())),
        "checks": checks,
        "start": start.export(),
        "endpoint": endpoint.export(),
        "response": resp.export(),
        "satisfaction_scope": SATISFACTION_SCOPE,
    }


def evaluate_pair_temporal(member_h: dict, member_m: dict) -> dict:
    """Contrasta coherencia temporal bilateral sin promediar fechas ni inventar extremos."""
    members = [member_h, member_m]
    results = [evaluate_individual_temporal(m) for m in members]
    issues: list[str] = []

    if any(r["status"] == REVIEW and "checks" not in r for r in results):
        issues.append("unresolved individual chronology/date")
    if member_h.get("state") != member_m.get("state"):
        issues.append("state disagreement")
    if (
        not member_h.get("episode_id")
        or member_h.get("episode_id") != member_m.get("episode_id")
        or not all(m.get("same_episode_confirmed") is True for m in members)
    ):
        issues.append("common episode not confirmed")
    if any(m.get("state_at_response", m.get("state")) != m.get("state") for m in members):
        issues.append("relationship status inconsistent at response")
    if any(m.get("reconciliation") and not m.get("episode_resolved") for m in members):
        issues.append("reconciliation/episode unresolved")

    try:
        if not spans_overlap(parse_span(member_h["start"]), parse_span(member_m["start"])):
            issues.append("start anchors incompatible; no average/union exclusion")
        st_h = "ended" if member_h.get("state") in ("ended", "finalizada") else member_h.get("state")
        st_m = "ended" if member_m.get("state") in ("ended", "finalizada") else member_m.get("state")
        if st_h == st_m == "ended":
            if not spans_overlap(parse_span(member_h["end"]), parse_span(member_m["end"])):
                issues.append("breakup anchors incompatible; no average/union exclusion")
            if (
                not member_h.get("event_id")
                or member_h.get("event_id") != member_m.get("event_id")
                or not all(m.get("same_event_confirmed") is True for m in members)
            ):
                issues.append("same breakup event not confirmed")
    except (KeyError, ValueError, TypeError):
        issues.append("shared anchors unresolved")

    eligibility = REVIEW if issues else combine_statuses([r["status"] for r in results])
    return {
        "eligibility_cut_status": eligibility,
        "overall_temporal_status": eligibility,
        "individual": results,
        "review_reasons": issues,
        "member_anchor_intervals_preserved": True,
        "satisfaction_scope": SATISFACTION_SCOPE,
    }
