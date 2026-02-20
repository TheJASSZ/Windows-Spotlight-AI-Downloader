import os
import shutil
import hashlib
import re
from pathlib import Path
from PIL import Image
import torch
from transformers import BlipProcessor, BlipForConditionalGeneration
from peft import PeftModel

# Configuration
LOCAL_APP_DATA = os.getenv("LOCALAPPDATA")
SPOTLIGHT_DIR = Path(LOCAL_APP_DATA) / "Packages" / "Microsoft.Windows.ContentDeliveryManager_cw5n1h2txyewy" / "LocalState" / "Assets"
USER_PROFILE = os.getenv("USERPROFILE")
OUTPUT_DIR = Path(USER_PROFILE) / "Pictures" / "Spotlight_Saved"
MIN_FILE_SIZE_KB = 150

# Model Paths
BASE_MODEL_NAME = "Salesforce/blip-image-captioning-base"
ADAPTER_PATH = r"C:\Users\vishn\PycharmProjects\InfoRetrieval\models\blip_finetuned"

def get_image_hash(filepath):
    """Returns SHA256 hash of a file."""
    hasher = hashlib.sha256()
    with open(filepath, 'rb') as f:
        buf = f.read()
        hasher.update(buf)
    return hasher.hexdigest()

def init_model():
    print("Loading base processor and model...")
    processor = BlipProcessor.from_pretrained(BASE_MODEL_NAME)
    base_model = BlipForConditionalGeneration.from_pretrained(BASE_MODEL_NAME)
    
    print(f"Loading PEFT adapter from {ADAPTER_PATH}...")
    model = PeftModel.from_pretrained(base_model, ADAPTER_PATH)
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Using device: {device}")
    model.to(device)
    model.eval()
    return processor, model, device

def generate_caption(image_path, processor, model, device):
    try:
        raw_image = Image.open(image_path).convert('RGB')
    except Exception as e:
        print(f"Failed to open {image_path}: {e}")
        return None
        
    inputs = processor(raw_image, return_tensors="pt").to(device)
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=50)
    caption = processor.decode(out[0], skip_special_tokens=True)
    return caption

def sanitize_filename(filename):
    """Removes invalid characters from Windows filenames."""
    filename = re.sub(r'[\\/*?:"<>|]', "", filename)
    return filename.strip()

def process_spotlight_images():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    if not SPOTLIGHT_DIR.exists():
        print(f"Spotlight directory not found at {SPOTLIGHT_DIR}")
        return

    # Keep track of existing hashes
    existing_hashes = set()
    for existing_file in OUTPUT_DIR.glob("*.jpg"):
        existing_hashes.add(get_image_hash(existing_file))

    print(f"Found {len(existing_hashes)} existing images in output directory.")

    valid_images = []
    
    # 1. Filter files
    print("Scanning Spotlight directory...")
    for file_path in SPOTLIGHT_DIR.iterdir():
        if file_path.is_file():
            size_kb = file_path.stat().st_size / 1024
            if size_kb >= MIN_FILE_SIZE_KB:
                try:
                    with Image.open(file_path) as img:
                        # Check if landscape resolution (e.g. 1920x1080)
                        if img.width > img.height and img.width >= 1900:
                            img_hash = get_image_hash(file_path)
                            if img_hash not in existing_hashes:
                                valid_images.append((file_path, img_hash))
                except Exception:
                    pass # Not an image or corrupted

    if not valid_images:
        print("No new wallpaper-sized images found in Spotlight folder.")
        return

    print(f"Found {len(valid_images)} new wallpaper(s) to process.")

    # 2. Extract and caption
    processor, model, device = init_model()
    
    for file_path, img_hash in valid_images:
        print(f"Processing new image: {file_path.name[:8]}...")
        caption = generate_caption(file_path, processor, model, device)
        if caption:
            safe_caption = sanitize_filename(caption)
            # Add early characters of hash to ensure uniqueness
            new_filename = f"{safe_caption}_{img_hash[:8]}.jpg"
            new_filepath = OUTPUT_DIR / new_filename
            
            shutil.copy2(file_path, new_filepath)
            print(f"Saved -> {new_filename}")
            existing_hashes.add(img_hash)

if __name__ == "__main__":
    print("Starting Windows Spotlight Downloader...")
    process_spotlight_images()
    print("Done!")
