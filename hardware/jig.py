#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["shapely==2.1.2"]
# ///
"""Generate the jig as a KiCad board. Origin: middle between the two connectors."""

import sys
import uuid

from shapely.affinity import rotate
from shapely.geometry import Point, box
from shapely.ops import unary_union

# Compute module carrier board, all sizes in mm
CONNECTOR_X = 16.96  # middle of each connector
BODY = (3.38, 22.6)  # DF40C-100DS, width and length from the datasheet
PADS = (1.89, 9.9)  # half size of the area with solder pads
PIN = (12.5, -21.0)  # first pin, the second one is point-symmetric
ROUTER = 0.5  # radius of the milling tool

# Variants: play of the connector in its slot, pin hole in the jig
VARIANTS = [(0.1, 1.50), (0.2, 1.55), (0.3, 1.60)]


def outline(play):
    """Shape of the jig. Point-symmetric, so it fits either way round."""
    body = box(-21.2, -14.2, 21.2, 14.2).union(box(-17.5, -23.5, 17.5, 23.5))
    window = box(-9, -12, 9, 12).buffer(1)
    gap = box(-22.2, 2.4, -19.2, 7.4)  # room for a capacitor on Granit
    cut = [window, gap, rotate(gap, 180, origin=(0, 0))]
    w, h = BODY[0] + play, BODY[1] + play
    for c in (-CONNECTOR_X, CONNECTOR_X):
        # the body is guided at the corners only, along the pads the slot is wider
        cut.append(box(c - w / 2, -h / 2, c + w / 2, h / 2))
        cut.append(box(c - 2.3, -10.1, c + 2.3, 10.1))
        cut += [
            Point(c + a * (w / 2 - ROUTER), b * (h / 2 + 0.05)).buffer(ROUTER, 32)
            for a in (-1, 1)
            for b in (-1, 1)
        ]
    shape = body.difference(unary_union(cut))
    # inner corners as the milling tool leaves them
    return shape.buffer(ROUTER, 16).buffer(-ROUTER, 16).simplify(0.004)


def check(shape, play):
    assert shape.geom_type == "Polygon", f"play {play}: jig falls apart"
    assert shape.buffer(-0.75).geom_type == "Polygon", "web narrower than 1.5 mm"
    for c in (-CONNECTOR_X, CONNECTOR_X):
        pads = box(c - PADS[0], -PADS[1], c + PADS[0], PADS[1])
        assert shape.distance(pads) > 0.15, "jig touches the solder paste"
        assert not shape.intersects(
            box(c - BODY[0] / 2, -BODY[1] / 2, c + BODY[0] / 2, BODY[1] / 2)
        ), "jig touches the connector"
    assert shape.exterior.distance(Point(PIN)) > 2, "pin too close to the edge"


def uid(*key):
    return uuid.uuid5(uuid.NAMESPACE_URL, "df40c-jig/" + "/".join(map(str, key)))


def board():
    out = [
        '(kicad_pcb (version 20241229) (generator "df40c-jig")',
        '(general (thickness 1)) (paper "A4")',
        '(layers (0 "F.Cu" signal) (2 "B.Cu" signal) (5 "F.SilkS" user "F.Silkscreen")'
        ' (7 "B.SilkS" user "B.Silkscreen") (1 "F.Mask" user) (3 "B.Mask" user)'
        ' (25 "Edge.Cuts" user))',
        "(setup (pad_to_mask_clearance 0))",
        '(net 0 "")',
    ]
    for i, (play, pin) in enumerate(VARIANTS):
        ox, oy = 60 + i * 48, 60
        shape = outline(play)
        check(shape, play)
        for r, ring in enumerate([shape.exterior, *shape.interiors]):
            pts = [(round(ox + x, 3), round(oy + y, 3)) for x, y in ring.coords]
            pts = " ".join(f"(xy {x} {y})" for x, y in pts[:-1])
            out.append(
                f"(gr_poly (pts {pts}) (stroke (width 0.05) (type solid)) (fill no)"
                f' (layer "Edge.Cuts") (uuid "{uid(i, "ring", r)}"))'
            )
        for s in (1, -1):
            out.append(
                f'(footprint "pin" (layer "F.Cu") (uuid "{uid(i, "pin", s)}")'
                f" (at {ox + s * PIN[0]} {oy + s * PIN[1]})"
                " (attr board_only exclude_from_pos_files exclude_from_bom)"
                f' (pad "" np_thru_hole circle (at 0 0) (size {pin} {pin}) (drill {pin})'
                f' (layers "*.Cu" "*.Mask") (uuid "{uid(i, "pad", s)}")))'
            )
        for text, y, size in (
            ("DF40C jig", -18, 1.6),
            (f"slot {BODY[0] + play:.2f}  pin {pin:.2f}", 18, 1.2),
        ):
            out.append(
                f'(gr_text "{text}" (at {ox} {oy + y} 0) (layer "F.SilkS")'
                f' (uuid "{uid(i, text)}") (effects (font (size {size} {size})'
                f" (thickness {size * 0.15:.3f}))))"
            )
    return "\n".join(out) + "\n)\n"


if __name__ == "__main__":
    with open(sys.argv[1], "w") as f:
        f.write(board())
