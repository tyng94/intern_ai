# Given many shapes and a point, find the shapes that contain the point.
import csv
import sys
sys.path.insert(0, "utilities")

import fiona
from fiona.crs import from_epsg
from shapely.geometry import Point, Polygon, mapping
from visualise import visualise_many


def point_in_polygon(point, polygon):
    """
    point: (x, y)
    polygon: list of (x, y) vertices
    """
    x, y = point
    n = len(polygon)
    inside = False

    j = n - 1
    for i in range(n):
        xi, yi = polygon[i]
        xj, yj = polygon[j]

        # Check if edge crosses the horizontal ray from point
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i

    return inside


def find_containing_shapes(point, shapes):
    return [shape for shape in shapes if point_in_polygon(point, shape["coordinates"])]


class OrgAShapeParser:
    """TSV: id, fill, coordinates as lat,lon;lat,lon"""
    def parse(self, filepath):
        shapes = []
        with open(filepath) as f:
            headers = f.readline().strip().split("\t")
            for line in f:
                row = dict(zip(headers, line.strip().split("\t", maxsplit=len(headers) - 1)))
                coords = []
                for pair in row["coordinates"].split(";"):
                    lat, lon = pair.split(",")
                    coords.append((float(lat), float(lon)))
                shapes.append({"id": row["id"], "fill": row["fill"], "coordinates": coords})
        return shapes


class OrgBShapeParser:
    """TSV: id, colour, data as lat,lon;lat,lon"""
    def parse(self, filepath):
        shapes = []
        with open(filepath) as f:
            headers = f.readline().strip().split("\t")
            for line in f:
                row = dict(zip(headers, line.strip().split("\t", maxsplit=len(headers) - 1)))
                coords = []
                for pair in row["data"].split(";"):
                    lat, lon = pair.split(",")
                    coords.append((float(lat), float(lon)))
                shapes.append({"id": row["id"], "fill": row["colour"], "coordinates": coords})
        return shapes


class OrgCShapeParser:
    """TSV: id, fill, coordinates as lon,lat;lon,lat"""
    def parse(self, filepath):
        shapes = []
        with open(filepath) as f:
            headers = f.readline().strip().split("\t")
            for line in f:
                row = dict(zip(headers, line.strip().split("\t", maxsplit=len(headers) - 1)))
                coords = []
                for pair in row["coordinates"].split(";"):
                    lon, lat = pair.split(",")
                    coords.append((float(lat), float(lon)))
                shapes.append({"id": row["id"], "fill": row["fill"], "coordinates": coords})
        return shapes


class OrgDShapeParser:
    """TSV: id, fill, coordinates as lon:lat,lon:lat"""
    def parse(self, filepath):
        shapes = []
        with open(filepath) as f:
            headers = f.readline().strip().split("\t")
            for line in f:
                row = dict(zip(headers, line.strip().split("\t", maxsplit=len(headers) - 1)))
                coords = []
                for pair in row["coordinates"].split(","):
                    lon, lat = pair.split(":")
                    coords.append((float(lat), float(lon)))
                shapes.append({"id": row["id"], "fill": row["fill"], "coordinates": coords})
        return shapes


class OrgEShapeParser:
    """CSV: id, fill, coordinates as [lat,lon][lat,lon]"""
    def parse(self, filepath):
        shapes = []
        with open(filepath) as f:
            headers = f.readline().strip().split(",")
            for line in f:
                row = dict(zip(headers, line.strip().split(",", maxsplit=len(headers) - 1)))
                coords = []
                for pair in row["coordinates"].strip("[]").split("]["):
                    lat, lon = pair.split(",")
                    coords.append((float(lat), float(lon)))
                shapes.append({"id": row["id"], "fill": row["fill"], "coordinates": coords})
        return shapes


class ShapeParserFactory:
    @staticmethod
    def create(filepath):
        import re
        match = re.search(r"(org[A-Z])_", filepath)
        org = match.group(1) if match else None
        match org:
            case "orgA": return OrgAShapeParser()
            case "orgB": return OrgBShapeParser()
            case "orgC": return OrgCShapeParser()
            case "orgD": return OrgDShapeParser()
            case "orgE": return OrgEShapeParser()
            case _:      raise ValueError(f"Unknown organisation in filepath: {filepath}")


if __name__ == "__main__":
    shapes = ShapeParserFactory.create("orgA_001.tsv").parse("orgA_001.tsv")
    point = (1.35, 103.82)  # example point
    result = find_containing_shapes(point, shapes)
    print("Shapes containing the point:")
    for shape in result:
        print(f"  id={shape['id']}, fill={shape['fill']}")

    shapely_shapes = [Polygon([(lon, lat) for lat, lon in s["coordinates"]]) for s in shapes]
    shapely_point = Point(point[1], point[0])

    schema_polygons = {"geometry": "Polygon", "properties": {"id": "str", "fill": "str"}}
    with fiona.open("shapes.geojson", "w", driver="GeoJSON", crs=from_epsg(4326), schema=schema_polygons) as dst:
        for s, geom in zip(shapes, shapely_shapes):
            dst.write({"geometry": mapping(geom), "properties": {"id": s["id"], "fill": s["fill"]}})

    schema_point = {"geometry": "Point", "properties": {}}
    with fiona.open("point.geojson", "w", driver="GeoJSON", crs=from_epsg(4326), schema=schema_point) as dst:
        dst.write({"geometry": mapping(shapely_point), "properties": {}})
