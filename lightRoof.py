from build123d import *
from build123d import ExportSVG
import math


# ============================================================
# Parameters (mm / degrees)
# ============================================================

TotalWidth = 200.0
SlopeAngle = 15.0
TotalDepth = 200.0
Thickness = 3.0
WallSupportHeight = 20.0
wallSupportBelowRoof = 13.0

# Mounting holes
mountingHoleOffset = 20.0
mountingHoleDia = 4.1
mountingHoleHeadDia = 8.0
mountingHoleAngle = 90.0

# Wall support
wallsupportCornerDiameter = 6.0

# Roof
baseRoofFilledDia = 12.0
roofFrontRoundDia = 10.0
roofAngle = 5.0
vsupport = 15.0

# Lower fillet safety factor
maxFilletSafetyFactor = 0.95


def export_sketch_svg(sketch,filename,dimensions=None,title=None):
    # Rotate the XZ sketch onto the XY plane
    svg_sketch = sketch.rotate(Axis.X, 90)

    # Create SVG exporter
    exporter = ExportSVG()

    # Add drawing layer
    exporter.add_layer(
        "Sketch",
        line_color=(0, 0, 0),
        line_weight=0.5
    )

    # Export the sketch outlines
    exporter.add_shape(
        svg_sketch,
        layer="Sketch"
    )

    # Write SVG file
    exporter.write(filename)

    print(f"SVG exported: {filename}")


# ============================================================
# Calculated dimensions
# ============================================================

def calculate_dimensions():

    half_width = TotalWidth / 2.0
    slope_rad = math.radians(SlopeAngle)
    roof_angle_rad = math.radians(roofAngle)

    roof_height = half_width * math.tan(slope_rad)
    vertical_thickness = Thickness / math.cos(slope_rad)

    wall_top = roof_height + WallSupportHeight
    wall_bottom = -vertical_thickness - wallSupportBelowRoof

    roof_direction = (
        0,
        math.cos(roof_angle_rad),
        -math.sin(roof_angle_rad)
    )

    return {
        "half_width": half_width,
        "roof_height": roof_height,
        "vertical_thickness": vertical_thickness,
        "wall_top": wall_top,
        "wall_bottom": wall_bottom,
        "roof_direction": roof_direction,
        "roof_angle_rad": roof_angle_rad,
        "slope_rad": slope_rad,
    }


# ============================================================
# Roof
# ============================================================
def create_roof(d):

    half_width = d["half_width"]
    roof_height = d["roof_height"]
    vertical_thickness = d["vertical_thickness"]

    # Calculate the reinforcement geometry
    support_half_width = vsupport / 2.0

    if vsupport < 0 or vsupport >= TotalWidth:
        raise ValueError("vsupport must be between 0 and TotalWidth")

    # Height of the underside of the reinforcement
    support_bottom = (
        roof_height
        - vertical_thickness
        - support_half_width * math.tan(math.radians(SlopeAngle))
    )

    with BuildPart() as roof_part:

        with BuildSketch(Plane.XZ) as roof_sketch:

            with BuildLine():

                Polyline(
                    # Upper roof surface
                    (-half_width, 0),
                    (0, roof_height),
                    (half_width, 0),

                    # Right roof edge
                    (half_width, -vertical_thickness),

                    # Right underside of roof
                    (support_half_width, support_bottom),

                    # Flat underside of central reinforcement
                    (-support_half_width, support_bottom),

                    # Left underside of roof
                    (-half_width, -vertical_thickness),

                    close=True
                )

            make_face()

        export_sketch_svg(
            roof_sketch.sketch,
            "roof_profile.svg"
            )
        # Extrude roof at the specified angle
        extrude(
            amount=TotalDepth,
            dir=d["roof_direction"]
        )

        # Round the front outer corners
        if roofFrontRoundDia > 0:
            round_roof_front(roof_part, d)

    return roof_part.part
# ============================================================
# Roof front corner rounding
# ============================================================

