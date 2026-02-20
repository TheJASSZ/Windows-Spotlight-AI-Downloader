# Windows Spotlight AI Downloader

This project automatically extracts high-quality landscape wallpapers from the hidden Windows Spotlight cache and uses a fine-tuned Hugging Face BLIP model via PEFT to generate descriptive filenames for them.

## Features
- **Automatic Extraction**: Locates the deeply hidden Windows Spotlight asset folder.
- **Filtering**: Filters out small icons and ensures only landscape wallpapers (>= 1900x1080) are processed.
- **Local AI Captioning**: Uses a local PyTorch integration of `Salesforce/blip-image-captioning-base` with a custom PEFT adapter to analyze the image privately and generate a descriptive caption.
- **Deduplication**: Hashes the images to prevent saving the same Spotlight image multiple times.
- **Daily Scheduling**: Includes a batch script to easily register the script with Windows Task Scheduler to run daily.

## Prerequisites
- **Python 3.10+**
- **Git**
- A local fine-tuned PEFT adapter for BLIP (the default script assumes `C:\Users\vishn\PycharmProjects\InfoRetrieval\models\blip_finetuned`).

## Setup Instructions

1. **Clone the repository**:
   ```cmd
   git clone https://github.com/yourusername/spotlight-ai-downloader.git
   cd spotlight-ai-downloader
   ```

2. **Create a virtual environment**:
   ```cmd
   python -m venv venv
   ```

3. **Activate the environment and install dependencies**:
   ```cmd
   .\venv\Scripts\activate
   pip install torch torchvision torchaudio transformers pillow peft
   ```

4. **Configuration**:
   Open `spotlight.py` and ensure the `ADAPTER_PATH` points to the correct location of your fine-tuned PEFT model on your machine. You can also change `OUTPUT_DIR` if you want to save the images somewhere other than your `Pictures/Spotlight_Saved` folder.

## Usage

### Run Manually
You can run the script manually by double-clicking the `run_spotlight.bat` file. 
The first time it runs, it will download the base BLIP model from Hugging Face (~1GB). Subsequent runs will be entirely offline.
Images will be saved to your `Pictures\Spotlight_Saved` folder.

### Setup Daily Automation
To have Windows automatically check for and caption new Spotlight images every day at 12:00 PM:
1. Right-click on `setup_task.bat`
2. Select **Run as administrator**
3. Verify the success message in the command prompt.

## How it Works
Windows stores its lock screen images without file extensions in `%LocalAppData%\Packages\Microsoft.Windows.ContentDeliveryManager_cw5n1h2txyewy\LocalState\Assets`. This script copies them, identifies true images, runs inference on the CPU/GPU to get a caption, sanitizes the caption to be a valid Windows filename, appends a short hash, and saves it as a `.jpg`.
