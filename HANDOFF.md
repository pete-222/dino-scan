# Handoff: Dino Scan

Read PLAN.md for the overall plan. This file covers where things stand and what to do next.

## Done (committed)
- App: `index.html`, `css/style.css`, `js/app.js`. Loads a TF.js model from `model/tfjs/model.json`.
- Icons: five flat cartoon SVGs in `icons/`. Not yet checked when rendered in a browser.
- Training: `training/train.py` (MobileNetV2 transfer learning) and `training/regroup_dataset.py`.
- Model: `model/dino_classifier.keras` and `model/saved_model/`. Classes in order: ankylosaurus, brontosaurus, pterodactyl, trex, triceratops. Test accuracy 100% on 30 images, a small sample.

## Next steps
1. Done: `model/tfjs/` is converted and loads in the browser. The steps and known failures are in `training/CONVERT.md`. Don't use the SavedModel command from older notes; it fails. Don't change the classes.
2. Done: the model loads, a real photo scan of one test image per species gives the correct species for all five, and the result card and top-three list render at phone width. The scan check used the sample test images (kept out of the repo) and headless Edge. The app loads TF.js from a CDN, so internet access is needed.
3. Done: all five icons render in headless Edge and none look broken. The T. rex is the weakest (small arms), but it's recognisable.
4. Commit and push to `main`.

## Rules
- `dataset/` is gitignored and must stay out of git. The images are CC BY 4.0 from Roboflow Universe. Don't re-host them or script downloads. Terms: https://roboflow.com/terms
- To rebuild the dataset, download the export manually from https://universe.roboflow.com/gryffindor/dinosaurs-multi-label-image-classification/dataset/1, unzip it, then run `python3 -I training/regroup_dataset.py <unzipped-folder> dataset/`.
- To retrain: `python3 -I training/train.py dataset/ model/`.
