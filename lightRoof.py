from build123d import *
import math

# ============================================================
# Parameters (mm / degrees)
# ============================================================

TotalWidth = 200.0
SlopeAngle = 15.0
TotalDepth = 200.0
Thickness = 3.0
WallSupportHeight = 60.0

# Mounting holes
mountingHoleOffset = 20.0
mountingHoleDia = 3.0
mountingHoleHeadDia = 6.0
mountingHoleAngle = 90.0


def create_light_cover():

    HalfWidth = TotalWidth / 2.0
    AngleRad = math.radians(SlopeAngle)

    RoofHeight = HalfWidth * math.tan(AngleRad)
    VerticalThickness = Thickness / math.cos(AngleRad)

    WallTop = RoofHeight + WallSupportHeight

    # ========================================================
    # Mounting hole calculations
    # ========================================================

    HoleX = HalfWidth - mountingHoleOffset
    HoleZ = WallTop - mountingHoleOffset

    CountersinkDepth = (
        (mountingHoleHeadDia - mountingHoleDia) / 2.0
        / math.tan(math.radians(mountingHoleAngle / 2.0))
    )

    if mountingHoleDia <= 0 or mountingHoleHeadDia <= mountingHoleDia:
        raise ValueError("Invalid mounting hole diameters")

    if CountersinkDepth > Thickness:
        raise ValueError("Countersink is deeper than wall thickness")

    if mountingHoleOffset <= mountingHoleHeadDia / 2:
        raise ValueError("Mounting holes are too close to the edges")

    # ========================================================
    # Create model
    # ========================================================

    with BuildPart() as cover:

        # ----------------------------------------------------
        # Roof
        # ----------------------------------------------------

        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(
                    (-HalfWidth, 0),
                    (0, RoofHeight),
                    (HalfWidth, 0),
                    (HalfWidth, -VerticalThickness),
                    (0, RoofHeight - VerticalThickness),
                    (-HalfWidth, -VerticalThickness),
                    close=True
                )
            make_face()

        extrude(amount=TotalDepth, dir=(0, 1, 0))

        # ----------------------------------------------------
        # Wall support
        # ----------------------------------------------------

        with Locations(
            (0, Thickness / 2, (WallTop - VerticalThickness) / 2)
        ):
            Box(
                TotalWidth,
                Thickness,
                WallTop + VerticalThickness
            )

        # ----------------------------------------------------
        # Mounting holes
        # ----------------------------------------------------

        for x in (-HoleX, HoleX):

            # Through hole, along Y axis
            hole = (
                Pos(x, Thickness, HoleZ)
                * Rot(90, 0, 0)
                * Cylinder(
                    radius=mountingHoleDia / 2,
                    height=Thickness,
                    align=(Align.CENTER, Align.CENTER, Align.MIN)
                )
            )

            insert(hole, mode=Mode.SUBTRACT)

            # Countersink on front face (Y = Thickness)
            countersink = (
                Pos(x, Thickness, HoleZ)
                * Rot(90, 0, 0)
                * Cone(
                    bottom_radius=mountingHoleHeadDia / 2,
                    top_radius=mountingHoleDia / 2,
                    height=CountersinkDepth,
                    align=(Align.CENTER, Align.CENTER, Align.MIN)
                )
            )

            insert(countersink, mode=Mode.SUBTRACT)

    return cover.part


def main():

    result = create_light_cover()

    export_stl(result, "light_cover.stl")


if __name__ == "__main__":
    main()