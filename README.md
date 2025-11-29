# Nike to COROS Exporter 🏃‍♂️

> **Seamlessly migrate all your running history from Nike Run Club to COROS**

A Python tool that downloads all your Nike Run Club activities with complete GPS data and converts them to TCX format for easy import into COROS watches and platform.

## ✨ Features

- ✅ Downloads **ALL** your activities from Nike Run Club
- ✅ Includes complete GPS data (latitude, longitude, elevation)
- ✅ Converts to **TCX format** (COROS compatible)
- ✅ Packages into a ready-to-upload ZIP file
- ✅ Preserves metrics: distance, calories, pace, etc.

## 🚀 Quick Start

### 1. Setup

Clone this repository and set up the environment:

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/nike-to-coros.git
cd nike-to-coros

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# venv\Scripts\activate   # On Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Get your Nike Access Token

1. Open https://www.nike.com/member/profile in your browser
2. Sign in to your Nike account
3. Open DevTools (F12 or Cmd+Option+I on Mac)
4. Go to the **Network** tab
5. Check **"Preserve log"**
6. Reload the page (F5)
7. Look for any request to `api.nike.com`
8. Click on the request → **Headers** → **Request Headers**
9. Copy the value of **Authorization** (everything after `Bearer `)

![How to get Nike token](images/get_token_screenshot.png)

### 3. Configure the Token

Create a `.env` file and paste your token:

```bash
NIKE_ACCESS_TOKEN=your_token_here
```

### 4. Run the Exporter

```bash
python export_nike_to_coros.py
```

The script will:
1. 📥 Download all your activities from Nike
2. 🔄 Convert them to TCX format
3. 📦 Create a ZIP file: `output/nike_activities_for_coros.zip`

### 5. Import to COROS

1. Go to https://www.coros.com/
2. Sign in to your account
3. Navigate to the import/upload section
4. Upload the `nike_activities_for_coros.zip` file
5. ✅ Done! All your runs will be in COROS

## 📁 Project Structure

```
nike-to-coros/
├── .env                          # Your Nike token (DO NOT commit)
├── .gitignore                    # Git ignore file
├── export_nike_to_coros.py       # Main script
├── nike_to_tcx.py                # JSON → TCX converter
├── test_token.py                 # Connection test
├── requirements.txt              # Python dependencies
├── README.md                     # This file
├── GET_TOKEN.md                  # Detailed token instructions
├── venv/                         # Virtual environment
└── output/
    ├── nike_activities/          # Downloaded JSON files
    ├── tcx_activities/           # TCX files
    └── nike_activities_for_coros.zip  # 📦 Final file
```

## 🔧 Data Format

**From Nike (JSON)** → **To COROS (TCX)**

Includes:
- 🗺️ GPS data (latitude, longitude)
- ⛰️ Elevation
- 📏 Distance
- ⏱️ Time/Duration
- 🔥 Calories
- 👟 Steps
- 📊 Average pace

## ⚠️ Important Notes

- Nike access tokens **expire** after a few hours
- If you get a 401 error, obtain a new token
- The `.env` file is in `.gitignore` (won't be committed to git)
- COROS only accepts **TCX** or **FIT** formats (NOT GPX for activities)

## 🔍 Testing Your Token

Before running the full export, you can test if your token works:

```bash
python test_token.py
```

This will verify the connection and show your first activity.

## 🆘 Alternatives

If this script doesn't work for you:

### Option 1: Web Tool
- **[nexporter](https://nexporter.bullrox.net/en)** - Export from browser

### Option 2: Mobile Apps
- **RunGap (iOS)** - $3.99
- **SyncMyTracks (Android)** - Premium

## 🛠️ Troubleshooting

### "401 Unauthorized" Error
Your token has expired. Get a new one following step 2.

### "No activities found"
- Verify your token is correct in the `.env` file
- Make sure you have activities in Nike Run Club
- Check that the activities are of type "run" or "jogging"

### ZIP file too large for COROS
If COROS rejects the ZIP file:
1. Unzip the file: `unzip output/nike_activities_for_coros.zip -d tcx_files`
2. Upload TCX files in smaller batches (10-20 at a time)

## 📚 References

- [Nike Run Club API (unofficial)](https://github.com/yasoob/nrc-exporter)
- [COROS Import Help](https://support.coros.com/hc/en-us/articles/360040256971-Importing-Activity-Data-from-Non-COROS-Devices-to-COROS-Account)
- [TCX Format Specification](https://www8.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd)

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests

## 📝 License

MIT License - Feel free to use this for any purpose

## ⚡ Credits

This project uses the unofficial Nike Run Club API to retrieve your activity data. Nike does not provide an official public API, so this may stop working if Nike changes their systems.

---

**Note**: This is an independent project and is not affiliated with, endorsed by, or connected to Nike, Inc. or COROS in any way.
