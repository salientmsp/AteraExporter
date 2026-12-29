"""Sends text messages through Twilio's REST API."""
from urllib.parse import quote

import requests

API = 'https://api.twilio.com/2010-04-01'


class TwilioError(Exception):
    def __init__(self, code, msg):
        super().__init__(f'{msg} (code {code})')
        self.code = code
        self.msg = msg


def send_sms(account_sid, auth_token, from_number, to, body):
    """Send one message and return its Twilio SID."""
    response = requests.post(
        f'{API}/Accounts/{quote(account_sid, safe="")}/Messages.json',
        auth=(account_sid, auth_token),
        data={'To': to, 'From': from_number, 'Body': body},
        timeout=30,
    )
    if not response.ok:
        try:
            error = response.json()
        except ValueError:
            error = {}
        raise TwilioError(
            error.get('code', response.status_code),
            error.get('message', f'HTTP {response.status_code}'),
        )
    return response.json()['sid']
