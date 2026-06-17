from datetime import date, timedelta


def get_week_number(d: date = None) -> int:
    """Get ISO week number for a date."""
    if d is None:
        d = date.today()
    return d.isocalendar()[1]


def get_week_label(year: int, week: int) -> str:
    return f"第{week}周"


def get_current_year_week():
    today = date.today()
    iso = today.isocalendar()
    return iso[0], iso[1]


def get_month_from_week(year: int, week: int) -> int:
    """Get the month that a given ISO week falls in.
    Uses Thursday of the week as the reference day (ISO week definition)."""
    jan4 = date(year, 1, 4)
    # Jan 4 is always in week 1
    week1_monday = jan4 - timedelta(days=jan4.weekday())
    target_thursday = week1_monday + timedelta(weeks=week - 1, days=3)
    return target_thursday.month


def get_weeks_in_month(year: int, month: int) -> list:
    """Get all ISO week numbers that have days in the given month."""
    weeks = set()
    import calendar
    _, days = calendar.monthrange(year, month)
    for d in range(1, days + 1):
        iso = date(year, month, d).isocalendar()
        # Only include weeks that belong to the correct year
        if iso[0] == year:
            weeks.add(iso[1])
    return sorted(weeks)
