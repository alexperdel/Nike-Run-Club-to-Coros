#!/usr/bin/env python3
"""
Script de prueba para verificar que el token funciona
"""

import os
from dotenv import load_dotenv
import requests

# Cargar variables de entorno desde .env
load_dotenv()

token = os.getenv('NIKE_ACCESS_TOKEN')

if not token:
    print("✗ Error: No se encontró NIKE_ACCESS_TOKEN en el archivo .env")
    print("  Asegúrate de que el archivo .env existe y contiene el token")
    exit(1)

print(f"✓ Token cargado desde .env")
print(f"  Primeros 50 caracteres: {token[:50]}...")
print(f"  Longitud del token: {len(token)} caracteres")

session = requests.Session()
session.headers.update({
    'Authorization': f'Bearer {token}',
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
})

print("\nProbando conexión a Nike API...")

try:
    # Usar la URL correcta de la API
    response = session.get("https://api.nike.com/plus/v3/activities/before_id/v3/*?limit=1&types=run,jogging&include_deleted=false")
    response.raise_for_status()
    data = response.json()

    print("✓ ¡Conexión exitosa!")

    total = len(data.get('activities', []))
    print(f"✓ Actividades en primera página: {total}")

    if 'activities' in data and len(data['activities']) > 0:
        activity = data['activities'][0]
        print(f"\n✓ Primera actividad:")
        print(f"  - ID: {activity.get('id')}")
        print(f"  - Tipo: {activity.get('type')}")
        print(f"  - Inicio: {activity.get('start_epoch_ms')}")

except requests.exceptions.HTTPError as e:
    if e.response.status_code == 401:
        print("✗ Error 401: Token inválido o expirado")
        print("  Necesitas obtener un nuevo token desde el navegador")
    else:
        print(f"✗ Error HTTP: {e}")
except Exception as e:
    print(f"✗ Error: {e}")
