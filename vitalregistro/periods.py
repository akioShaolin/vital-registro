from datetime import datetime, time, timedelta


def period_bounds(days, today=None):
    """Calendar days inclusive, ending at the end of today."""
    today = today or datetime.now().date()
    if days is None:
        return None, None
    return (datetime.combine(today - timedelta(days=days - 1), time.min),
            datetime.combine(today, time(23, 59)))


PRESETS = {"Últimos 7 dias": 7, "Últimos 30 dias": 30, "Todos os registros": None}
CUSTOM = "Período personalizado"


def custom_bounds(start, end):
    """Inclusive calendar days, without adding a day (also supports date.max)."""
    from datetime import date
    if type(start) is not date or type(end) is not date:
        raise ValueError("Selecione datas válidas para o intervalo.")
    if start > end:
        raise ValueError("A data inicial não pode ser posterior à data final.")
    return datetime.combine(start, time.min), datetime.combine(end, time.max)


class PeriodFilter:
    """Only applied filters live here; editor drafts never mutate this state."""
    def __init__(self):
        self.selected = "Últimos 7 dias"
        self.custom = None

    def preset(self, name):
        if name not in PRESETS:
            raise ValueError("Período desconhecido.")
        self.selected = name

    def apply(self, start, end):
        custom_bounds(start, end)
        self.custom = start, end
        self.selected = CUSTOM

    def bounds(self, today=None):
        if self.selected == CUSTOM:
            return custom_bounds(*self.custom)
        return period_bounds(PRESETS[self.selected], today)

    def draft(self, today=None):
        if self.custom:
            return self.custom
        start, end = self.bounds(today)
        today = today or datetime.now().date()
        return (start.date(), end.date()) if start else (today, today)
