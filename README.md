# WoT Workshop Kit

- **Session 1 (10:15 to 11:00):** How to write my first WoT Thing Description?
- **Session 2 (11:15 to 12:15):** How to write my first WoT application?

## Preparation

You need a laptop with a code editor. An AI coding assistant such as GitHub Copilot helps in session 2, but you can do without.

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/). It also installs Python for you.
2. Download this folder and open a terminal in it.
3. Run `uv sync`.
4. Run `uv run coffee_machine.py`. You are ready when it prints `Coffee machine is on`.

Without uv you need Python 3.13 or 3.14, then `pip install wotpy==0.21.0`.

No internet, or GitHub and PyPI blocked? See [INSTALL.md](INSTALL.md).

## Session 1: write the TD

1. Read [DATASHEET.md](DATASHEET.md). It describes a coffee machine that has no TD yet.
2. Open [td/coffee-machine.td.json](td/coffee-machine.td.json) and replace every `TODO`, from 1 to 4.
3. Paste it into the [Thingweb Playground](https://playground.thingweb.io/) and fix the errors it shows.
4. Bonus: add the `refill` action.
5. Bonus: send the requests in your TD by hand following [API-CALLS.md](API-CALLS.md).

## Session 2: write the application

Keep the coffee machine running in one terminal. Use a second terminal for the rest.

1. Open [my_app.py](my_app.py) and fill `TODO` 1 to 5.
2. Run `uv run my_app.py` and open <http://localhost:8000>. You see a simple web page for your coffee machine.
3. Let your AI assistant improve [ui/index.html](ui/index.html). Use the prompts in [PROMPTS.md](PROMPTS.md), and reload the browser after.

If you change your TD, restart `my_app.py`.

## What is in here

| File | Purpose |
| --- | --- |
| `DATASHEET.md` | Describes the coffee machine |
| `coffee_machine.py` | The simulated coffee machine |
| `td/` | Your TD |
| `API-CALLS.md` | The requests in the TD, for Unix and Windows |
| `my_app.py` | Your application |
| `ui/` | Your web page |
| `PROMPTS.md` | Prompts for your AI assistant |
| `AGENTS.md` | Rules for your AI assistant |
| `helpers.py`, `wot.js` | Connect your application and your web page. No need to change them |
| `INSTALL.md`, `install/` | Install with a mirror or without internet |

