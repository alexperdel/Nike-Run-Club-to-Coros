#!/usr/bin/env python3
"""
Convierte actividades de Nike Run Club (JSON) a formato TCX (Training Center XML)
que es compatible con COROS
"""

import json
import os
from datetime import datetime
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, ElementTree, tostring
from xml.dom import minidom


class NikeToTCXConverter:
    """Convierte actividades Nike JSON a TCX"""

    TCX_NAMESPACE = "http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"

    def __init__(self):
        pass

    def convert_activity(self, nike_json_path, output_path):
        """Convierte una actividad individual de JSON a TCX"""

        # Cargar datos de Nike
        with open(nike_json_path, 'r', encoding='utf-8') as f:
            activity = json.load(f)

        # Crear estructura TCX
        tcx_root = self.create_tcx_structure(activity)

        # Guardar archivo TCX
        tcx_string = self.prettify_xml(tcx_root)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(tcx_string)

        return output_path

    def create_tcx_structure(self, activity):
        """Crea la estructura XML TCX desde los datos de Nike"""

        # Root
        root = Element('TrainingCenterDatabase', {
            'xmlns': self.TCX_NAMESPACE,
            'xmlns:xsi': 'http://www.w3.org/2001/XMLSchema-instance',
            'xsi:schemaLocation': f'{self.TCX_NAMESPACE} http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd'
        })

        activities = SubElement(root, 'Activities')
        act = SubElement(activities, 'Activity', {'Sport': 'Running'})

        # ID (fecha de inicio)
        start_time = datetime.fromtimestamp(activity['start_epoch_ms'] / 1000)
        SubElement(act, 'Id').text = start_time.strftime('%Y-%m-%dT%H:%M:%SZ')

        # Notes - Activity name (COROS reads this field)
        activity_name = activity.get('tags', {}).get('com.nike.name', '')
        if activity_name:
            SubElement(act, 'Notes').text = activity_name

        # Lap
        lap = SubElement(act, 'Lap', {'StartTime': start_time.strftime('%Y-%m-%dT%H:%M:%SZ')})

        # Resumen de Lap
        total_seconds = activity['active_duration_ms'] / 1000
        SubElement(lap, 'TotalTimeSeconds').text = str(total_seconds)

        # Extraer métricas de summaries
        distance_km = self.get_summary_value(activity, 'distance')
        calories = self.get_summary_value(activity, 'calories')

        SubElement(lap, 'DistanceMeters').text = str(distance_km * 1000) if distance_km else '0'
        SubElement(lap, 'Calories').text = str(int(calories)) if calories else '0'
        SubElement(lap, 'Intensity').text = 'Active'
        SubElement(lap, 'TriggerMethod').text = 'Manual'

        # Track con trackpoints
        track = SubElement(lap, 'Track')

        # Obtener datos de métricas detalladas
        metrics_data = self.extract_metrics(activity)

        # Crear trackpoints
        self.create_trackpoints(track, metrics_data, start_time)

        return root

    def get_summary_value(self, activity, metric_name):
        """Obtiene el valor de un summary"""
        summaries = activity.get('summaries', [])
        for summary in summaries:
            if summary.get('metric') == metric_name:
                return summary.get('value')
        return None

    def extract_metrics(self, activity):
        """Extrae y sincroniza las métricas de la actividad"""
        metrics = activity.get('metrics', [])

        # Extraer cada tipo de métrica
        data = {}
        for metric in metrics:
            metric_type = metric.get('type')
            if metric_type in ['latitude', 'longitude', 'elevation', 'distance', 'speed', 'pace']:
                data[metric_type] = metric.get('values', [])

        return data

    def create_trackpoints(self, track, metrics_data, start_time):
        """Crea los trackpoints desde las métricas"""

        # Usar latitude como referencia (debería tener un punto por cada lectura GPS)
        latitude_points = metrics_data.get('latitude', [])
        longitude_points = metrics_data.get('longitude', [])
        elevation_points = metrics_data.get('elevation', [])
        distance_points = metrics_data.get('distance', [])

        if not latitude_points or not longitude_points:
            # No hay datos GPS, crear al menos un trackpoint básico
            tp = SubElement(track, 'Trackpoint')
            SubElement(tp, 'Time').text = start_time.strftime('%Y-%m-%dT%H:%M:%SZ')
            return

        # Crear diccionarios por timestamp para matching rápido
        lon_by_time = {p['start_epoch_ms']: p['value'] for p in longitude_points}
        ele_by_time = {p['start_epoch_ms']: p['value'] for p in elevation_points}

        # Calcular distancia acumulada
        cumulative_distance = 0
        dist_by_time = {}
        for dist_point in distance_points:
            cumulative_distance += dist_point['value']
            dist_by_time[dist_point['start_epoch_ms']] = cumulative_distance

        # Crear un trackpoint por cada punto de latitud
        for lat_point in latitude_points:
            timestamp_ms = lat_point['start_epoch_ms']
            timestamp = datetime.fromtimestamp(timestamp_ms / 1000)

            tp = SubElement(track, 'Trackpoint')
            SubElement(tp, 'Time').text = timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')

            # Posición (GPS)
            if timestamp_ms in lon_by_time:
                position = SubElement(tp, 'Position')
                SubElement(position, 'LatitudeDegrees').text = str(lat_point['value'])
                SubElement(position, 'LongitudeDegrees').text = str(lon_by_time[timestamp_ms])

            # Elevación
            if timestamp_ms in ele_by_time:
                SubElement(tp, 'AltitudeMeters').text = str(ele_by_time[timestamp_ms])

            # Distancia
            if timestamp_ms in dist_by_time:
                SubElement(tp, 'DistanceMeters').text = str(dist_by_time[timestamp_ms] * 1000)

    def prettify_xml(self, elem):
        """Formatea el XML para que sea legible"""
        rough_string = tostring(elem, encoding='unicode')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ", encoding='UTF-8').decode('utf-8')


def main():
    import sys

    if len(sys.argv) < 3:
        print("Uso: python nike_to_tcx.py <input.json> <output.tcx>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    converter = NikeToTCXConverter()
    result = converter.convert_activity(input_file, output_file)

    print(f"✓ Convertido: {output_file}")


if __name__ == '__main__':
    main()
