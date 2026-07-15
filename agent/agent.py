import time
import requests
import win32evtlog

from config import SERVER_URL, IMPORTANT_EVENT_IDS

server = "localhost"
log_type = "Security"

last_record = 0

while True:

    hand = win32evtlog.OpenEventLog(server, log_type)

    flags = (
        win32evtlog.EVENTLOG_FORWARDS_READ |
        win32evtlog.EVENTLOG_SEQUENTIAL_READ
    )

    events = win32evtlog.ReadEventLog(hand, flags, last_record)

    if events:

        for event in events:

            event_id = event.EventID & 0xFFFF

            last_record = event.RecordNumber

            if event_id not in IMPORTANT_EVENT_IDS:
                continue

            payload = {
                "server_name": server,
                "username": "Unknown",
                "event_id": event_id,
                "source_ip": "",
                "details": event.SourceName
            }

            try:
                r = requests.post(
                    SERVER_URL,
                    json=payload,
                    timeout=5
                )

                print(
                    f"[OK] Event {event_id} -> {r.status_code}"
                )

            except Exception as e:
                print(e)

    time.sleep(3)