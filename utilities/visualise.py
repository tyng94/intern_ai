import folium
from shapely.geometry import mapping, Point
from shapely.geometry.base import BaseGeometry


def visualise_many(
    shapes: list[BaseGeometry],
    points: list[Point] | None = None,
    output_path: str = "utilities/map.html",
) -> folium.Map:
    """Visualise a list of shapely geometries and optional points on an interactive map."""
    centroid = shapes[0].centroid
    m = folium.Map(location=[centroid.y, centroid.x], zoom_start=14)

    for shape in shapes:
        folium.GeoJson(
            {"type": "Feature", "geometry": mapping(shape), "properties": {}},
            style_function=lambda _: {
                "fillColor": "#3388ff",
                "color": "#3388ff",
                "weight": 2,
                "fillOpacity": 0.4,
            },
        ).add_to(m)

    if points:
        for point in points:
            folium.Marker(
                location=[point.y, point.x],
                tooltip=f"{point.y}, {point.x}",
            ).add_to(m)

    m.save(output_path)
    print(f"Map saved to {output_path}")
    return m
