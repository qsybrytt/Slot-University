"""AI 2 — Bryan Tejeda. Pure scheduling logic, independent of HTTP and SQL."""
from datetime import datetime, timedelta
import re


class Invalid(ValueError):
    pass


def validate(request):
    if not isinstance(request, dict):
        raise Invalid("Expected a JSON object")
    name = request.get("customer")
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 60:
        raise Invalid("Enter a name (1–60 characters)")
    stamp = f"{request.get('date')} {request.get('time')}"
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}", stamp):
        raise Invalid("Use YYYY-MM-DD and HH:MM")
    try:
        start = datetime.strptime(stamp, "%Y-%m-%d %H:%M")
    except ValueError:
        raise Invalid("Invalid date or time")
    return name.strip(), start


def check(request, occupied, now=None):
    """occupied contains active starts in local YYYY-MM-DD HH:MM format."""
    now = now or datetime.now()
    name, start = validate(request)
    if (start.date() - now.date()).days > 90:
        raise Invalid("Booking window is 90 days")
    if start <= now:
        raise Invalid("Choose a future time")
    if start.minute not in (0, 30):
        raise Invalid("Appointments start at :00 or :30")

    def open_slot(t):
        return t.weekday() < 5 and 9 <= t.hour < 17

    def key(t):
        return t.strftime("%Y-%m-%d %H:%M")

    reason = "closed" if not open_slot(start) else (
        "taken" if key(start) in occupied else "available")
    options = []
    if reason != "available":
        # Search forward up to seven days, respecting the booking horizon.
        for i in range(1, 337):
            t = start + timedelta(minutes=30*i)
            if (t.date() - now.date()).days > 90:
                break
            if open_slot(t) and key(t) not in occupied:
                options.append(key(t))
                if len(options) == 3:
                    break
    return dict(customer=name, date=request["date"], time=request["time"],
                available=reason == "available", reason=reason, alternatives=options)


if __name__ == "__main__":
    print(check(dict(customer="Bryan", date="2030-01-04", time="16:30"),
                {"2030-01-04 16:30"}, datetime(2030, 1, 1)))
