# AI Image Captioning (BLIP + Gradio) and Deployment on IBM Code Engine

Give meaningful names to photos with AI. Salesforce's **BLIP** model looks at an
image and writes a caption. The project wraps it in a Gradio web app, uses it to
caption every image on a web page, and shows how to deploy a Gradio app to
**IBM Code Engine** with a public URL.

| File | What it does |
|---|---|
| `image_cap.py` | Captions one image: `python3 image_cap.py photo.jpg` |
| `hello.py` | Gradio warm-up ("Hello Bob!") |
| `image_captioning_app.py` | Web app: upload an image and get a caption (port 7860) |
| `automate_url_captioner.py` | Captions every image on a web page and writes `captions.txt` |
| `local_images_captioner.py` | Bonus: captions every image in a folder (`--blip2` for the large model) |
| `myapp/` | Code Engine lab: `demo.py`, `requirements.txt`, `Dockerfile` |
| `deploy_captioner/` | Extra: deploys the captioning app itself to Code Engine |

## 1. Set up

```bash
pip3 install virtualenv
virtualenv my_env
source my_env/bin/activate            # Windows Git Bash: source my_env/Scripts/activate
pip install -r requirements.txt
```
The first run of any BLIP script downloads the model (about 1 GB).

## 2. Run the lab steps

```bash
python3 image_cap.py my_photo.jpg               # prints a caption
python3 hello.py                                # http://127.0.0.1:7860, Ctrl+C to stop
python3 image_captioning_app.py                 # http://127.0.0.1:7860
python3 automate_url_captioner.py               # captions images on en.wikipedia.org/wiki/IBM
python3 automate_url_captioner.py https://example.com/page   # any other page
python3 local_images_captioner.py ./photos      # every jpg/png in ./photos
```
In the IBM Cloud IDE, open the apps with **Skills Network Toolbox → Launch Application → port 7860**.

## 3. Deploy to IBM Code Engine (lab: "Deploy your app with Code Engine")

Test locally first:
```bash
cd myapp
pip3 install -r requirements.txt
python3 demo.py                 # Ctrl+C when done
```

In the Cloud IDE, click **Create Code Engine project** and wait 3–5 minutes.
Then open the **Code Engine CLI** and, from inside `myapp/`, run:

```bash
ibmcloud ce build create --name build-local-dockerfile1 \
  --build-type local --size large \
  --image us.icr.io/${SN_ICR_NAMESPACE}/myapp1 \
  --registry-secret icr-secret

ibmcloud ce buildrun submit --name buildrun-local-dockerfile1 \
  --build build-local-dockerfile1 --source .

ibmcloud ce buildrun get -n buildrun-local-dockerfile1     # repeat until Succeeded

ibmcloud ce application create --name demo1 \
  --image us.icr.io/${SN_ICR_NAMESPACE}/myapp1 \
  --registry-secret icr-secret --es 2G \
  --port 7860 --minscale 1

ibmcloud ce app get --name demo1 --output url              # your public URL
```

### Extra: deploy the image-captioning app

From inside `deploy_captioner/`, the steps are the same with new names. The
image already contains the BLIP model, so give it more memory:

```bash
ibmcloud ce build create --name build-captioner \
  --build-type local --size large \
  --image us.icr.io/${SN_ICR_NAMESPACE}/captioner \
  --registry-secret icr-secret

ibmcloud ce buildrun submit --name buildrun-captioner --build build-captioner --source .
ibmcloud ce buildrun get -n buildrun-captioner             # wait for Succeeded

ibmcloud ce application create --name captioner \
  --image us.icr.io/${SN_ICR_NAMESPACE}/captioner \
  --registry-secret icr-secret --es 2G \
  --cpu 1 --memory 4G --port 7860 --minscale 1

ibmcloud ce app get --name captioner --output url
```

## Notes

- **NumPy:** `numpy<2` is pinned on purpose. torch 2.2.x was built against
  NumPy 1.x and fails with errors like *"A module that was compiled using
  NumPy 1.x cannot be run in NumPy 2"*.
- **Port:** the apps listen on `0.0.0.0:7860`. That's needed for the Cloud IDE
  launcher and for containers, and it still opens at `http://127.0.0.1:7860` locally.
- **Relative image links:** `automate_url_captioner.py` resolves them with
  `urljoin`, so it works on any website, not only Wikipedia.
- **Blank uploads:** `image_captioning_app.py` returns a message instead of
  crashing when Submit is pressed with no image.

## Credits

Built while completing the IBM Skills Network guided projects
*"Give Meaningful Names to Your Photos with AI"* and *"Deploy your app with
Code Engine"* (Sina Nazeri).
