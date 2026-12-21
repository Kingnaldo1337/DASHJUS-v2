"""Transforma a malha GeoJSON de UFs do IBGE em caminhos SVG locais."""

import json
import sys
from pathlib import Path

codes = {
    "11": "RO",
    "12": "AC",
    "13": "AM",
    "14": "RR",
    "15": "PA",
    "16": "AP",
    "17": "TO",
    "21": "MA",
    "22": "PI",
    "23": "CE",
    "24": "RN",
    "25": "PB",
    "26": "PE",
    "27": "AL",
    "28": "SE",
    "29": "BA",
    "31": "MG",
    "32": "ES",
    "33": "RJ",
    "35": "SP",
    "41": "PR",
    "42": "SC",
    "43": "RS",
    "50": "MS",
    "51": "MT",
    "52": "GO",
    "53": "DF",
}


def path(ring):
    points = []
    for lon, lat in ring:
        if not (-75 <= lon <= -30 and -35 <= lat <= 6):
            raise ValueError("Coordenada fora da extensão prevista")
        point = f"{(lon + 75) * 10:.1f},{(6 - lat) * 10:.1f}"
        if not points or point != points[-1]:
            points.append(point)
    return "M" + " ".join(points) + "Z"


def convert(features):
    result = {}
    for feature in features:
        uf = codes[feature["properties"]["codarea"]]
        geometry = feature["geometry"]
        polygons = geometry["coordinates"]
        if geometry["type"] == "Polygon":
            polygons = [polygons]
        elif geometry["type"] != "MultiPolygon":
            raise ValueError("Geometria inválida")
        result[uf] = "".join(path(ring) for polygon in polygons for ring in polygon)
    if len(result) != 27:
        raise ValueError("Malha incompleta")
    return result


if __name__ == "__main__":
    data = convert(json.loads(Path(sys.argv[1]).read_text())["features"])
    print(json.dumps(data, sort_keys=True, indent=2))
