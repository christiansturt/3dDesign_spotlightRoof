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

wallsupportCornerDiameter = 6.0


def create_light_cover(roof=True, wallsupport=True,holes=True):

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
        if roof:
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
        # Wall support with rounded top corners
        # ----------------------------------------------------

        CornerRadius = wallsupportCornerDiameter / 2.0
        if wallsupport:
            #with BuildSketch(Plane.XZ.offset(-Thickness)):
            with BuildSketch(Plane.XZ):    

                with BuildLine():

                    # Bottom and right edge
                    Polyline(
                        (-HalfWidth, -VerticalThickness),
                        (HalfWidth, -VerticalThickness),
                        (HalfWidth, WallTop - CornerRadius)
                    )

                    # Top right corner
                    RadiusArc(
                        (HalfWidth, WallTop - CornerRadius),
                        (HalfWidth - CornerRadius, WallTop),
                        -CornerRadius
                    )

                    # Top edge
                    Line(
                        (HalfWidth - CornerRadius, WallTop),
                        (-HalfWidth + CornerRadius, WallTop)
                    )

                    # Top left corner
                    # RadiusArc(
                    #     (-HalfWidth + CornerRadius, WallTop),
                    #     (-HalfWidth, WallTop - CornerRadius),
                    #     CornerRadius
                    # )
                    RadiusArc(
                        (-HalfWidth + CornerRadius, WallTop),
                        (-HalfWidth, WallTop - CornerRadius),
                        -CornerRadius
                        )

                    # Left edge
                    Line(
                        (-HalfWidth, WallTop - CornerRadius),
                        (-HalfWidth, -VerticalThickness)
                    )

                make_face()

            extrude(amount=Thickness, dir=(0, 1, 0))

            # ----------------------------------------------------
            # Mounting holes
            # ----------------------------------------------------
            if holes:
                for x in (-HoleX, HoleX):

                    # Through hole
                    with Locations((x, Thickness, HoleZ)):
                        Cylinder(
                            radius=mountingHoleDia / 2,
                            height=Thickness,
                            rotation=(90, 0, 0),
                            align=(Align.CENTER, Align.CENTER, Align.MIN),
                            mode=Mode.SUBTRACT
                        )

                    # Countersink
                    with Locations((x, Thickness, HoleZ)):
                        Cone(
                            bottom_radius=mountingHoleHeadDia / 2,
                            top_radius=mountingHoleDia / 2,
                            height=CountersinkDepth,
                            rotation=(90, 0, 0),
                            align=(Align.CENTER, Align.CENTER, Align.MIN),
                            mode=Mode.SUBTRACT
                        )

    return cover.part


def main():

    result = create_light_cover()

    export_stl(result, "light_cover.stl")


if __name__ == "__main__":
    main()