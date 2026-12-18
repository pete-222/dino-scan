// Dino Scan: classify a dinosaur photo in the browser with TensorFlow.js.
const MODEL_URL = "model/tfjs/model.json";
const IMG_SIZE = 224;

// Class order must match model/labels.json (alphabetical folder order from training).
const SPECIES = {
  ankylosaurus: { name: "Ankylosaurus", icon: "icons/ankylosaurus.svg" },
  brontosaurus: { name: "Brontosaurus", icon: "icons/brontosaurus.svg" },
  pterodactyl:  { name: "Pterosaur (close enough!)", icon: "icons/pterosaur.svg" },
  trex:         { name: "T. rex", icon: "icons/trex.svg" },
  triceratops:  { name: "Triceratops", icon: "icons/triceratops.svg" },
};
const LABELS = ["ankylosaurus", "brontosaurus", "pterodactyl", "trex", "triceratops"];

const $ = (id) => document.getElementById(id);
const fileInput = $("fileInput");
const preview = $("preview");
const dropText = $("dropText");
const scanBtn = $("scanBtn");
const statusEl = $("status");
const result = $("result");

let model = null;
let imageEl = null;

function setStatus(msg) { statusEl.textContent = msg; }

async function loadModel() {
  try {
    setStatus("Waking up the dino brain…");
    model = await tf.loadLayersModel(MODEL_URL);
    setStatus("");
    if (imageEl) scanBtn.disabled = false;
  } catch (err) {
    console.error(err);
    setStatus("Couldn't load the model yet. Check the model folder is in place.");
  }
}

fileInput.addEventListener("change", () => {
  const file = fileInput.files[0];
  if (!file) return;
  const url = URL.createObjectURL(file);
  const img = new Image();
  img.onload = () => {
    imageEl = img;
    preview.src = url;
    preview.hidden = false;
    dropText.hidden = true;
    result.hidden = true;
    scanBtn.disabled = !model;
    setStatus(model ? "" : "Model still loading…");
  };
  img.src = url;
});

scanBtn.addEventListener("click", async () => {
  if (!model || !imageEl) return;
  scanBtn.disabled = true;
  setStatus("Sniffing out the species…");
  try {
    const probs = tf.tidy(() => {
      const input = tf.browser.fromPixels(imageEl)
        .resizeBilinear([IMG_SIZE, IMG_SIZE])
        .toFloat()
        .expandDims(0);
      return model.predict(input).dataSync();
    });
    showResult(Array.from(probs));
    setStatus("");
  } catch (err) {
    console.error(err);
    setStatus("Something went wrong scanning that photo. Try another one.");
  } finally {
    scanBtn.disabled = false;
  }
});

function showResult(probs) {
  const ranked = LABELS
    .map((label, i) => ({ label, p: probs[i] }))
    .sort((a, b) => b.p - a.p);
  const top = ranked[0];
  const info = SPECIES[top.label];

  $("resultIcon").src = info.icon;
  $("resultIcon").alt = info.name;
  $("resultName").textContent = info.name;
  $("resultConfidence").textContent = `${Math.round(top.p * 100)}% sure`;

  $("topList").innerHTML = ranked.slice(0, 3).map((r) =>
    `<li><span>${SPECIES[r.label].name}</span><span>${(r.p * 100).toFixed(1)}%</span></li>`
  ).join("");

  result.hidden = false;
  result.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

loadModel();
