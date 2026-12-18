# Dino Scan: initial plan

A funky, single-page web app. The user takes or uploads a photo of a dinosaur, the app guesses the species in the browser, and it shows a cartoon icon of the recognised dinosaur.

## Goals

- Runs entirely in the browser (HTML, CSS, JavaScript). No server and no uploads.
- Works on a phone: camera capture or file upload.
- Shows the top three guesses with confidence scores.
- Shows a flat cartoon SVG icon for the top guess.

## Scope for v1

- Five classes, matching the Roboflow dataset: T. rex, Triceratops, Brontosaurus, Ankylosaurus, and Pterosaur. The pterosaur is a flying reptile rather than a dinosaur; it's kept as a close-enough class.
- One flat cartoon SVG icon per class.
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

### Candidate sources

Licences were checked from search results and must be re-verified per file before use.

| Source | Content | Licence | Notes |
| --- | --- | --- | --- |
| Roboflow Universe: "Dinosaurs Multi Label Image Classification" (gryffindor) | Labelled photos: ankylosaurus, brontosaurus, pterodactyl, trex | CC BY 4.0 | Pre-split train/valid/test (about 70/20/10). Small (about 200 images). |
| Roboflow Universe: "Dinosaur classification" (dinosaur-classification) | Classes: Brachiosaurus, Pteranodon, Triceratops, Tyrannosaurus | CC BY 4.0 | No images or trained model published on the page (0 images, 0 model versions). See investigation below. |
| Wikimedia Commons | Broad mix of dinosaur photos, skeletons and illustrations | Mostly CC BY, CC BY-SA, GFDL or public domain; check each file | Blocked from the sandbox. Attribution required. |
| Flickr Commons | Museum and library photos tagged "dinosaur" (e.g. Library of Congress) | Not confirmed; check each item | Blocked or unverified from the sandbox. |
| Hugging Face `bigdata-pw/Dinosaurs` | Dinosaur drawings with metadata | ODC-By | Illustrations rather than photos; useful only as a reference. |
| Zenodo, University of Utah illustrations | Traced skeleton illustrations (Stegosaurus and others) | CC BY-NC 4.0 | Non-commercial only; illustrations, not photos. Avoid for training. |
| PhyloPic | Silhouettes and illustrations | Mixed CC and public domain | Useful for icon reference, not photo training. |

### Roboflow "Dinosaur classification" check

- No trained model is published on the project page: 0 model versions, 0 dataset versions and 0 images.
- Its hosted API is a general detection model that takes the class names as text prompts. It was not trained on this dataset.
- The page is inconsistent: it is labelled as classification but describes a detection API, and its heading names three dinosaurs while the class list has four.
- Conclusion: it does not provide a trained recogniser for us to use. It is at most a labelling reference.

## Milestones

1. **Repo setup.** This plan, a README, and a `.gitignore`.
2. **Dataset.** Collect images for five species, record their sources, and split them into train and validation sets.
3. **Icons.** Draw five flat cartoon SVGs.
4. **App shell.** Camera or upload, a result card with the top three guesses, and the icon display. Uses a placeholder classifier first.
5. **Classifier.** Train the MobileNet transfer-learning model, export it, and wire it into the app.
6. **Polish.** Funky styling, loading and error states, mobile layout, and a short credits section.

## Open questions

- Where the training photos come from. The sandbox blocks Wikimedia Commons and Kaggle, so the Roboflow CC BY 4.0 sets or user-supplied photos are the realistic options (see candidate sources).
- Whether to add a "not a dinosaur" class, so that photos of other animals are rejected.
- Dataset zip: waiting for the Roboflow download to be uploaded so it can be unpacked into `dataset/`.

## Known limits

- Similar species, such as several theropods, will be confused. The top-three display mitigates this.
- Accuracy depends on the photo mix. Small datasets generalise poorly to new angles and lighting.
