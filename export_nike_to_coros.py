#!/usr/bin/env python3
"""
Script to export Nike Run Club activities and convert them to TCX format
for importing into COROS.

Usage:
    python export_nike_to_coros.py

The token is loaded automatically from the .env file
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class NikeRunClubExporter:
    """Nike Run Club activity exporter"""

    BASE_URL = "https://api.nike.com/plus/v3/activities"

    def __init__(self, access_token):
        self.access_token = access_token
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {access_token}',
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })

    def get_activities(self, limit=30):
        """Gets all user activities"""
        activities = []
        before_id = "*"  # Start from the beginning
        page = 1

        print("Downloading activities from Nike Run Club...")

        while True:
            url = f"{self.BASE_URL}/before_id/v3/{before_id}"
            params = {
                'limit': limit,
                'types': 'run,jogging',
                'include_deleted': 'false'
            }

            try:
                response = self.session.get(url, params=params)
                response.raise_for_status()
                data = response.json()

                if 'activities' not in data or len(data['activities']) == 0:
                    print(f"  ✓ Page {page}: No more activities")
                    break

                batch = data['activities']
                activities.extend(batch)
                print(f"  Page {page}: +{len(batch)} activities (total: {len(activities)})")

                # Get the ID for the next page
                paging = data.get('paging', {})
                next_before_id = paging.get('before_id')

                if not next_before_id or len(batch) < limit:
                    # No more pages
                    print(f"  ✓ Last page reached")
                    break

                before_id = next_before_id
                page += 1

            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 401:
                    print("Error: Invalid or expired access token")
                    sys.exit(1)
                else:
                    print(f"Error getting activities: {e}")
                    print(f"Response: {e.response.text if hasattr(e, 'response') else 'N/A'}")
                    break
            except Exception as e:
                print(f"Unexpected error: {e}")
                break

        print(f"\n✓ Total activities downloaded: {len(activities)}")
        return activities

    def get_activity_detail(self, activity_id):
        """Gets complete activity details including GPS data"""
        url = f"https://api.nike.com/sport/v3/me/activity/{activity_id}"
        params = {'metrics': 'ALL'}

        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"  ⚠ No se pudieron obtener detalles GPS de {activity_id[:8]}...")
            return None

    def save_activities_json(self, activities, output_dir):
        """Saves activities in JSON format"""
        output_path = Path(output_dir) / "nike_activities"
        output_path.mkdir(parents=True, exist_ok=True)

        print(f"\nGetting GPS details for {len(activities)} activities...")
        successful = 0

        for i, activity in enumerate(activities, 1):
            activity_id = activity['id']
            filename = output_path / f"{activity_id}.json"

            # Try to get complete details with GPS
            detail = self.get_activity_detail(activity_id)

            if detail:
                # Save activity with GPS details
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(detail, f, indent=2, ensure_ascii=False)
                successful += 1
            else:
                # Save at least the basic data we already have
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(activity, f, indent=2, ensure_ascii=False)

            if i % 10 == 0:
                print(f"  Processed {i}/{len(activities)} activities...")

        print(f"\n✓ Activities saved to: {output_path}")
        print(f"  - With GPS details: {successful}")
        print(f"  - Basic data only: {len(activities) - successful}")
        return output_path


def convert_to_tcx(activities_dir, output_dir):
    """
    Converts JSON activities to TCX format

    TCX (Training Center XML) is the format accepted by COROS
    """
    from nike_to_tcx import NikeToTCXConverter
    import zipfile

    print("\n🔄 Converting activities to TCX format...")

    # Create output directory for TCX files
    tcx_dir = Path(output_dir) / "tcx_activities"
    tcx_dir.mkdir(parents=True, exist_ok=True)

    converter = NikeToTCXConverter()

    # Get all JSON files
    json_files = list(Path(activities_dir).glob("*.json"))
    converted = 0

    for i, json_file in enumerate(json_files, 1):
        tcx_file = tcx_dir / f"{json_file.stem}.tcx"

        try:
            converter.convert_activity(str(json_file), str(tcx_file))
            converted += 1
        except Exception as e:
            print(f"  ⚠ Error converting {json_file.name}: {e}")

        if i % 10 == 0:
            print(f"  Converted {i}/{len(json_files)} activities...")

    print(f"\n✓ Conversion completed: {converted}/{len(json_files)} activities")

    # Create ZIP file
    print(f"\n📦 Creating ZIP file for COROS...")
    zip_path = Path(output_dir) / "nike_activities_for_coros.zip"

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for tcx_file in tcx_dir.glob("*.tcx"):
            zipf.write(tcx_file, tcx_file.name)

    print(f"✓ ZIP file created: {zip_path}")
    print(f"  Size: {zip_path.stat().st_size / 1024 / 1024:.2f} MB")

    return zip_path


def main():
    # Get token from .env
    token = os.getenv('NIKE_ACCESS_TOKEN')

    if not token:
        print("✗ Error: NIKE_ACCESS_TOKEN not found in .env file")
        print("  Make sure the .env file exists and contains:")
        print("  NIKE_ACCESS_TOKEN=your_token_here")
        sys.exit(1)

    output_dir = './output'

    print("🏃 Nike Run Club → COROS Exporter")
    print("=" * 50)

    # Create exporter
    exporter = NikeRunClubExporter(token)

    # Download activities
    activities = exporter.get_activities()

    if not activities:
        print("No activities found")
        sys.exit(1)

    # Save to JSON
    activities_dir = exporter.save_activities_json(activities, output_dir)

    # Convert to TCX and create ZIP
    zip_file = convert_to_tcx(activities_dir, output_dir)

    print("\n" + "=" * 50)
    print("✓ PROCESS COMPLETED!")
    print("=" * 50)
    print(f"\nFile ready for COROS:")
    print(f"  {zip_file}")
    print(f"\nNext steps:")
    print(f"1. Go to: https://www.coros.com/")
    print(f"2. Sign in to your COROS account")
    print(f"3. Upload the ZIP file ({zip_file.name})")
    print(f"4. COROS will import all your {len(activities)} runs from Nike Run Club")
    print(f"\n🎉 Done!")


if __name__ == '__main__':
    main()
