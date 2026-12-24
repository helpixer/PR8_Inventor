"""Запустити командою docker compose exec entry python check_equipment.py."""
import json
import os
from http.cookiejar import CookieJar
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPCookieProcessor
from urllib.error import HTTPError

import psycopg


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


web = build_opener(HTTPCookieProcessor(CookieJar()))
first, second = "http://entry:8000/", "http://registry:8000/"

def fetch(url, data=None):
    with web.open(url, data=data, timeout=10) as response:
        return response.read().decode()


def totals():
    counts = []
    for url in [first, second]:
        counts.append(json.loads(fetch(url + "health/"))["total"])
    with psycopg.connect(host=os.environ["POSTGRES_HOST"], dbname=os.environ["POSTGRES_DB"],
                         user=os.environ["POSTGRES_USER"], password=os.environ["POSTGRES_PASSWORD"],
                         connect_timeout=5) as db:
        counts.append(db.execute("SELECT count(*) FROM equipment").fetchone()[0])
    print("entry / registry / PostgreSQL =", *counts)
    require(len(set(counts)) == 1, "Counters disagree")
    return counts[0]


from html.parser import HTMLParser


class TokenParser(HTMLParser):
    token = None

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "input" and fields.get("name") == "csrfmiddlewaretoken":
            self.token = fields["value"]


parser = TokenParser()
parser.feed(fetch(first))
require(parser.token, "No CSRF token")
before = totals()

from uuid import uuid4
code = "TEST-" + uuid4().hex[:10].upper()


def submit(number):
    fields = {"code": number, "name": "Монітор", "room": "204",
              "csrfmiddlewaretoken": parser.token}
    return fetch(first, urlencode(fields).encode())


def rejected(number, message):
    try:
        submit(number)
    except HTTPError as exc:
        require(exc.code == 400 and message in exc.read().decode(), "Unexpected error")
    else:
        raise RuntimeError("Invalid input was accepted")


rejected("!", "Вкажіть номер")
require(totals() == before, "Invalid record saved")
require("Обладнання додано" in submit(code), "No confirmation")
rejected(code.lower(), "уже зареєстровано")
require(totals() == before + 1, "Expected exactly one new record")
require(code in fetch(second), "Record missing from registry")
require(code in fetch(second + "?room=204"), "Wrong room filter")
require(code not in fetch(second + "?room=205"), "Record shown in wrong room")
print("PASS: registration, duplicate check, database and room filter.", code)
