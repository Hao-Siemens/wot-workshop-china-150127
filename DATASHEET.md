# Smart Coffee Machine: Datasheet

You just bought one smart coffee machine. The vendor gave you this page, but no Thing Description.

**Protocol:** HTTP
**Base address:** `http://localhost:8080/smart-coffee-machine`

## Readings

| Name | Request | Returns |
| --- | --- | --- |
| `coffeeBeansLeft` | `GET /property/coffeeBeansLeft` | Beans in the container, 0 to 500 g |
| `waterLevel` | `GET /property/waterLevel` | Water in the tank, 0 to 1000 ml |

Both are sensor values. They cannot be written.

## Commands

| Name | Request | Body |
| --- | --- | --- |
| `brewCoffee` | `POST /action/brewCoffee` | `{"size": "small"}`, also `medium` or `large` |
| `refill` | `POST /action/refill` | `{"resource": "water"}` or `beans` |

Both answer with `{"success": true, "message": "..."}`. Brewing takes about 3 seconds.

| Size | Beans | Water |
| --- | --- | --- |
| small | 8 g | 120 ml |
| medium | 12 g | 180 ml |
| large | 16 g | 240 ml |

## Notifications

| Name | Request | Returns |
| --- | --- | --- |
| `lowOnWater` | `GET /event/lowOnWater/subscription` | Water left in ml, as a number |

This is a long poll: the notification is sent when there is less than 500 ml in the tank.
