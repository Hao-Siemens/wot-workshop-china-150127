# API Calls for the Coffee Machine TD

## From form to request

| In the form of your TD | In the request |
| --- | --- |
| `href` | the URL |
| `op`: `readproperty` | method GET |
| `op`: `invokeaction` | method POST |
| `op`: `subscribeevent` with `longpoll` | GET that stays open until the event happens |
| `contentType` | the `Content-Type` header, when you send a body |
| `input` of the action (outside the form) | the JSON body |

## Before you start

Terminal 1 runs the machine. Leave it open.

```text
uv run coffee_machine.py
```

Use terminal 2 for the calls.

## 1. Read `coffeeBeansLeft`

Unix:

```bash
curl http://localhost:8080/smart-coffee-machine/property/coffeeBeansLeft
```

Windows:

```powershell
Invoke-RestMethod http://localhost:8080/smart-coffee-machine/property/coffeeBeansLeft
```

**Expect:** a number, `320` on a fresh machine.

## 2. Read `waterLevel`

Unix:

```bash
curl http://localhost:8080/smart-coffee-machine/property/waterLevel
```

Windows:

```powershell
Invoke-RestMethod http://localhost:8080/smart-coffee-machine/property/waterLevel
```

## 3. Invoke `brewCoffee`

Unix:

```bash
curl -X POST http://localhost:8080/smart-coffee-machine/action/brewCoffee \
  -H "Content-Type: application/json" \
  -d '{"size": "small"}'
```

Windows:

```powershell
Invoke-RestMethod -Method Post http://localhost:8080/smart-coffee-machine/action/brewCoffee `
  -ContentType "application/json" `
  -Body '{"size": "small"}'
```

## 4. Subscribe to `lowOnWater`

Open terminal 3 and start listening. At first nothing happens. That is correct.

Unix:

```bash
curl http://localhost:8080/smart-coffee-machine/event/lowOnWater/subscription
```

Windows:

```powershell
Invoke-RestMethod http://localhost:8080/smart-coffee-machine/event/lowOnWater/subscription -TimeoutSec 600
```

Go back to terminal 2 and brew `large` coffees until terminal 3 answers.

## 5. Bonus: invoke `refill`

Unix:

```bash
curl -X POST http://localhost:8080/smart-coffee-machine/action/refill \
  -H "Content-Type: application/json" \
  -d '{"resource": "water"}'
```

Windows:

```powershell
Invoke-RestMethod -Method Post http://localhost:8080/smart-coffee-machine/action/refill `
  -ContentType "application/json" `
  -Body '{"resource": "water"}'
```

## Does your TD agree?

Did a request only work after you changed it? Then change your TD in the same way.

| Problem | Likely reason |
| --- | --- |
| Cannot connect | The machine in terminal 1 is not running, or the port in `href` is wrong |
| HTTP 404 or 500 | There is a typo in `href` |
| `success` is false, `Expected {"size": ...}` | The body is wrong. Check `input` in your TD |
| `success` is false, `Not enough water` | Refill the water with step 5, or restart the machine |
