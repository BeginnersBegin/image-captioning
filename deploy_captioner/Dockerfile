FROM python:3.10-slim

WORKDIR /app

# CPU-only PyTorch keeps the image much smaller than the default CUDA build
RUN pip3 install --no-cache-dir torch==2.2.1 --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt requirements.txt
RUN pip3 install --no-cache-dir -r requirements.txt

# Download the BLIP model at build time so the app starts fast and needs no
# runtime download (the model ends up inside the image)
RUN python -c "from transformers import AutoProcessor, BlipForConditionalGeneration; \
AutoProcessor.from_pretrained('Salesforce/blip-image-captioning-base'); \
BlipForConditionalGeneration.from_pretrained('Salesforce/blip-image-captioning-base')"

COPY app.py app.py

EXPOSE 7860
CMD ["python", "-u", "app.py"]
