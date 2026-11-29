"""Authenticated local controls for the user-operated Listen Notes browser."""
from api import api, json_response
import listennotes_browser


@api.post('/listennotes/browser')
def open_listennotes_browser():
    return json_response(listennotes_browser.start())


@api.get('/listennotes/browser')
def get_listennotes_browser():
    return json_response(listennotes_browser.status())
