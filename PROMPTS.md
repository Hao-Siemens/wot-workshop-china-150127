# Prompt Cards

Give your AI assistant one card at a time. Reload the browser and check the result before you take the next card. If your assistant does not know the rules in `AGENTS.md`, attach `AGENTS.md`, `wot.js` and `ui/index.html` to the first prompt.

## 1. Show the properties

> Follow AGENTS.md. In ui/index.html, show every property of the TD as a card with its title, value and unit. If a number has a minimum and maximum, add a level bar. Refresh the values every 1.5 seconds without rebuilding the page.

**Check:** you see both levels, in g and ml.

## 2. Use the actions

> For every action in the TD, generate a form from its input schema. Show an enum as a row of buttons to choose from. Send the input with wot.invokeAction, disable the button while it runs, then show the result message and refresh the properties.

**Check:** brew a coffee. The water level goes down.

## 3. Make it a coffee machine

> Add an inline SVG coffee machine with a water tank, a bean container and a cup. Connect the fill levels to waterLevel and coffeeBeansLeft, scaled with the maximum from the TD. While brewCoffee runs, animate coffee flowing into the cup. Hide the picture if the TD does not have these affordances.

**Check:** brew a large coffee and watch the tank.

## 4. React to events

> Subscribe with wot.subscribeEvents. Show each event as a notification with the title from the TD, and keep a list of the latest events.

**Check:** brew until less than 500 ml of water is left.

## When something is wrong

> This happens: [describe what you see]. The browser console says: [paste it]. Find the cause first, then make the smallest change that fixes it.