def round_roof_front(part, d):

    radius = roofFrontRoundDia / 2.0
    half_width = d["half_width"]

    front_y = max(v.Y for v in part.part.vertices())

    front_edges = []

    for edge in part.edges():

        if edge.geom_type != GeomType.LINE:
            continue

        vertices = edge.vertices()

        if len(vertices) != 2:
            continue

        p1, p2 = vertices

        at_front = (
            abs(p1.Y - front_y) < 0.01
            and abs(p2.Y - front_y) < 0.01
        )

        at_side = (
            abs(abs(p1.X) - half_width) < 0.01
            and abs(abs(p2.X) - half_width) < 0.01
        )

        is_vertical = (
            abs(p1.X - p2.X) < 0.01
            and abs(p1.Y - p2.Y) < 0.01
            and abs(p1.Z - p2.Z) > 0.01
        )

        if at_front and at_side and is_vertical:
            front_edges.append(edge)

    if len(front_edges) != 2:
        raise ValueError(
            f"Expected 2 front roof edges, found {len(front_edges)}"
        )

    fillet(front_edges, radius=radius)


# ============================================================
# Wall support
# ============================================================
def create_wall_support(d):

    half_width = d["half_width"]
    wall_top = d["wall_top"]
    vertical_thickness = d["vertical_thickness"]

    # Extend wall support below the lowest roof edge
    wall_bottom = -vertical_thickness - wallSupportBelowRoof

    corner_radius = wallsupportCornerDiameter / 2.0

    with BuildPart() as wall_part:

        with BuildSketch(Plane.XZ) as wall_sketch:

            with BuildLine():

                # Bottom and right edge
                Polyline(
                    (-half_width, wall_bottom),
                    (half_width, wall_bottom),
                    (half_width, wall_top - corner_radius)
                )

                # Top right rounded corner
                RadiusArc(
                    (half_width, wall_top - corner_radius),
                    (half_width - corner_radius, wall_top),
                    -corner_radius
                )

                # Top edge
                Line(
                    (half_width - corner_radius, wall_top),
                    (-half_width + corner_radius, wall_top)
                )

                # Top left rounded corner
                RadiusArc(
                    (-half_width + corner_radius, wall_top),
                    (-half_width, wall_top - corner_radius),
                    -corner_radius
                )

                # Left edge
                Line(
                    (-half_width, wall_top - corner_radius),
                    (-half_width, wall_bottom)
                )

            make_face()
            export_sketch_svg(
            wall_sketch.sketch,
            "wall_profile.svg"
            )
        # Extrude wall support towards the roof
        extrude(
            amount=Thickness,
            dir=(0, 1, 0)
        )

    return wall_part.part


# ============================================================
# Find roof-to-wall junction edges
# ============================================================

def find_roof_junction_edges(part, d, upper=True):

    half_width = d["half_width"]
    roof_height = d["roof_height"]
    vertical_thickness = d["vertical_thickness"]

    slope_rad = d["slope_rad"]
    roof_angle_rad = d["roof_angle_rad"]

    edges_found = []

    # The roof drops as Y increases.
    junction_drop = Thickness * math.tan(roof_angle_rad)

    for edge in part.edges():

        if edge.geom_type != GeomType.LINE:
            continue

        vertices = edge.vertices()

        if len(vertices) != 2:
            continue

        p1, p2 = vertices

        # Junction is on the front face of the wall support
        if not (
            abs(p1.Y - Thickness) < 0.01
            and abs(p2.Y - Thickness) < 0.01
        ):
            continue

        # Only select the two long sloping edges
        if not (
            half_width * 0.9 < edge.length < half_width * 1.5
        ):
            continue

        # Calculate expected roof surface height
        mid_x = (p1.X + p2.X) / 2.0
        mid_z = (p1.Z + p2.Z) / 2.0

        expected_upper_z = (
            roof_height
            - abs(mid_x) * math.tan(slope_rad)
            - junction_drop
        )

        expected_lower_z = (
            expected_upper_z - vertical_thickness
        )

        expected_z = (
            expected_upper_z if upper else expected_lower_z
        )

        if abs(mid_z - expected_z) < 0.05:
            edges_found.append(edge)

    return edges_found


# ============================================================
# Upper roof fillet
# ============================================================

