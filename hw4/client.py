import requests

from config import BASE_URL, TIMEOUT


def request(method, path, **kwargs):
    return requests.request(method, BASE_URL + path, timeout=TIMEOUT, **kwargs)
