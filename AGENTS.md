# Rules for AI assistants

This is a W3C Web of Things workshop. The user builds a web page for a device. A Thing Description (TD) describes the device.

- Only edit `ui/index.html`. Keep it one file with plain HTML, CSS and JavaScript: no frameworks, no build step, no external scripts, fonts or images.
- Do not change `my_app.py`, `helpers.py` or `wot.js` for UI work. Help with `my_app.py` only when the user asks.
- Read `wot.js` first and use only its functions to talk to the device. Never call the device URL directly.
- Build the page from the TD while it runs. Take names, titles, units, ranges and enum values from `await wot.getTD()`. Do not write them into the code.
- The page must also work for a TD with other properties, no actions or no events.
- You may add a picture for one kind of device. Show it only when the TD has the properties and actions it needs.
- Insert texts from the TD with `textContent`, never with `innerHTML`.
- Read the values with `wot.readAllProperties()` every 1.5 seconds. Each entry is `{ value }` or `{ error }`.
- `invokeAction` can take several seconds. Disable the button while it runs, and show errors on the page.
- Do not open or copy `solutions/` unless the user asks for it.
