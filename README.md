# DF40C Alignment Jig

PCB-based alignment jig for soldering Hirose DF40C-100DS-0.4V connectors, as used on Raspberry Pi CM4/CM5 carrier boards.

## Problem

The DF40C 100-pin connector (0.4mm pitch) is extremely difficult to align during hand or semi-manual assembly. There are no through-hole alignment features — placement relies entirely on skill and magnification.

## Solution

A thin FR4 board with two slots that guide the connector bodies. Two steel pins align it with the carrier board.

![Jig](docs/jig.png)

It is meant for everyone who builds a board by hand or with a simple placement machine.

## How It Works

1. Print the solder paste onto the carrier board
2. Put the jig onto the carrier board and push the two pins through both
3. Drop the connectors into the slots
4. Check the position with a magnifier, and nudge the connectors if needed
5. Place the other components and solder with the jig in place
6. Remove the jig after cooldown

Parts that are in the way of the jig are soldered afterwards, such as the battery holder on Granit.

## Design

- **Two diagonal pins**, pushed through loosely. Nothing is soldered, so nothing can melt and move in the oven
- **Guided at the corners only:** along the solder pads the slots are wider, so the jig does not touch the solder paste
- **Point-symmetric:** the jig fits either way round
- **Open window** in the middle for other parts

| Parameter | Value |
|---|---|
| Connector | DF40C-100DS-0.4V, 33.92 mm apart |
| Pins | 1.5 mm stainless steel, tolerance h6 (1.494 to 1.500 mm) |
| Holes in the carrier board | 1.6 mm, unplated |
| Position of the holes, from the middle between the connectors | (+12.5, -21.0) and (-12.5, +21.0) mm, Y down |
| Thickness of the jig | 1.0 mm |

The first draft has three variants, because the connector body (3.38 mm +/- 0.2) and milled slots vary:

| Slot width | Pin hole in the jig |
|---|---|
| 3.48 mm | 1.50 mm |
| 3.58 mm | 1.55 mm |
| 3.68 mm | 1.60 mm |

## Carrier boards

Compute module carrier boards have the connectors at the same place. The jig was compared with the layout of these two:

![Jig on both boards](docs/jig-on-boards.png)

- [Open Pedalboard main board](https://github.com/pedalboard/pedalboard-hw/issues/31): the holes are planned for the next version
- [Granit](https://github.com/laenzlinger/granit): the place for the holes is free, they are not added yet

## Build

All sizes are at the top of `hardware/jig.py`. The script generates the KiCad board.

```
make build    # generate hardware/df40c-jig.kicad_pcb
make test     # KiCad design rules
make gerber   # manufacturing files in out/
```

## Status

**First draft, not ordered or tested yet.**

- [ ] Measure the width of a real connector, then adjust the variants
- [ ] Order the jig. The three variants are separate pieces in one file
- [ ] Try it on a carrier board with the holes

## Related

- [Granit project](https://github.com/laenzlinger/granit) — CM4 carrier board where this jig will be used
- [Issue #39](https://github.com/laenzlinger/granit/issues/39) — original discussion

## License

[CERN Open Hardware Licence Version 2 - Permissive](https://ohwr.org/cern_ohl_p_v2.txt)
