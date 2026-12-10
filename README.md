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

| Node | In (`msg.payload`) | Out (a change made in Home) |
| ---- | ------------------ | --------------------------- |
| HomeKit bridge | — (server node: name, port 51826, setup code, address) | — |
| Switch, Outlet | `true` / `false` (`on`/`off`, `1`/`0`) | `true` / `false` |
| Light | `true` / `false`, or `{on, brightness, color_temperature, hue, saturation}` | `{brightness: 75}`… |
| Button | `"single"` / `"double"` / `"long"` → runs the Home automations of that press | — |
| Temperature | °C | — |
| Humidity | % | — |
| Light level | lux | — |
| Motion, Occupancy, Leak, Smoke | `true` / `false` (detected) | — |
| Contact | `true` closed / `false` open | — |
| Window covering | position 0–100 | the position asked |
| Thermostat | °C, or `{current, target, mode}` (`off`/`heat`/`cool`/`auto`) | `{target}` / `{mode}` |
| Lock | `true` locked / `false` | `true` lock / `false` unlock |
| Garage door | `open` / `closed` / `opening` / `closing` / `stopped` | `"open"` / `"closed"` |
| Fan | `true` / `false`, or `{on, speed}` | `{on}` / `{speed}` |
| HomeKit accessory | `{"<Characteristic>": value}` for any HomeKit service | `{"<Characteristic>": value}` |

Every accessory node also takes a dict of its HomeKit characteristic names (`{"On": true}` on a switch), and has
**Manufacturer**, **Model** and **Battery** options (with Battery: `{"BatteryLevel": 80, "StatusLowBattery": 0}`).
Output messages carry `msg.characteristic`, `msg.value` (the raw HomeKit value) and `msg.source = "homekit"`;
what the flow sends in never comes back out. A payload of the wrong shape is a node error (Catch node).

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
