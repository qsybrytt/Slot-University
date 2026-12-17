# Optional lab | Two Ubuntu virtual machines

For the single-computer demo follow the [README](README.md). For a distributed demo, copy the project to both machines. Use a VirtualBox host-only network for private traffic and NAT for package installation. Find the private addresses with ip -br addr. Set both system clocks to New York time.

## On both machines

Open a terminal in the project directory. Use the same private ASCII team key on both machines. Install python3-venv if needed.

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    export TZ=America/New_York
    read -rsp 'Team key: ' TEAM_KEY; export TEAM_KEY; echo

## VM2 | Manager and booking

Replace 192.168.56.102 in both examples with the private IP of VM2.

    BIND=192.168.56.102 python server.py core --flask

## VM1 | Reception and web page

Optional Gemini support sends hard-to-parse messages to Google. Use fictional data. Skip these two commands for local parsing only. Enter a JSON-capable model ID without the models/ prefix.

    read -rsp 'Gemini key: ' GEMINI_API_KEY; export GEMINI_API_KEY; echo
    read -rp 'Model ID: ' GEMINI_MODEL; export GEMINI_MODEL

Start the web service.

    CORE_URL=http://192.168.56.102:5051 python server.py web --flask

Open http://127.0.0.1:5050 inside VM1. If requests fail, check the team key, IP and private TCP access to port 5051. Keep the services off the public internet.

## API reference

Use POST with JSON. VM1 forwards requests with X-Team-Key. Replace the date placeholder with a future weekday.

    /chat        {"customer":"Alex","message":"tomorrow at 2 PM"}
    /check       {"customer":"Alex","date":"YYYY-MM-DD","time":"14:00"}
    /book        {"customer":"Alex","date":"YYYY-MM-DD","time":"14:00"}
    /list        {}
    /reschedule  {"id":1,"date":"YYYY-MM-DD","time":"15:00"}
    /cancel      {"id":1}

Use the actual ID returned by booking. A conflict can return HTTP 200 with available=false. Look for status Booked to verify a new booking. A failed move preserves the original reservation.
