"""Step 1: Caption a single image with BLIP.

Usage:  python3 image_cap.py my_photo.jpg
"""
import sys

from PIL import Image
from transformers import AutoProcessor, BlipForConditionalGeneration

# Load the pretrained processor and model
processor = AutoProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")

# Load your image: pass the file name on the command line, or edit the default here
img_path = sys.argv[1] if len(sys.argv) > 1 else "YOUR IMAGE NAME.jpeg"
try:
    image = Image.open(img_path).convert("RGB")
except FileNotFoundError:
    sys.exit(f"Image not found: {img_path!r}. Upload an image and run: python3 image_cap.py <image file>")

# You do not need a question for image captioning
text = "the image of"
inputs = processor(images=image, text=text, return_tensors="pt")

# Generate a caption for the image
outputs = model.generate(**inputs, max_length=50)

# Decode the generated tokens to text and print it
caption = processor.decode(outputs[0], skip_special_tokens=True)
print(caption)
