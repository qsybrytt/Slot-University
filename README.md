# Slot | CET 2455 group project

Three Python modules work together to schedule appointments. The local demo runs without API keys, pip installs or cloud accounts. Use fictional names and keep the demo on localhost. Anyone who can reach the interface can manage the shared schedule.

## Run the full app

1. Install Python 3.10 or later. In GitHub, select **Code → Download ZIP** and extract the archive, or clone the repository.
2. In VS Code, open the folder containing **server.py**. Select **Terminal → New Terminal**.
3. Run `python server.py`. On Windows try `py server.py` if needed. On macOS or Linux use `python3 server.py`.
4. Open [the booking page](http://127.0.0.1:5050/) on that computer. Keep the terminal open. Press Ctrl+C to stop both services.

Each computer creates its own SQLite file, `appointments.db`. For a shared class demo use two browser tabs on one computer. GitHub shares the code only.

## Demo in two minutes

1. Enter Bryan and request “tomorrow at 2 PM”. If the office is closed, pick a suggested weekday slot. Check the preview and click **Confirm booking**.
2. As Alex, request the exact same day and time. Show the conflict, select a different opening and confirm it.
3. Refresh to show that both records persist. Move one appointment and cancel the other.

## How the team fits together

| Role | Files | Responsibility |
|---|---|---|
| AI 1 · Reception | index.html, reception.py | Collect the name and turn the request into a date and time. Local parsing works offline. Gemini is optional for harder messages. |
| AI 2 · Manager (Bryan) | manager.py, test_manager.py | Validate the request and compare it with active bookings. Return availability and up to three alternatives. |
| AI 3 · Booking | booking.py | Read SQLite, recheck availability inside a transaction, save confirmed bookings, move and cancel appointments. |

The shared server.py starts the web service on port 5050 and the core service on 5051. Booking calls the manager directly. A preview does not hold a slot. If two people confirm the same time, the second check and database uniqueness rule prevent a double booking.

## Present AI 2 separately

Run `python manager.py` for a fixed example. Friday at 4:30 PM is taken. The next three openings are Monday at 9:00, 9:30 and 10:00 AM. Run `python -m unittest -v test_manager` to check the rules.

“My module checks whether a requested time is valid and free. We use 30-minute appointments, Monday through Friday, starting from 9 AM through 4:30 PM. If a time is taken or outside business hours, I search the next seven days for up to three openings. The booking module checks again before saving.”

AI 2 and AI 3 use deterministic rules. The optional command `python server.py manager` starts a standalone API on port 5052 for testing only. See [AI 2 examples](AI2.md).

## Work together

Clone the repo to contribute. Create a branch per role, for example `git switch -c ai2-manager`. Agree on changes to server.py and the customer, date and time fields. Run the full suite before opening a pull request.

```sh
python -m unittest -v test_manager test_local test_system
```

Keep databases and credentials out of Git. See [Lab guide](LAB.md) for the optional two-VM lab, Flask, Gemini and API examples.

