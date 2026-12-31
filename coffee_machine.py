"""Simulated coffee machine. Start it with: uv run coffee_machine.py

It speaks plain HTTP and is documented in DATASHEET.md. It does not publish its
Thing Description, because writing that is your job.
"""

import argparse
import asyncio
import json

from wotpy.protocols.http.server import HTTPServer
from wotpy.wot.servient import Servient

BEANS_MAX, WATER_MAX = 500, 1000
LOW_WATER = 500
BREW_SECONDS = 3
RECIPES = {
    "small": {"beans": 8, "water": 120},
    "medium": {"beans": 12, "water": 180},
    "large": {"beans": 16, "water": 240},
}

MACHINE = {
    "@context": "https://www.w3.org/2022/wot/td/v1.1",
    "id": "urn:uuid:0804d572-cce8-422a-bb7c-4412fcd56f06",
    "title": "Smart Coffee Machine",
    "securityDefinitions": {"nosec_sc": {"scheme": "nosec"}},
    "security": "nosec_sc",
    "properties": {
        "coffeeBeansLeft": {"type": "number", "readOnly": True},
        "waterLevel": {"type": "number", "readOnly": True},
    },
    "actions": {"brewCoffee": {}, "refill": {}},
    "events": {"lowOnWater": {"data": {"type": "number"}}},
}


async def main(port):
    servient = Servient(catalogue_port=None, hostname="localhost")
    servient.add_server(HTTPServer(port=port))
    wot = await servient.start()
    thing = wot.produce(json.dumps(MACHINE))

    level = {"beans": 320, "water": WATER_MAX}
    brewing = asyncio.Lock()

    async def read_beans():
        return level["beans"]

    async def read_water():
        return level["water"]

    def reply(success, message):
        print(f"  {'OK ' if success else 'NO '} {message}  "
              f"[beans {level['beans']} g, water {level['water']} ml]")
        return {"success": success, "message": message}

    async def brew(value):
        size = value.get("size") if isinstance(value, dict) else None
        if size not in RECIPES:
            return reply(False, f'Expected {{"size": "small|medium|large"}}, got {json.dumps(value)}')
        if brewing.locked():
            return reply(False, "Already brewing")

        async with brewing:
            need = RECIPES[size]
            for resource, name in (("beans", "coffee beans"), ("water", "water")):
                if level[resource] < need[resource]:
                    return reply(False, f"Not enough {name}")
            print(f"  ... brewing a {size} coffee")
            await asyncio.sleep(BREW_SECONDS)
            level["beans"] -= need["beans"]
            level["water"] -= need["water"]

        if level["water"] < LOW_WATER:
            thing.emit_event("lowOnWater", level["water"])
            print(f"  !!! lowOnWater event: {level['water']} ml")
        return reply(True, f"Your {size} coffee is ready")

    async def refill(value):
        resource = value.get("resource") if isinstance(value, dict) else None
        if resource not in level:
            return reply(False, f'Expected {{"resource": "water|beans"}}, got {json.dumps(value)}')
        level[resource] = {"beans": BEANS_MAX, "water": WATER_MAX}[resource]
        return reply(True, f"Refilled {resource}")

    thing.set_property_read_handler("coffeeBeansLeft", read_beans)
    thing.set_property_read_handler("waterLevel", read_water)
    thing.set_action_handler("brewCoffee", brew)
    thing.set_action_handler("refill", refill)
    thing.expose()

    print(f"Coffee machine is on: http://localhost:{port}/smart-coffee-machine  (Ctrl+C to stop)")
    await asyncio.Event().wait()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8080)
    try:
        asyncio.run(main(parser.parse_args().port))
    except KeyboardInterrupt:
        pass
