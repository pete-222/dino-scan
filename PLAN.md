# Dino Scan: initial plan

A funky, single-page web app. The user takes or uploads a photo of a dinosaur, the app guesses the species in the browser, and it shows a cartoon icon of the recognised dinosaur.

## Goals

- Runs entirely in the browser (HTML, CSS, JavaScript). No server and no uploads.
- Works on a phone: camera capture or file upload.
- Shows the top three guesses with confidence scores.
- Shows a flat cartoon SVG icon for the top guess.

## Scope for v1

- About five well-known species: T. rex, Stegosaurus, Triceratops, Velociraptor, Brachiosaurus.
- One flat cartoon SVG icon per species.
- A classifier trained on openly licensed dinosaur photos.

## Architecture

- **Front end:** `index.html`, `css/style.css`, `js/app.js`. No build step.
- **Classifier:** transfer learning in TensorFlow.js on a small pretrained image model (MobileNet). The trained model is exported as TF.js files and loaded by the page.
- **Training:** a separate `training/` folder with a script that reads `dataset/<species>/*.jpg` and writes `model/`.
- **Icons:** `icons/<species>.svg`, drawn by hand in flat cartoon style.

## Data

- One folder per species under `dataset/`, named after the species.
- Every image comes from an open licence (for example CC BY, CC BY-SA, or CC0). Each image's source URL, author, and licence are recorded in `dataset/SOURCES.csv`.
- Photos of models, toys, and museum reconstructions are allowed, but they are recorded in the sources file so the mix is visible.
- Keep a held-out split for evaluation. Report the confusion matrix.

## Milestones

1. **Repo setup.** This plan, a README, and a `.gitignore`.
2. **Dataset.** Collect images for five species, record their sources, and split them into train and validation sets.
3. **Icons.** Draw five flat cartoon SVGs.
4. **App shell.** Camera or upload, a result card with the top three guesses, and the icon display. Uses a placeholder classifier first.
5. **Classifier.** Train the MobileNet transfer-learning model, export it, and wire it into the app.
6. **Polish.** Funky styling, loading and error states, mobile layout, and a short credits section.

## Open questions

- Where the training photos come from. The sandbox currently blocks Wikimedia Commons and Kaggle, so this needs a decision (see chat).
- Which five species to use.
- Whether to add a "not a dinosaur" class, so that photos of other animals are rejected.

## Known limits

- Similar species, such as several theropods, will be confused. The top-three display mitigates this.
- Accuracy depends on the photo mix. Small datasets generalise poorly to new angles and lighting.