def fillet_roof_upper(part, d):

    if baseRoofFilledDia <= 0:
        return

    radius = baseRoofFilledDia / 2.0

    edges = find_roof_junction_edges(
        part,
        d,
        upper=True
    )

    print(f"Upper fillet edges found: {len(edges)}")

    if len(edges) != 2:
        raise ValueError(
            f"Expected 2 upper roof edges, found {len(edges)}"
        )

    fillet(edges, radius=radius)

    print(f"Upper fillet radius: {radius:.3f} mm")


# ============================================================
# Lower roof fillet
# ============================================================
def fillet_roof_lower(part, d):

    edges = find_roof_junction_edges(
        part,
        d,
        upper=False
    )

    print(f"Lower fillet edges found: {len(edges)}")

    if len(edges) != 2:
        raise ValueError(
            f"Expected 2 lower roof edges, found {len(edges)}"
        )

    # Start with a radius equal to half the roof thickness.
    # Reduce progressively until a valid fillet is found.
    radius = Thickness / 2.0

    min_radius = 0.1
    reduction_factor = 0.8

    while radius >= min_radius:

        try:
            fillet(edges, radius=radius)

            print(
                f"Lower fillet successfully applied: "
                f"{radius:.3f} mm"
            )

            return

        except (ValueError, RuntimeError):

            print(
                f"Lower fillet failed at radius "
                f"{radius:.3f} mm"
            )

            radius *= reduction_factor

    raise ValueError(
        "Unable to create lower roof fillet "
        "even with a radius of 0.1 mm"
    )


# ============================================================
# Mounting holes
# ============================================================

def create_mounting_holes(d):

    half_width = d["half_width"]
    wall_top = d["wall_top"]

    hole_x = half_width - mountingHoleOffset
    hole_z = wall_top - mountingHoleOffset

    if mountingHoleDia <= 0:
        raise ValueError("Invalid mounting hole diameter")

    if mountingHoleHeadDia <= mountingHoleDia:
        raise ValueError("Invalid countersink diameter")

    countersink_depth = (
        (mountingHoleHeadDia - mountingHoleDia) / 2.0
        / math.tan(math.radians(mountingHoleAngle / 2.0))
    )

    if countersink_depth > Thickness:
        raise ValueError("Countersink exceeds wall thickness")

    if mountingHoleOffset <= mountingHoleHeadDia / 2:
        raise ValueError("Mounting holes too close to edges")

    for x in (-hole_x, hole_x):

        # Through hole
        with Locations((x, Thickness, hole_z)):
            Cylinder(
                radius=mountingHoleDia / 2,
                height=Thickness,
                rotation=(90, 0, 0),
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT
            )

        # Countersink
        with Locations((x, Thickness, hole_z)):
            Cone(
                bottom_radius=mountingHoleHeadDia / 2,
                top_radius=mountingHoleDia / 2,
                height=countersink_depth,
                rotation=(90, 0, 0),
                align=(Align.CENTER, Align.CENTER, Align.MIN),
                mode=Mode.SUBTRACT
            )


# ============================================================
# Main model assembly
# ============================================================

def create_light_cover(
    roof=True,
    wallsupport=True,
    holes=True,
    upper_fillet=False,
    lower_fillet=False
):

    d = calculate_dimensions()

    with BuildPart() as cover:

        # Roof
        if roof:
            insert(create_roof(d))

        # Wall support
        if wallsupport:
            insert(create_wall_support(d))

        # Roof-to-wall fillets
        if roof and wallsupport:

            if upper_fillet:
                fillet_roof_upper(cover, d)

            if lower_fillet:
                fillet_roof_lower(cover, d)

        # Mounting holes
        if wallsupport and holes:
            create_mounting_holes(d)

    return cover.part


# ============================================================
# Main
# ============================================================

def main():

    result = create_light_cover(
        roof=True,
        wallsupport=True,
        holes=True,
        upper_fillet=True,
        lower_fillet=True
    )

    export_stl(result, "light_cover.stl")

    print("Model exported: light_cover.stl")


if __name__ == "__main__":
    main()