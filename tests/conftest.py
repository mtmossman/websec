"""Shared fixtures for your security regression tests.

Run from the server or your tower with the stack up:
    pip install pytest requests
    LAB_HOST=192.168.1.50 pytest -v tests/

Every fix you make should land with a test that FAILS against the vulnerable
commit and PASSES against the fix. That pair is the proof in your repo history.
"""
import os

import pytest
import requests

HOST = os.environ.get("LAB_HOST", "localhost")
# LAB_PORT=8000 runs the same tests through the WAF instead of straight at the app.
APP = f"http://{HOST}:{os.environ.get('LAB_PORT', '5000')}"
TOKEN_URL = f"http://{HOST}:8080/realms/lab/protocol/openid-connect/token"
USERS = {"alice": "alice-pass", "carol": "carol-pass", "bob": "bob-pass"}


def _token(username):
    r = requests.post(TOKEN_URL, data={
        "grant_type": "password",
        "client_id": "docapp",
        "username": username,
        "password": USERS[username],
    }, timeout=5)
    r.raise_for_status()
    return r.json()["access_token"]


@pytest.fixture
def as_user():
    """as_user("alice") -> a requests.Session that sends alice's bearer token."""
    def make(username):
        s = requests.Session()
        s.headers["Authorization"] = f"Bearer {_token(username)}"
        return s
    return make


@pytest.fixture
def app_url():
    return APP
