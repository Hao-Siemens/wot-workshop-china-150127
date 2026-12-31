"""Your first WoT application. Start it with: uv run my_app.py

Do TODO 1 to 5 one by one, and run the script after each one.
From TODO 2 on: remove the "# " in front of the code, then replace the TODO texts.
All names you need are in your TD.
"""

import asyncio
import json

from wotpy.protocols.http.client import HTTPClient
from wotpy.wot.servient import Servient

from helpers import load_td, serve_ui

# TODO 1: where is your TD? A file path or a URL.
TD_LOCATION = "TODO 1"


async def main():
    td = load_td(TD_LOCATION)

    # Start wotpy. This app talks HTTP.
    servient = Servient(catalogue_port=None, clients=[HTTPClient()])
    wot = await servient.start()

    # Connect to the device in your TD. From here on, "thing" is the coffee machine.
    thing = wot.consume(json.dumps(td))
    print("Connected to:", td["title"])

    # TODO 2: read a property.
    # water = await thing.read_property("TODO: property name")
    # print("Water level:", water)

    # TODO 3: listen to an event. It comes when less than 500 ml of water is left.
    # thing.on_event("TODO: event name").subscribe(
    #     on_next=lambda event: print("Event:", event.name, event.data),
    #     on_error=lambda error: print("Event error:", error))

    # TODO 4: start an action: brew coffee, or refill water or beans.
    # result = await thing.invoke_action("TODO: action name", {"TODO: input name": "TODO: value"})
    # print("Result:", result)

    # TODO 5: show a web page. Only remove the "# " in the next line.
    # await serve_ui(td, thing)

    await asyncio.sleep(1)  # wait for a last event
    await servient.shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
