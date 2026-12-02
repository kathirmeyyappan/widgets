# spotify-widget worker

Cloudflare Worker for the Spotify widget.

## Deploy

```bash
cd spotify/worker
wrangler deploy
## Refresh token

Spotify's refresh token lasts 180 days. When the widget shows `token refresh 400` in its response,
run `python3 refresh-token.py` on a machine with a browser and Node: it logs in to Spotify, sets
`SPOTIFY_REFRESH_TOKEN` on the worker and prints what the worker now returns.
