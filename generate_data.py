import os
import random
from datetime import datetime, timedelta
from PIL import Image, ImageDraw, ImageFont
from faker import Faker

# Initialize Faker with South African locale for realistic names
fake = Faker('en_GB')  # en_ZA is available but sometimes limited, en_GB is close enough for names

# Configuration
OUTPUT_DIR = "dataset/raw_ids"
NUM_IMAGES = 50  # Start small, increase to 500 later
FONT_PATH = "arial.ttf" # You might need to change this path depending on your OS (see notes below)

# Ensure output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)

def luhn_checksum(id_str_without_checksum):
    """Calculates the Luhn checksum digit for a valid SA ID."""
    total = 0
    reverse_digits = id_str_without_checksum[::-1]
    for i, digit in enumerate(reverse_digits):
        n = int(digit)
        if i % 2 == 0:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return (10 - (total % 10)) % 10

def generate_sa_id(dob_date, gender_male=True):
    """
    Generates a valid 13-digit SA ID number.
    Format: YYMMDD SSSS C A Z
    YYMMDD: Date of birth
    SSSS: Gender (0000-4999 Female, 5000-9999 Male)
    C: Citizen (0 SA, 1 Other) - We'll use 0
    A: 8 (Until Z is implemented generally)
    Z: Checksum
    """
    yymmdd = dob_date.strftime("%y%m%d")
    
    if gender_male:
        gender_seq = random.randint(5000, 9999)
    else:
        gender_seq = random.randint(0000, 4999)
        
    base_id = f"{yymmdd}{gender_seq:04d}08"
    checksum = luhn_checksum(base_id)
    return f"{base_id}{checksum}"

def create_synthetic_card(index):
    # 1. Create a blank canvas (simulating a Smart ID background)
    # Dimensions roughly match credit card ratio (85.6mm x 53.98mm) -> ~856x540 pixels
    width, height = 856, 540
    # Background color: Light grey/greenish to simulate ID card plastic
    background_color = (230, 240, 230) 
    image = Image.new('RGB', (width, height), color=background_color)
    draw = ImageDraw.Draw(image)

    # 2. Generate Random Personal Data
    gender_male = random.choice([True, False])
    first_name = fake.first_name_male() if gender_male else fake.first_name_female()
    surname = fake.last_name()
    
    # Random DOB between 1970 and 2005
    start_date = datetime(1970, 1, 1)
    end_date = datetime(2005, 12, 31)
    random_days = random.randint(0, (end_date - start_date).days)
    dob = start_date + timedelta(days=random_days)
    
    id_number = generate_sa_id(dob, gender_male)
    dob_str = dob.strftime("%Y-%m-%d")

    # 3. Load Font
    # Try to load a standard font. 
    try:
        # Size 30 for labels, 40 for data
        label_font = ImageFont.truetype(FONT_PATH, 25)
        data_font = ImageFont.truetype(FONT_PATH, 40)
        header_font = ImageFont.truetype(FONT_PATH, 50)
    except IOError:
        print(f"Warning: Could not load {FONT_PATH}. Using default font (will look ugly).")
        label_font = ImageFont.load_default()
        data_font = ImageFont.load_default()
        header_font = ImageFont.load_default()

    # 4. Draw Layout & Text
    # This layout crudely mimics the position of text on a card
    
    # Header
    draw.text((30, 30), "SOUTH AFRICA", fill=(0, 100, 0), font=header_font)
    draw.text((30, 80), "IDENTITY CARD", fill=(0, 0, 0), font=label_font)

    # Surname
    draw.text((30, 150), "Surname", fill=(100, 100, 100), font=label_font)
    draw.text((30, 180), surname.upper(), fill=(0, 0, 0), font=data_font)

    # Names
    draw.text((30, 240), "Names", fill=(100, 100, 100), font=label_font)
    draw.text((30, 270), first_name.upper(), fill=(0, 0, 0), font=data_font)

    # Sex
    draw.text((30, 330), "Sex", fill=(100, 100, 100), font=label_font)
    sex_str = "M" if gender_male else "F"
    draw.text((30, 360), sex_str, fill=(0, 0, 0), font=data_font)

    # DOB
    draw.text((200, 330), "Date of Birth", fill=(100, 100, 100), font=label_font)
    draw.text((200, 360), dob_str, fill=(0, 0, 0), font=data_font)

    # ID Number
    draw.text((30, 420), "Identity Number", fill=(100, 100, 100), font=label_font)
    draw.text((30, 450), id_number, fill=(0, 0, 0), font=data_font)

    # 5. Save Image
    filename = f"{OUTPUT_DIR}/fake_id_{index}_{id_number}.jpg"
    image.save(filename)
    if index % 10 == 0:
        print(f"Generated {index} images...")

# Run the generator
print("Starting Data Generation...")
for i in range(NUM_IMAGES):
    create_synthetic_card(i)
print(f"Done! Check the '{OUTPUT_DIR}' folder.")