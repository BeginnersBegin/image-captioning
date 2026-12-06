"""Bonus: caption every image in a local folder and save to captions.txt.

Usage:  python3 local_images_captioner.py /path/to/images [--blip2]

Default model is BLIP base (~1 GB, runs in the Cloud IDE).
--blip2 uses Salesforce/blip2-opt-2.7b: better captions, but ~10 GB download
and lots of RAM, so run it on your own PC only.
"""
import glob
import os
import sys

from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith("--")]
image_dir = args[0] if args else "."
use_blip2 = "--blip2" in sys.argv

if use_blip2:
    from transformers import Blip2ForConditionalGeneration, Blip2Processor
    processor = Blip2Processor.from_pretrained("Salesforce/blip2-opt-2.7b")
    model = Blip2ForConditionalGeneration.from_pretrained("Salesforce/blip2-opt-2.7b")
else:
    from transformers import AutoProcessor, BlipForConditionalGeneration
    processor = AutoProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
    model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")

image_exts = ["jpg", "jpeg", "png", "JPG", "JPEG", "PNG"]
paths = sorted({p for ext in image_exts for p in glob.glob(os.path.join(image_dir, f"*.{ext}"))})
if not paths:
    sys.exit(f"No .jpg/.jpeg/.png images found in {os.path.abspath(image_dir)}")

with open("captions.txt", "w", encoding="utf-8") as caption_file:
    for img_path in paths:
        raw_image = Image.open(img_path).convert("RGB")
        inputs = processor(raw_image, return_tensors="pt")
        out = model.generate(**inputs, max_new_tokens=50)
        caption = processor.decode(out[0], skip_special_tokens=True).strip()
        caption_file.write(f"{os.path.basename(img_path)}: {caption}\n")
        print(f"{os.path.basename(img_path)}: {caption}")

print(f"Done: {len(paths)} captions written to captions.txt")
