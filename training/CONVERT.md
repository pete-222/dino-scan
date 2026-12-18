# Converting the model to TensorFlow.js

This turns `model/dino_classifier.keras` into `model/tfjs/`, the layers-format
model the app loads with `tf.loadLayersModel`. Run it whenever the Keras model
is retrained.

The route below is the one that works. The SavedModel route in HANDOFF.md
(`--input_format=tf_saved_model`) fails inside the converter, and a `.keras`
file can't be passed to the converter directly, so the steps go through a
Keras 2 `.h5` copy.

## 1. Set up a Python environment outside the repo

Keep the environment outside the repo. Putting it inside can leave a locked
`.venv` folder that is hard to delete.

Windows (PowerShell):

    py -3.12 -m venv %USERPROFILE%\.venvs\dino-tfjs
    $py = "$env:USERPROFILE\.venvs\dino-tfjs\Scripts\python.exe"
    & $py -m pip install tensorflow tf-keras tensorflow-hub six "packaging<24" importlib_resources "setuptools<81" jax jaxlib flax pandas wurlitzer
    & $py -m pip install --no-deps tensorflowjs==4.22.0 tensorflow-decision-forests

Why the odd install:
- `tensorflowjs` 4.22.0 pins `tensorflow-decision-forests`, which pins TensorFlow 2.15.
  That conflicts with the current TensorFlow, so pip can't resolve it. Both packages
  are installed with `--no-deps` instead, and their other requirements are listed above.
- The converter imports `tensorflow_decision_forests` at startup even though
  SavedModel and Keras conversion don't use it. `convert_tfjs.py` registers a
  placeholder module for it, so the broken native library is never loaded.
- The converter also imports `jax`, `setuptools` (for `pkg_resources`) and `pandas`
  at startup.

If a pip install fails with a path-too-long error on Windows, turn on Windows
long paths or install from a shorter folder.

## 2. Build an inference-only Keras 2 copy

Run steps 2 and 3 with the Python from step 1 (activate the environment, or use
`$py` in PowerShell).

    python training/make_inference_k2.py model/dino_classifier.keras %TEMP%/inference_k2.h5

This script:
- drops the training-only augmentation layers (random flip, rotation, zoom);
- replaces MobileNetV2's `preprocess_input` with an equivalent `Rescaling(1/127.5, offset=-1)`,
  so the app keeps passing raw 0-255 pixels;
- copies the trained weights and checks the outputs against the original model.
  It prints the largest difference; expect about 1e-6.

It uses the Keras 2 API (`tf_keras`) because the TensorFlow.js converter and
loader reject the Keras 3 topology. A first attempt that kept Keras 3 loaded
in the browser but failed with `Corrupted configuration, expected array for nodeData`.

The `.h5` file is an intermediate. The command above writes it to the temp
folder, so it stays out of the repo.

## 3. Convert to TensorFlow.js

    python training/convert_tfjs.py --input_format=keras %TEMP%/inference_k2.h5 model/tfjs

This replaces `model/tfjs/` and writes `model.json` plus weight shards.
The weight shards are binary; check them in only with the matching `model.json`.

## 4. Check the model loads

`training/check_model.html` loads the converted model in a browser and runs one
prediction on random pixels. Serve the repo root and open the page:

    python -m http.server 8000
    # then open http://localhost:8000/training/check_model.html

It needs internet access for the TensorFlow.js CDN. A passing run shows
`RESULT=OK`, five probabilities that sum to 1.

Headless check with Edge (Windows), from the repo root with the server running:

    "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless=new --disable-gpu --no-sandbox --virtual-time-budget=90000 --dump-dom http://localhost:8000/training/check_model.html

Look for `RESULT=OK` in the output. If you see `ERROR ...` instead, the message
names the problem.

## Known problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| `converter` fails in `_freeze_saved_model_v1` (`Identity is not in graph`) | SavedModel route | Use steps 2-3 |
| `No module named 'tensorflow_decision_forests'` / `inference.so not found` | Converter import chain | Install with `--no-deps` and use the stub in `convert_tfjs.py` |
| `module 'numpy' has no attribute 'object'` | `tensorflowjs` 3.18 with NumPy 2 | Use tensorflowjs 4.22.0 |
| `An InputLayer should be passed either a batchInputShape or an inputShape` | Keras 3 topology | Use step 2 |
| `Corrupted configuration, expected array for nodeData` | Keras 3 `.h5` connection format | Use step 2 (Keras 2) |
| `failed to lookup keras version from the file` | `.h5` has no Keras version tag | Harmless; ignore the warning |
