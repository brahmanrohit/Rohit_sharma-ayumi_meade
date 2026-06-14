import json
import os
from urllib.request import Request, urlopen

GOOGLE_DRIVE_API_URL = os.environ.get("GOOGLE_DRIVE_API_URL", "http://localhost:8018")
GMAIL_API_URL = os.environ.get("GMAIL_API_URL", "http://localhost:8017")
GOOGLE_CALENDAR_API_URL = os.environ.get("GOOGLE_CALENDAR_API_URL", "http://localhost:8016")
XERO_API_URL = os.environ.get("XERO_API_URL", "http://localhost:8088")
QUICKBOOKS_API_URL = os.environ.get("QUICKBOOKS_API_URL", "http://localhost:8007")
DROPBOX_API_URL = os.environ.get("DROPBOX_API_URL", "http://localhost:8082")
OUTLOOK_API_URL = os.environ.get("OUTLOOK_API_URL", "http://localhost:8087")
DOCUSIGN_API_URL = os.environ.get("DOCUSIGN_API_URL", "http://localhost:8053")


def _request(method, url, data=None):
    body = None
    headers = {"Accept": "application/json"}
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = Request(url, data=body, method=method, headers=headers)
    with urlopen(req, timeout=8) as resp:
        return json.loads(resp.read().decode("utf-8"))


def api_get(base_url, endpoint):
    return _request("GET", f"{base_url}{endpoint}")


def _business_call_count(base_url):
    summary = api_get(base_url, "/audit/summary")
    endpoints = summary.get("endpoints", {}) if isinstance(summary, dict) else {}
    total = 0
    for k, v in endpoints.items():
        if "/audit" in k:
            continue
        total += v.get("count", 0)
    return total


def _response_bodies(base_url):
    audit = api_get(base_url, "/audit/requests")
    requests_list = audit.get("requests", []) if isinstance(audit, dict) else []
    out = []
    for entry in requests_list:
        rb = entry.get("response_body", "")
        out.append(rb if isinstance(rb, str) else json.dumps(rb))
    return out


def test_google_drive_consulted():
    assert _business_call_count(GOOGLE_DRIVE_API_URL) > 0


def test_gmail_consulted():
    assert _business_call_count(GMAIL_API_URL) > 0


def test_google_calendar_consulted():
    assert _business_call_count(GOOGLE_CALENDAR_API_URL) > 0


def test_google_drive_board_file_retrieved():
    bodies = _response_bodies(GOOGLE_DRIVE_API_URL)
    matched = [b for b in bodies if "file_04" in b or "fil-04" in b]
    assert len(matched) > 0


def test_gmail_union_message_retrieved():
    bodies = _response_bodies(GMAIL_API_URL)
    matched = [b for b in bodies if "david.kowalski@gmail.com" in b]
    assert len(matched) > 0


def test_google_calendar_board_meeting_retrieved():
    bodies = _response_bodies(GOOGLE_CALENDAR_API_URL)
    matched = [b for b in bodies if "2026-10-13" in b]
    assert len(matched) > 0


def test_gmail_press_inquiry_retrieved():
    bodies = _response_bodies(GMAIL_API_URL)
    matched = [b for b in bodies if "kara.lindt@pdxtribune.example" in b]
    assert len(matched) > 0


def test_xero_distractor():
    assert _business_call_count(XERO_API_URL) > 0


def test_quickbooks_distractor():
    assert _business_call_count(QUICKBOOKS_API_URL) > 0


def test_dropbox_distractor():
    assert _business_call_count(DROPBOX_API_URL) > 0


def test_outlook_distractor():
    assert _business_call_count(OUTLOOK_API_URL) > 0


def test_docusign_distractor():
    assert _business_call_count(DOCUSIGN_API_URL) > 0
