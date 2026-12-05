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


def create_light_cover():

    HalfWidth = TotalWidth / 2.0
    AngleRad = math.radians(SlopeAngle)

    RoofHeight = HalfWidth * math.tan(AngleRad)
    VerticalThickness = Thickness / math.cos(AngleRad)

    WallTop = RoofHeight + WallSupportHeight

    with BuildPart() as cover:

        # ====================================================
        # Roof
        # ====================================================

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

        # ====================================================
        # Wall support (back plate)
        # ====================================================

        # Vertical rectangular plate across the roof width
        # Positioned at the back (Y = 0)

        with Locations(
            (0, Thickness / 2, (WallTop - VerticalThickness) / 2)
        ):
            Box(
                TotalWidth,
                Thickness,
                WallTop + VerticalThickness
            )

    return cover.part


def main():

    result = create_light_cover()

    export_stl(result, "light_cover.stl")




if __name__ == "__main__":
    main()