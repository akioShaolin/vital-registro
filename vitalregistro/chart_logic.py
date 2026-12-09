"""Time projection and bounded hit testing, independent of Kivy."""
from dataclasses import dataclass

@dataclass(frozen=True)
class ChartPoint:
    x: float
    y: float
    record: object
    field: str


def project_x(moment, first, last, left, width):
    seconds = (last - first).total_seconds()
    return left + width * ((moment - first).total_seconds() / seconds if seconds else .5)


def hit_points(points, x, y, tolerance):
    """Return closest hits only; exact overlaps remain available for disambiguation."""
    hits = [((p.x-x)**2 + (p.y-y)**2, i, p) for i, p in enumerate(points)
            if (p.x-x)**2 + (p.y-y)**2 <= tolerance**2]
    hits.sort(key=lambda item: (item[0], item[1]))
    if not hits:
        return []
    nearest = hits[0][0]
    return [p for distance, _, p in hits if abs(distance - nearest) < 1e-6]


def point_text(point):
    labels = {"systolic": ("Sistólica", "mmHg"), "diastolic": ("Diastólica", "mmHg"),
              "pulse": ("Pulso", "bpm"), "weight": ("Peso", "kg"), "glucose": ("Glicemia", "mg/dL")}
    from .models import CONTEXTS
    record = point.record
    name, unit = labels[point.field]
    value = str(getattr(record, point.field)).replace(".", ",")
    text = f"{record.measured_at:%d/%m/%Y %H:%M}\n{name}: {value} {unit}"
    if record.kind == "glicemia":
        text += "\n" + CONTEXTS[record.context]
    return text


def scale_bounds(values):
    """Visual padding only; no reference ranges or clinical interpretation."""
    values = list(values)
    if not values:
        return (0., 1.)
    low, high = min(values), max(values)
    margin = max((high - low) * .15, 1.)
    return max(0., low - margin), high + margin


def axis_scales(records, fields):
    dual = "systolic" in fields and "pulse" in fields
    left = [f for f in fields if not (dual and f == "pulse")]
    scales = {"left": scale_bounds(float(getattr(r, f)) for r in records for f in left)}
    if dual:
        scales["right"] = scale_bounds(float(r.pulse) for r in records)
    return scales


def record_hits(points, x, y, tolerance):
    """Nearest physical markers, then one choice per UUID (not timestamp)."""
    seen = set()
    result = []
    for point in hit_points(points, x, y, tolerance):
        if point.record.id not in seen:
            seen.add(point.record.id)
            result.append(point)
    return result


def selected_points(points, record_id):
    return [p for p in points if p.record.id == record_id]


def record_text(record):
    from .models import FIELDS, CONTEXTS
    lines = [f"{record.measured_at:%d/%m/%Y %H:%M}"]
    labels = {"systolic": ("Sistólica", "mmHg"), "diastolic": ("Diastólica", "mmHg"),
              "pulse": ("Pulso", "bpm"), "weight": ("Peso", "kg"), "glucose": ("Glicemia", "mg/dL")}
    for field in FIELDS[record.kind]:
        if field == "context":
            lines.append("Contexto: " + CONTEXTS[record.context])
        else:
            label, unit = labels[field]
            value = str(getattr(record, field)).replace(".", ",")
            lines.append(f"{label}: {value} {unit}")
    return "\n".join(lines)
