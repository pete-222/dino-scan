"""Rebuild dataset/ from a Roboflow multiclass export so no source image spans splits.

Usage: python3 -I training/regroup_dataset.py <unzipped-export-dir> dataset/
The export needs train/, valid/, test/ folders each with _classes.csv."""
import csv, os, random, re, shutil, sys
from collections import defaultdict
raw, dst = sys.argv[1], sys.argv[2]
URL = "https://universe.roboflow.com/gryffindor/dinosaurs-multi-label-image-classification"
items = []  # (fname, label, group)
for split in ["train", "valid", "test"]:
    rows = list(csv.reader(open(os.path.join(raw, split, "_classes.csv"))))
    header = [h.strip() for h in rows[0][1:]]
    for row in rows[1:]:
        fname = row[0].strip()
        flags = [int(v.strip()) for v in row[1:]]
        label = header[flags.index(1)]
        group = re.sub(r"_png\.rf\..*$", "", fname)
        items.append((split, fname, label, group))
# every group must have a single class
groups = defaultdict(set)
for s, f, l, g in items:
    groups[(l, g)].add(s)
by_label = defaultdict(list)
for (l, g) in groups:
    by_label[l].append(g)
random.seed(7)
assign = {}
for label, gs in by_label.items():
    random.shuffle(gs)
    n = len(gs)
    n_val = max(1, round(n * 0.2)); n_test = max(1, round(n * 0.15))
    for i, g in enumerate(gs):
        assign[(label, g)] = "test" if i < n_test else ("valid" if i < n_test + n_val else "train")
# wipe and rebuild
if os.path.exists(dst):
    for s in ["train", "valid", "test"]:
        shutil.rmtree(os.path.join(dst, s), ignore_errors=True)
os.makedirs(dst, exist_ok=True)
out = []
for s, f, l, g in items:
    sp = assign[(l, g)]
    od = os.path.join(dst, sp, l); os.makedirs(od, exist_ok=True)
    shutil.copy2(os.path.join(raw, s, f), os.path.join(od, f))
    out.append((f"{sp}/{l}/{f}", l, sp, g, URL, "CC BY 4.0", "Provided by a Roboflow user (Universe project gryffindor/dinosaurs-multi-label-image-classification v1)"))
with open(os.path.join(dst, "SOURCES.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["file", "class", "split", "source_group", "source_url", "licence", "credit"])
    w.writerows(out)
print("groups per class:", {k: len(v) for k, v in by_label.items()})
for sp in ["train", "valid", "test"]:
    print(sp, {l: sum(1 for r in out if r[2] == sp and r[1] == l) for l in by_label})
