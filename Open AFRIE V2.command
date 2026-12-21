#!/bin/zsh
set -e
cd "$(dirname "$0")"
if [[ ! -f web/dist/index.html ]]; then
  (cd web && npm ci --ignore-scripts && npm run build)
fi
python3 - <<'PY'
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import webbrowser
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory='web/dist'))
url=f'http://127.0.0.1:{server.server_port}/'
print(url,flush=True)
webbrowser.open(url)
try: server.serve_forever()
except KeyboardInterrupt: server.server_close()
PY
