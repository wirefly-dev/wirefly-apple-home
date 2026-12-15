# Wirefly — Apple Home

HomeKit nodes for Wirefly: Wirefly becomes a bridge in the **Home** app, and each
accessory node is an accessory you can see, control with Siri and use in Home automations. Your home hub
(Apple TV, HomePod or iPad) keeps it reachable when you are away.

## Install

In Wirefly: **Manage palette** › **Install** › *From git*, give this repository's address,
`https://github.com/wirefly-dev/wirefly-apple-home` (a path to a local clone works too), then **Preview**.
Wirefly reads `wirefly-pack.toml` and shows every check it made: the Wirefly version it needs (0.7 or later),
the node files, and the Python packages it installs (HAP-python and what it needs). Read the code, then
**Install**. The nodes appear in the palette's **Home** category.

The Home app finds the bridge through mDNS on your local network:
- Wirefly and the iPhone must be on the **same network** (same Wi-Fi / VLAN, multicast allowed);
- in Docker, run Wirefly on the **host network**. This repository's `docker-compose.yml` does it, with
  Wirefly's published image and a Mosquitto broker reachable from this machine only:
  `docker compose up -d` (from this repository's folder), then install the pack as above.

## Pair

1. Drop a **HomeKit bridge** node (palette › Home), and accessory nodes; wire each accessory's **bridge**
   port (top) to the bridge's service port (bottom). Deploy.
2. The status under the bridge shows `not paired — code 123-45-678`.
3. In the Home app: **+** › **Add Accessory** › **More options…** › the bridge › type the code. Accept the
   "uncertified accessory" warning (every home-made bridge gets it).
4. Put the accessories in their rooms. The status turns green: `paired — N accessories`.

The pairing and the accessories' ids are kept in the project's `homekit/` folder (left out of git), so
rooms, names and automations survive restarts and redeploys.

## Nodes

Each accessory node is one accessory in the Home app: wire its **bridge** port (top) to a HomeKit bridge node.
The flow tells the Home app the accessory's state through `msg.payload`. When something changes in the Home app
(a tap, Siri, an automation), the node sends it on: `msg.payload`, with `msg.characteristic` (the HomeKit
name), `msg.value` (the raw HomeKit value) and `msg.source = "homekit"`. What the flow sends in never comes
back out. Sensors only show a state: they have no output.

Every accessory node also has:

- **Manufacturer** and **Model**, shown in the accessory's details in the Home app;
- **Battery**, which adds a battery: send `{"BatteryLevel": 80, "StatusLowBattery": 0}`.

Every one also takes a dict of its HomeKit characteristic names (`{"On": true}` on a switch). A payload of the
wrong shape is a node error, for a Catch node.

### HomeKit bridge

![HomeKit bridge: not paired yet, with its code](docs/nodes/homekit-bridge.png)

Shows Wirefly in the Home app as a bridge, with the accessories wired to it (see [Pair](#pair)). Its status
gives the setup code until it is paired, then `paired — N accessories`. **Port** is `51826` (two bridges need two ports); **Setup
code** is made up once, and kept, when empty; **Address** is the IPv4 address announced to the Home app, when the machine has several.

### Switch

![HomeKit switch: a holiday mode](docs/nodes/homekit-switch.png)

A switch. In: `true` / `false` (also `on` / `off`, `1` / `0`). Out: `true` / `false` when it is switched in
Home. For a mode the flow follows (holiday, guests), or anything the flow can turn on and off.

### Outlet

![HomeKit outlet: a coffee machine](docs/nodes/homekit-outlet.png)

A power outlet: the same as the switch, shown as an outlet in Home.

### Button

![HomeKit button: a doorbell](docs/nodes/homekit-button.png)

A button: each press runs the Home automations set for it. In: `"single"`, `"double"` or `"long"`. Set what
each press does in the Home app (the accessory › Button settings).

### Temperature

![HomeKit temperature: a living room sensor](docs/nodes/homekit-temperature.png)

A temperature sensor. In: the temperature in °C (−50 to 100).

### Humidity

![HomeKit humidity: a bathroom sensor](docs/nodes/homekit-humidity.png)

A humidity sensor. In: the relative humidity in % (0 to 100).

### Light level

![HomeKit light level: a garden sensor](docs/nodes/homekit-light-level.png)

A light sensor. In: the illuminance in lux.

### Motion

![HomeKit motion: a hall sensor](docs/nodes/homekit-motion.png)

A motion sensor. In: `true` when it detects motion, `false` otherwise.

### Occupancy

![HomeKit occupancy: an office](docs/nodes/homekit-occupancy.png)

An occupancy sensor. In: `true` when someone is there.

### Contact

![HomeKit contact: a front door](docs/nodes/homekit-contact.png)

A door or window contact. In: `true` when closed, `false` when open.

### Leak

![HomeKit leak: under a washing machine](docs/nodes/homekit-leak.png)

A water leak sensor. In: `true` when it detects a leak.

### Smoke

![HomeKit smoke: a kitchen alarm](docs/nodes/homekit-smoke.png)

A smoke detector. In: `true` when it detects smoke.

### Light

![HomeKit light: a desk lamp with colour temperature](docs/nodes/homekit-light.png)

A light. **Brightness**, **Colour temperature** and **Colour** choose what the Home app offers. In: `true` /
`false`, or what changes: `{"on": true, "brightness": 40, "color_temperature": 300, "hue": 120,
"saturation": 50}` (brightness %, colour temperature 140–500 mired, hue 0–360°, saturation %). Out: the one
setting changed in Home, `{"brightness": 75}` or `{"on": true}`.

### Window covering

![HomeKit window covering: a bedroom shutter](docs/nodes/homekit-window-covering.png)

A blind, shutter or curtain. In: where it is now, from 0 (closed) to 100 (open). Out: the position asked in
Home. Move the covering, then send its new position back in.

### Thermostat

![HomeKit thermostat: the heating](docs/nodes/homekit-thermostat.png)

A thermostat. In: the current temperature (°C), or what changes: `{"current": 19.5, "target": 21, "mode":
"heat"}` (`mode`: `off`, `heat`, `cool` or `auto`). Out: what was changed in Home, `{"target": 22.5}` or
`{"mode": "auto"}`.

### Lock

![HomeKit lock: a back door](docs/nodes/homekit-lock.png)

A door lock. In: `true` when locked, `false` when unlocked. Out: what the Home app asks, `true` lock or
`false` unlock. Send the new state back in once done.

### Garage door

![HomeKit garage door](docs/nodes/homekit-garage-door.png)

A garage door. In: its state, `open`, `closed`, `opening`, `closing` or `stopped`. Out: what the Home app
asks, `"open"` or `"closed"`.

### Fan

![HomeKit fan: a ceiling fan](docs/nodes/homekit-fan.png)

A fan. In: `true` / `false`, or `{"on": true, "speed": 60}` (speed %). Out: `{"on": true}` or `{"speed": 30}`.

### HomeKit accessory

![HomeKit accessory: an air purifier](docs/nodes/homekit-accessory.png)

Any HomeKit service, for what the other nodes do not cover: an air purifier, a valve, a security system…
**Service** is its HomeKit name (`AirPurifier`, `Valve`, `SecuritySystem`, `Doorbell`); **Characteristics**
adds optional ones, separated by commas. In and out: `{"<Characteristic>": value}`, such as
`{"Active": 1, "RotationSpeed": 20}`.

## Example flows

`examples/apple-home.yaml` is a flow tab to try every node with the Home app: a bridge, a switch, a
temperature sensor with a battery, a button with three presses, a door contact, a motion sensor, a
dimmable light, a blind / a lock / a garage door that answer what Home asks after a delay, a thermostat,
a fan and an air purifier (generic node). What Home asks shows in the **From Home** Debug node.

After installing the pack, copy the file into the project's `flows/` folder and restart Wirefly:

```bash
cp examples/apple-home.yaml <project>/flows/
```

Then pair the bridge (see above) and play with the inject buttons and the Home app.

## Test flows

`examples/tests` is a Wirefly project that checks the nodes for real, without an iPhone. Each check is a small
flow: an inject, the node under test, a Function comparing what happened with what is expected, and a light on
the **Tests** page; **All tests** turns green when the 40 checks pass (about 15 seconds).

- **Bridge**: a test bridge, *Wirefly tests* on port 51836 with the code `031-45-154`, waits for pairing,
  answers on its port as HomeKit does before pairing, and is found on the network (mDNS) as a bridge the Home
  app can add; two bridges on one port: the second says so. The test bridge shows in the Home app while the
  tests run: do not pair it.
- **Accessories**: every node takes the values its help describes.
- **Errors**: a payload of the wrong shape is an error a Catch node gets, with a message saying what is wrong.

After installing the pack, copy the project's files into yours (they replace its flows: use an empty project)
and restart Wirefly:

```bash
cp -r examples/tests/{flows,dashboard.yaml,wirefly.yaml} <project>/
```

## Troubleshooting

- **The bridge does not show in the Home app**: same network? Docker on the host network? A firewall
  letting TCP 51826 and mDNS (UDP 5353) in?
- **Status `port 51826 in use`**: another bridge (or another program) uses it: change the port.
- **Start again from scratch**: remove the bridge in the Home app, delete `homekit/<bridge node id>.*` in the
  project, restart Wirefly and pair again.

## Development

```bash
uv sync                 # Wirefly (../wirefly/backend, editable), HAP-python, pytest
uv run wirefly pack check   # the checks Manage palette runs before installing: https://wirefly.dev/nodes/pack-checks/
uv run ruff check . && uv run ruff format --check .   # lint, as the CI
uv run pytest           # WIREFLY_OFFLINE=1 skips the install-as-a-pack test (it needs PyPI),
                        # WIREFLY_NO_NETWORK=1 the test flows (they run a real bridge on the network)
```

CI (`.github/workflows/ci.yml`) runs ruff, `wirefly pack check --head` and the tests against the newest Wirefly
release on every push and every Monday; Actions › CI › Run workflow tests another Wirefly tag or branch.

The pack is what `wirefly-pack.toml` names: the node files at the root (`homekit_bridge.py`,
`homekit_accessories.py`), the package `wirefly_apple_home/` (HAP glue, no node) and the Python dependencies.
`pyproject.toml` and `tests/` are for development only.
