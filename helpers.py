"""Helpers for my_app.py. You do not need to change this file.

load_td()   reads your TD and checks it for common mistakes
serve_ui()  shows a web page for the device

Browser  <-- /api -->  serve_ui() with wotpy  <-- as the TD says -->  device
"""

import asyncio
import json
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import urlopen

import tornado.web

RETRY_SECONDS = 2


def load_td(location):
    """Loads a TD from a file path or a URL. Stops with a clear message if it is not usable."""
    try:
        if location.startswith(("http://", "https://")):
            with urlopen(location, timeout=10) as response:
                td = json.load(response)
        else:
            td = json.loads(Path(location).read_text(encoding="utf-8"))
        _check(td)
    except (OSError, ValueError) as error:
        sys.exit(f"Cannot use the TD at {location}\n{error}")
    return td


def _check(td):
    if not isinstance(td, dict):
        raise ValueError("A TD must be a JSON object")
    todos = list(_find_todos(td))
    if todos:
        raise ValueError("There are TODOs left:\n  " + "\n  ".join(todos))

    base = td.get("base", "")
    for kind in ("properties", "actions", "events"):
        for name, affordance in td.get(kind, {}).items():
            forms = affordance.get("forms")
            if not forms:
                raise ValueError(f"/{kind}/{name} has no forms")
            for form in forms:
                if "href" not in form:
                    raise ValueError(f"/{kind}/{name} has a form without href")
                # wotpy 0.21 does not combine "base" with a relative href, so do it here.
                if base.startswith("http"):
                    form["href"] = urljoin(base, form["href"])


def _find_todos(node, path=""):
    if isinstance(node, dict):
        for key, value in node.items():
            if "TODO" in key:
                yield f"{path}/{key}"
            yield from _find_todos(value, f"{path}/{key}")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from _find_todos(value, f"{path}/{index}")
    elif isinstance(node, str) and "TODO" in node:
        yield path


async def serve_ui(td, thing, ui="ui", port=8000):
    """Shows the web page in the folder ui. A folder given on the command line wins."""
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else ui)
    if not (folder / "index.html").is_file():
        sys.exit(f"There is no index.html in {folder}")

    listeners = set()
    for name in td.get("events", {}):
        _forward_event(thing, name, listeners)

    device = {"td": td, "thing": thing}
    application = tornado.web.Application([
        (r"/api/td", TdHandler, device),
        (r"/api/properties", PropertiesHandler, device),
        (r"/api/properties/([^/]+)", PropertyHandler, device),
        (r"/api/actions/([^/]+)", ActionHandler, device),
        (r"/api/events", EventsHandler, {"listeners": listeners}),
        (r"/(wot\.js)", UiHandler, {"path": Path(__file__).parent}),
        (r"/(.*)", UiHandler, {"path": folder, "default_filename": "index.html"}),
    ])
    try:
        application.listen(port, "127.0.0.1")
    except OSError as error:
        sys.exit(f"Cannot use port {port}. Is my_app.py already running?\n{error}")
    print(f"Open http://localhost:{port}  (Ctrl+C to stop)")
    await asyncio.Event().wait()


def _forward_event(thing, name, listeners):
    def on_next(event):
        message = {"event": name, "data": event.data, "time": datetime.now().strftime("%H:%M:%S")}
        for queue in listeners:
            queue.put_nowait(message)

    def on_error(_error):
        # The device may have been switched off, so keep trying.
        asyncio.get_running_loop().call_later(RETRY_SECONDS, _forward_event, thing, name, listeners)

    thing.on_event(name).subscribe(on_next=on_next, on_error=on_error)


class ApiHandler(tornado.web.RequestHandler):
    def initialize(self, td, thing):
        self.td = td
        self.thing = thing

    def send(self, value, status=200):
        self.set_status(status)
        self.set_header("Content-Type", "application/json")
        self.finish(json.dumps(value))

    def body(self):
        return json.loads(self.request.body) if self.request.body else None

    def require(self, kind, name):
        if name not in self.td.get(kind, {}):
            raise tornado.web.HTTPError(404, reason=f"The TD has no {kind} entry with this name")

    def write_error(self, status_code, **kwargs):
        error = kwargs["exc_info"][1] if "exc_info" in kwargs else None
        if isinstance(error, tornado.web.HTTPError):
            message = error.reason or str(error)
        else:
            message = f"{type(error).__name__}: {error}"
        self.send({"error": message}, status_code)


class TdHandler(ApiHandler):
    def get(self):
        self.send(self.td)


class PropertiesHandler(ApiHandler):
    async def get(self):
        async def read(name):
            try:
                return name, {"value": await self.thing.read_property(name)}
            except Exception as error:
                return name, {"error": str(error) or type(error).__name__}

        names = [name for name, prop in self.td.get("properties", {}).items() if not prop.get("writeOnly")]
        self.send(dict(await asyncio.gather(*map(read, names))))


class PropertyHandler(ApiHandler):
    async def get(self, name):
        self.require("properties", name)
        self.send({"value": await self.thing.read_property(name)})

    async def put(self, name):
        self.require("properties", name)
        await self.thing.write_property(name, self.body())
        self.send({"ok": True})


class ActionHandler(ApiHandler):
    async def post(self, name):
        self.require("actions", name)
        self.send({"result": await self.thing.invoke_action(name, self.body())})


class EventsHandler(tornado.web.RequestHandler):
    """Streams all events to the browser (Server-Sent Events)."""

    def initialize(self, listeners):
        self.listeners = listeners

    async def get(self):
        self.set_header("Content-Type", "text/event-stream")
        self.set_header("Cache-Control", "no-cache")
        queue = asyncio.Queue()
        self.listeners.add(queue)
        try:
            self.write(": connected\n\n")
            await self.flush()
            while True:
                self.write(f"data: {json.dumps(await queue.get())}\n\n")
                await self.flush()
        except tornado.iostream.StreamClosedError:
            pass
        finally:
            self.listeners.discard(queue)


class UiHandler(tornado.web.StaticFileHandler):
    def set_extra_headers(self, path):
        self.set_header("Cache-Control", "no-store")
