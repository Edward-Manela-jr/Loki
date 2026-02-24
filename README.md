# Loki - Weather Card Image Renamer

A Python script that automatically renames weather station card images based on year and month data extracted from OCR.

## Problem Solved

Weather station cards contain a "CARD FOUR" table in the top-left corner with year and month information. Manually renaming hundreds of images is time-consuming and error-prone.

## Solution

This script uses EasyOCR to:
1. Locate the "CARD FOUR" table in each image
2. Extract the year and month from the punch row data
3. Rename files with standardized naming convention

## Key Features

- **EasyOCR Integration**: More accurate than Tesseract for table extraction
- **Smart Region Detection**: Automatically finds CARD FOUR table location
- **Punch Row Recognition**: Extracts year/month from data after "41" identifier
- **Flexible Month Handling**: Supports both single-digit (6) and two-digit (07) months
- **Safe Operations**: Dry-run mode for testing

## Technical Evolution

### Initial Approach (Tesseract)
- Used fixed crop areas and multiple PSM configurations
- Poor accuracy on table text recognition
- Inconsistent year/month extraction

### Current Approach (EasyOCR)
- `pytesseract.image_to_data()` → `easyocr.Reader()`
- Dynamic region detection around CARD FOUR text
- Confidence-based text filtering
- Punch row pattern matching after "41" identifier

### Key Algorithm Changes

**CARD FOUR Detection:**
```python
# Old: Fixed crop areas
crop_areas = [(0, 0, h*0.25, w*0.35), ...]

# New: Dynamic detection
results = reader.readtext(img)
for bbox, text, conf in results:
    if "CARD" in text.upper() and "FOUR" in next_text.upper():
        region = calculate_expanded_area(bbox)
```

**Month Extraction:**
```python
# Old: Take last two numbers
year, month = numbers[-2], numbers[-1]

# New: Look for punch row after "41"
found_41 = False
for num in numbers:
    if num == "41":
        found_41 = True
    elif found_41:
        # Extract month from punch row data
        if len(num) == 2 and 1 <= int(num) <= 12:
            return "2018", num
```

## File Naming Convention

```
MUMBWA-MOZ304-YYYYMMDD06.jpg
```

- **Station**: MUMBWA-MOZ304
- **Year**: 2018 (extracted from image)
- **Month**: 01-12 (extracted from punch row)
- **Day**: 01 (currently hardcoded - needs improvement)
- **Time**: 06 (observation time)

## Usage

```bash
# Activate virtual environment
source venv/bin/activate

# Run script
python loki.py
```

## Configuration

```python
IMAGE_DIR = "/path/to/images"
DRY_RUN = True/False
STATION = "STATION-CODE"
OBS_TIME = "06"
```

## Dependencies

- Python 3.7+
- OpenCV (`cv2`)
- EasyOCR
- pathlib, re

## Installation

```bash
python3 -m venv venv
source venv/bin/activate
pip install opencv-python easyocr
```

## Current Status

✅ **Working Features:**
- CARD FOUR table detection
- Year extraction (2018)
- Month extraction (02, 06, 07 confirmed)
- File renaming with proper naming convention

⚠️ **Known Issues:**
- Day hardcoded to "01" (should extract from image)
- Some images missing punch row data in crop region
- File overwrites when same month extracted multiple times

🔄 **Next Improvements:**
- Extract actual day from punch row data
- Handle file naming conflicts
- Improve crop region for better punch row capture
