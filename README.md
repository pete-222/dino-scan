# Dino Scan

A funky in-browser dinosaur scanner. Take or choose a photo of a dinosaur and
the app guesses the species, shows its top three guesses with confidence
scores, and pops up a cartoon icon of the winner.

Everything runs in the browser with TensorFlow.js. Photos never leave your device.

**Live site:** https://pete-222.github.io/dino-scan/

## Features

- Choose a photo from your device, or use the in-app camera (live viewfinder, back camera preferred on phones).
- Result card with the cartoon icon, the species, a confidence figure and the top three guesses.
- Progress feedback while it works: a spinner and changing messages while the model loads and while a scan runs.
- Plain HTML, CSS and JavaScript. No build step and no server code.

Species: Ankylosaurus, Brontosaurus, Pterosaur (the model class is called
`pterodactyl`; a pterosaur isn't a dinosaur, so the app calls it "close enough!"),
T. rex and Triceratops.

## Run it locally

    python -m http.server 8000

Then open http://localhost:8000. The page loads TensorFlow.js from a CDN, so it
needs an internet connection. The camera only works on HTTPS or `localhost`.

## How it works

The classifier is MobileNetV2 transfer learning, trained in Keras
(`training/train.py`) and converted to the TensorFlow.js layers format in
`model/tfjs/`, which `js/app.js` loads with `tf.loadLayersModel`. The model
takes raw 0-255 pixels at 224x224; preprocessing is part of the model.

### Accuracy and limits

Measured on the project's own splits (no source picture appears in more than
one split; see `training/regroup_dataset.py`):

| Split | Correct |
| --- | --- |
| Test (held out, 6 per species) | 30 / 30 |
| Validation (also used to stop training early) | 39 / 40 |
| Training | 128 / 128 |

Treat that with care:
- The dataset is small (about 200 images from one Roboflow project), so 30 test images is a small sample.
- Only that dataset has been tried. Photos of toys, museum models or your own camera haven't been tested, and may do worse.
- The model always picks one of the five species and can be very confident when it is wrong. There is no "not a dinosaur" option.

## Project layout

| Path | What it is |
| --- | --- |
| `index.html`, `css/style.css`, `js/app.js` | The app |
| `icons/` | Five species icons and `favicon.svg` |
| `model/tfjs/` | The model the app loads |
| `model/dino_classifier.keras`, `model/labels.json` | The trained Keras model and its class order |
| `model/saved_model/` | A SavedModel export of the trained model. The app doesn't use it |
| `training/` | Training, dataset regrouping and TF.js conversion (see below) |
| `tools/gen_icons.py` | Generates the five species icons |
| `PLAN.md` | The original plan |
| `HANDOFF.md` | Current state, what's left, and the project rules |

## Common tasks

**Retrain** (the dataset isn't in the repo; see the licence note in `HANDOFF.md`):

    python3 -I training/regroup_dataset.py <unzipped-roboflow-export> dataset/
    python3 -I training/train.py dataset/ model/

**Convert the model to TensorFlow.js** after retraining: follow
[training/CONVERT.md](training/CONVERT.md). The obvious SavedModel command
fails; that guide has the route that works and a list of known errors.

**Regenerate the icons:**

    python tools/gen_icons.py

This rewrites the five species icons from the shape data in the script.
`icons/favicon.svg` is hand-written and isn't produced by it.

**Deploy:** the site is static. GitHub Pages serves it from the `main` branch,
root folder (repo Settings, Pages, "Deploy from a branch"). Pushing to `main`
updates the live site within a couple of minutes.

## Credits

Training photos are from the Roboflow Universe project
[Dinosaurs Multi Label Image Classification](https://universe.roboflow.com/gryffindor/dinosaurs-multi-label-image-classification)
(CC BY 4.0), provided by a Roboflow user. The dataset isn't re-hosted here.
