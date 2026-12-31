/*
 * Functions for the web page to use the device. The names follow the WoT Scripting API.
 *
 *   const td = await wot.getTD();
 *   await wot.readProperty("waterLevel");                    // 1000
 *   await wot.readAllProperties();                           // { waterLevel: { value: 1000 }, ... } or { error }
 *   await wot.writeProperty("name", value);
 *   await wot.invokeAction("brewCoffee", { size: "small" }); // { success: true, message: "..." }
 *   wot.subscribeEvents(e => console.log(e.event, e.data, e.time));
 *
 * If something fails, the functions throw an Error with a readable message.
 * If the machine says no, invokeAction does not throw. It returns the answer of the machine,
 * for example { success: false, message: "Not enough water" }.
 * readAllProperties() leaves out properties that are writeOnly.
 */
const wot = (() => {
  async function call(method, path, body) {
    const response = await fetch("/api" + path, {
      method,
      headers: { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    return result;
  }
  const id = encodeURIComponent;

  return {
    getTD: () => call("GET", "/td"),
    readAllProperties: () => call("GET", "/properties"),
    readProperty: async (name) => (await call("GET", "/properties/" + id(name))).value,
    writeProperty: (name, value) => call("PUT", "/properties/" + id(name), value),
    invokeAction: async (name, input) => (await call("POST", "/actions/" + id(name), input)).result,
    subscribeEvents: (callback) => {
      const source = new EventSource("/api/events");
      source.onmessage = (message) => callback(JSON.parse(message.data));
      return () => source.close();
    },
  };
})();
