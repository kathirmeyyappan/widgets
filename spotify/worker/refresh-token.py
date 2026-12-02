"""Gets a new Spotify refresh token and sets it on the worker (they last 180 days).

Run on a machine with a browser and Node: python3 refresh-token.py
Needs http://127.0.0.1:8888/callback in the app's Redirect URIs.
"""

import base64
import getpass
import http.server
import json
import subprocess
import sys
import urllib.parse
import urllib.error
import urllib.request
import webbrowser

CLIENT_ID = "820963f8d5cd4013857e2aff1e9907b5"
REDIRECT = "http://127.0.0.1:8888/callback"
SCOPES = "user-read-currently-playing user-read-recently-played"

secret = getpass.getpass("Client secret: ").strip()
if len(secret) != 32:
    sys.exit(
        f"Client secret should be 32 characters, got {len(secret)}: the paste didn't take?"
    )
code = ""


class Callback(http.server.BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        global code
        code = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get(
            "code", [""]
        )[0]
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Done, back to the terminal.")

    def log_message(self, *args: object) -> None:
        pass


query = urllib.parse.urlencode(
    {
        "response_type": "code",
        "client_id": CLIENT_ID,
        "scope": SCOPES,
        "redirect_uri": REDIRECT,
    }
)
webbrowser.open(f"https://accounts.spotify.com/authorize?{query}")
with http.server.HTTPServer(("127.0.0.1", 8888), Callback) as server:
    while not code:
        server.handle_request()

auth = base64.b64encode(f"{CLIENT_ID}:{secret}".encode()).decode()
request = urllib.request.Request(
    "https://accounts.spotify.com/api/token",
    data=urllib.parse.urlencode(
        {"grant_type": "authorization_code", "code": code, "redirect_uri": REDIRECT}
    ).encode(),
    headers={"Authorization": f"Basic {auth}"},
)
try:
    with urllib.request.urlopen(request) as response:
        token = json.load(response)["refresh_token"]
except urllib.error.HTTPError as error:
    sys.exit(f"Spotify refused: {error.read().decode()}")

subprocess.run(
    [
        "npx",
        "--yes",
        "--registry=https://registry.npmjs.org",
        "wrangler",
        "secret",
        "put",
        "SPOTIFY_REFRESH_TOKEN",
        "--name",
        "spotify-widget",
    ],
    input=token,
    text=True,
    check=True,
)
with urllib.request.urlopen("https://spotify-widget.kathirmey.workers.dev") as response:
    print(response.read().decode())
