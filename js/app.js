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

const spinner = $("spinner");
const SCAN_MESSAGES = [
  "Sniffing out the species…",
  "Counting the teeth…",
  "Measuring the claws…",
  "Checking the footprints…",
  "Almost there…",
];
let busyTimer = null;

function setStatus(msg) { statusEl.textContent = msg; }

// Show a spinner and cycle through messages while work is in progress.
// Turning it off leaves the status text alone, so callers can set a result or error.
function setBusy(on, messages = []) {
  clearInterval(busyTimer);
  document.body.classList.toggle("busy", on);
  spinner.hidden = !on;
  if (!on) return;
  let i = 0;
  setStatus(messages[0] || "");
  if (messages.length > 1) {
    busyTimer = setInterval(() => setStatus(messages[++i % messages.length]), 1600);
  }
}

// Give the browser a chance to paint the spinner before heavy work blocks the page.
function nextPaint() {
  return new Promise((resolve) => {
    requestAnimationFrame(() => setTimeout(resolve, 0));
    setTimeout(resolve, 150); // fallback: animation frames pause in hidden tabs
  });
}

// Run one blank prediction so the first real scan isn't the slow one.
async function warmUp(m) {
  try {
    const x = tf.zeros([1, IMG_SIZE, IMG_SIZE, 3]);
    const y = m.predict(x);
    await y.data();
    x.dispose();
    y.dispose();
  } catch (err) {
    console.warn("Warm-up failed", err);
  }
}

async function loadModel() {
  setBusy(true, ["Waking up the dino brain…"]);
  try {
    const loaded = await tf.loadLayersModel(MODEL_URL);
    await warmUp(loaded);
    model = loaded;
    setStatus("");
    if (imageEl) scanBtn.disabled = false;
  } catch (err) {
    console.error(err);
    setStatus("Couldn't load the model yet. Check the model folder is in place.");
  } finally {
    setBusy(false);
  }
}

// Show a chosen or captured photo (given as an object URL) ready to scan.
let currentUrl = null;
function setPhoto(url) {
  const img = new Image();
  img.onload = () => {
    imageEl = img;
    preview.src = url;
    preview.hidden = false;
    dropText.hidden = true;
    result.hidden = true;
    scanBtn.disabled = !model;
    setStatus(model ? "" : "Model still loading…");
    if (currentUrl && currentUrl !== url) URL.revokeObjectURL(currentUrl);
    currentUrl = url;
  };
  img.src = url;
}

fileInput.addEventListener("change", () => {
  const file = fileInput.files[0];
  if (!file) return;
  setPhoto(URL.createObjectURL(file));
});

// In-app camera: live viewfinder, then grab a frame as the photo.
const cameraPanel = $("cameraPanel");
const pickPanel = $("pickPanel");
const cameraVideo = $("cameraVideo");
const cameraBtn = $("cameraBtn");
let stream = null;

function closeCamera() {
  if (stream) stream.getTracks().forEach((t) => t.stop());
  stream = null;
  cameraVideo.srcObject = null;
  cameraPanel.hidden = true;
  pickPanel.hidden = false;
}

async function openCamera() {
  setStatus("Starting the camera…");
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: { ideal: "environment" } },
      audio: false,
    });
    cameraVideo.srcObject = stream;
    pickPanel.hidden = true;
    cameraPanel.hidden = false;
    await cameraVideo.play().catch(() => {});
    setStatus("");
  } catch (err) {
    console.error(err);
    closeCamera();
    setStatus(err && err.name === "NotAllowedError"
      ? "Camera permission was blocked. Allow it in your browser, or choose a photo instead."
      : "Couldn't start the camera. Choose a photo instead.");
  }
}

if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
  cameraBtn.hidden = false;
  cameraBtn.addEventListener("click", openCamera);
}

$("cancelCamBtn").addEventListener("click", closeCamera);

$("snapBtn").addEventListener("click", () => {
  const w = cameraVideo.videoWidth;
  const h = cameraVideo.videoHeight;
  if (!w || !h) { setStatus("The camera isn't ready yet. Try again in a moment."); return; }
  const canvas = document.createElement("canvas");
  canvas.width = w;
  canvas.height = h;
  canvas.getContext("2d").drawImage(cameraVideo, 0, 0, w, h);
  canvas.toBlob((blob) => {
    closeCamera();
    if (!blob) { setStatus("Couldn't capture that photo. Try again."); return; }
    setPhoto(URL.createObjectURL(blob));
  }, "image/jpeg", 0.92);
});

// Release the camera if the page is hidden or closed.
document.addEventListener("visibilitychange", () => { if (document.hidden && stream) closeCamera(); });
window.addEventListener("pagehide", closeCamera);

async function classify(img) {
  const input = tf.tidy(() => tf.browser.fromPixels(img)
    .resizeBilinear([IMG_SIZE, IMG_SIZE])
    .toFloat()
    .expandDims(0));
  try {
    const out = model.predict(input);
    const probs = await out.data();
    out.dispose();
    return Array.from(probs);
  } finally {
    input.dispose();
  }
}

let scanning = false;
scanBtn.addEventListener("click", async () => {
  if (!model || !imageEl || scanning) return;
  scanning = true;
  scanBtn.disabled = true;
  result.hidden = true;
  setBusy(true, SCAN_MESSAGES);
  try {
    await nextPaint();
    showResult(await classify(imageEl));
    setStatus("");
  } catch (err) {
    console.error(err);
    setStatus("Something went wrong scanning that photo. Try another one.");
  } finally {
    setBusy(false);
    scanning = false;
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
