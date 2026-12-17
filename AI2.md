# AI 2 | Scheduling Manager | Bryan Tejeda

## Run separately

Run these commands from the project folder. The first runs a simulation with a fixed clock, the second runs four tests and the last starts the optional API. Stop it with Ctrl+C.

    python manager.py
    python -m unittest -v test_manager
    python server.py manager

## Try a conflict in PowerShell

With the API running, open another terminal. This example marks the next weekday at 2 PM as occupied.

    $d = (Get-Date).AddDays(1)
    while ($d.DayOfWeek -in 'Saturday','Sunday') { $d = $d.AddDays(1) }
    $day = $d.ToString('yyyy-MM-dd')
    $body = @{customer='Bryan';date=$day;time='14:00';occupied=@("$day 14:00")} | ConvertTo-Json
    Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5052/check -ContentType application/json -Body $body

Expect taken and three alternatives starting at 14:30. Omitting occupied simulates an empty calendar.

## How the manager works

1. AI 1 collects customer, date and time. AI 3 reads active start times from SQLite and calls check(request, occupied, now=None) in manager.py. The integrated app does not need port 5052.
2. validate trims the name and parses the date and time. check requires a future start within 90 days, on the hour or half hour.
3. open_slot accepts Monday to Friday, 09:00 through 16:30. All appointments last 30 minutes, so comparing start times is enough to detect a conflict.
4. A set of local YYYY-MM-DD HH:MM strings supports fast membership checks. The result includes available, reason and alternatives. A closed or taken time triggers a search in 30-minute steps for up to three openings within seven days and the booking window.
5. A preview writes nothing. AI 3 runs the check again inside a transaction before saving. A unique index prevents duplicate active starts.

The standalone API returns HTTP 200 for available, taken or closed and HTTP 400 for invalid input.
