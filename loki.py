import cv2
import easyocr
import re
from pathlib import Path

# ================= CONFIG =================
IMAGE_DIR = "/home/edward-manela-jr/Downloads/mumbwa 2018"
DRY_RUN = False
STATION = "MUMBWA-MOZ304"
OBS_TIME = "06"

ALLOWED_EXTS = {".jpg", ".jpeg", ".png", ".tif", ".tiff"}
# ==========================================


def extract_year_month(image_path):

    img = cv2.imread(str(image_path))
    
    # Initialize EasyOCR reader
    reader = easyocr.Reader(['en'])
    
    # Use EasyOCR to find CARD FOUR region
    results = reader.readtext(img)
    
    card_four_region = None
    for (bbox, text, confidence) in results:
        if "CARD" in text.upper():
            # check nearby text for FOUR
            for (bbox2, text2, conf2) in results:
                if "FOUR" in text2.upper():
                    # Calculate region around CARD FOUR
                    x1, y1 = bbox[0]
                    x2, y2 = bbox[2]
                    
                    # Expand region to include whole table
                    card_four_region = (
                        max(0, x1 - 10),
                        max(0, y1 - 10),
                        x2 + 800,   # widen right more
                        y2 + 300    # extend downward more
                    )
                    print(f"✅ Found CARD FOUR at ({x1}, {y1})")
                    break
            if card_four_region:
                break
    
    if not card_four_region:
        print("❌ CARD FOUR not found")
        return None, None
    
    x1, y1, x2, y2 = card_four_region
    
    # Crop the table region
    table_img = img[y1:y2, x1:x2]
    
    # Save debug crop
    debug_path = f"debug_table_{image_path.stem}.jpg"
    cv2.imwrite(debug_path, table_img)
    print(f"🔍 Saved table crop: {debug_path}")
    
    # Extract text from the table region using EasyOCR
    table_results = reader.readtext(table_img)
    
    print(f"\nOCR TABLE TEXT:")
    for (bbox, text, confidence) in table_results:
        if confidence > 0.5:  # Only show confident results
            print(f"{text} (conf: {confidence:.2f})")
    
    # Combine all text for number extraction
    full_text = " ".join([text for (bbox, text, confidence) in table_results if confidence > 0.5])
    
    # Find punch row numbers
    numbers = re.findall(r"\d+", full_text)
    
    print(f"All numbers found: {numbers}")
    
    # Look for pattern: ... year month (year and month are last two numbers)
    # But we need to find reasonable year/month pairs
    for i in range(len(numbers)-1):
        year = numbers[i]
        month = numbers[i+1]
        
        try:
            year_num = int(year)
            month_num = int(month)
            
            # Handle 2-digit years (convert to 4-digit)
            if len(year) == 2 and year_num >= 0 and year_num <= 99:
                year_num = 2000 + year_num
                year = str(year_num)
            
            # Validate year (2000-2030) and month (1-12)
            if 2000 <= year_num <= 2030 and 1 <= month_num <= 12:
                print(f"✅ Extracted: Year={year}, Month={month}")
                return year, month
        except ValueError:
            continue
    
    # Look for actual month values from punch row data
    # The punch row typically comes after "41" and contains the actual month
    punch_row_numbers = []
    found_41 = False
    
    for num_str in numbers:
        if num_str == "41":
            found_41 = True
        elif found_41:
            # Numbers after "41" are likely the punch row data
            punch_row_numbers.append(num_str)
    
    print(f"Punch row numbers after 41: {punch_row_numbers}")
    
    # Look for month in punch row data
    for month_str in punch_row_numbers:
        if len(month_str) == 2:  # Two-digit months like 07, 08, etc.
            try:
                month_num = int(month_str)
                if 1 <= month_num <= 12:
                    print(f"✅ Extracted: Year=2018, Month={month_str}")
                    return "2018", month_str
            except ValueError:
                continue
        elif len(month_str) == 1:  # Single digit months like 6, 2, etc.
            try:
                month_num = int(month_str)
                if 1 <= month_num <= 12:
                    # Pad with leading zero
                    month_str = f"0{month_str}"
                    print(f"✅ Extracted: Year=2018, Month={month_str}")
                    return "2018", month_str
            except ValueError:
                continue
    
    # Fallback: Look for two-digit months anywhere
    for month_str in numbers:
        if len(month_str) == 2:  # Two-digit months like 07, 08, etc.
            try:
                month_num = int(month_str)
                if 1 <= month_num <= 12:
                    print(f"✅ Extracted: Year=2018, Month={month_str}")
                    return "2018", month_str
            except ValueError:
                continue
    
    print("❌ Could not extract valid year/month from table")
    return None, None


def rename_image(file):

    year, month = extract_year_month(file)

    if not year or not month:
        print(f"⚠ Skipped: {file.name}")
        return

    new_name = f"{STATION}-{year}{month}01{OBS_TIME}{file.suffix}"
    new_path = file.parent / new_name

    if DRY_RUN:
        print(f"[DRY RUN] {file.name} → {new_name}")
    else:
        file.rename(new_path)
        print(f"✅ Renamed → {new_name}")


def process_all():

    folder = Path(IMAGE_DIR)

    files = [
        f for f in folder.iterdir()
        if f.suffix.lower() in ALLOWED_EXTS
    ]

    print(f"🔍 Found {len(files)} images")

    for file in files:
        rename_image(file)

    print("\n✅ DONE")


process_all()