from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsProject,
    QgsRectangle
)
from qgis.utils import iface


def rotate_globe_view(
    lat=90,
    lon=0,
    rotation=0,
    radius_km=10500,
    update_project_crs=True
):
    """
    Create a globe-like azimuthal view from the existing QGIS canvas.

    Parameters
    ----------
    lat : float
        Center latitude. North Pole = 90, South Pole = -90.
    lon : float
        Center longitude, from -180 to 180.
    rotation : float
        Canvas rotation in degrees.
    radius_km : float
        Approximate radius of the displayed area in kilometres.
    update_project_crs : bool
        Whether to change the project CRS.

    Examples
    --------
    rotate_globe_view(90, 0, 10)    # North Pole
    rotate_globe_view(-90, 0, -10)  # South Pole
    """

    # Validate inputs
    if not -90 <= lat <= 90:
        raise ValueError("Latitude must be between -90 and 90.")

    if not -180 <= lon <= 180:
        raise ValueError("Longitude must be between -180 and 180.")

    if radius_km <= 0:
        raise ValueError("radius_km must be greater than zero.")

    # Define an Azimuthal Equidistant CRS centered at the given coordinates
    proj_string = (
        f"+proj=aeqd "
        f"+lat_0={lat} "
        f"+lon_0={lon} "
        f"+x_0=0 +y_0=0 "
        f"+datum=WGS84 "
        f"+units=m +no_defs +type=crs"
    )

    crs = QgsCoordinateReferenceSystem()

    if not crs.createFromProj(proj_string):
        raise RuntimeError("Could not create the requested CRS.")

    canvas = iface.mapCanvas()

    # Change the project CRS so the existing layers are reprojected
    if update_project_crs:
        QgsProject.instance().setCrs(crs)

    # Center the displayed extent on the projection origin
    radius = radius_km * 1000

    extent = QgsRectangle(
        -radius,
        -radius,
        radius,
        radius
    )

    canvas.setDestinationCrs(crs)
    canvas.setExtent(extent)

    # Rotate the map canvas
    canvas.setRotation(rotation)

    # Refresh the display
    canvas.refresh()

    print(
        f"View centered at {lat}°, {lon}° | "
        f"Rotation: {rotation}° | "
        f"CRS: Azimuthal Equidistant"
    )
    
    
    rotate_globe_view(
    lat=90,
    lon=0,
    rotation=10
)