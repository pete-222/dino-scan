# Handoff: Dino Scan

Read PLAN.md for the overall plan. This file covers where things stand and what to do next.

## Done (committed)
- App: `index.html`, `css/style.css`, `js/app.js`. Loads a TF.js model from `model/tfjs/model.json`.
- Icons: five flat cartoon SVGs in `icons/`. Not yet checked when rendered in a browser.
- Training: `training/train.py` (MobileNetV2 transfer learning) and `training/regroup_dataset.py`.
- Model: `model/dino_classifier.keras` and `model/saved_model/`. Classes in order: ankylosaurus, brontosaurus, pterodactyl, trex, triceratops. Test accuracy 100% on 30 images, a small sample.

## Next steps
1. Convert the SavedModel to TF.js:
   `pip install tensorflowjs`
   `tensorflowjs_converter --input_format=tf_saved_model model/saved_model model/tfjs`
   If a layer fails, likely the augmentation layers, export an inference-only model without them. Don't change the classes.
2. Serve locally (`python3 -m http.server 8000`), open http://localhost:8000, and check that the model loads, a photo scans, and the result card and top-three list render. The app loads TF.js from a CDN, so internet access is needed.
3. Check each icon rendered and fix any that look broken.
4. Commit and push to `main`.

## Rules
- `dataset/` is gitignored and must stay out of git. The images are CC BY 4.0 from Roboflow Universe. Don't re-host them or script downloads. Terms: https://roboflow.com/terms
- To rebuild the dataset, download the export manually from https://universe.roboflow.com/gryffindor/dinosaurs-multi-label-image-classification/dataset/1, unzip it, then run `python3 -I training/regroup_dataset.py <unzipped-folder> dataset/`.
- To retrain: `python3 -I training/train.py dataset/ model/`.
