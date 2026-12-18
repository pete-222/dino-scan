"""Train the dino-scan classifier: MobileNetV2 transfer learning.

Usage: python3 -I training/train.py dataset/ model/
Expects dataset/{train,valid,test}/<class>/*.jpg
Writes model/dino_classifier.keras and model/labels.json
"""
import json
import os
import sys

import numpy as np
import tensorflow as tf

DATA, OUT = sys.argv[1], sys.argv[2]
IMG = 224
BATCH = 16
os.makedirs(OUT, exist_ok=True)

def load(split, shuffle):
    return tf.keras.utils.image_dataset_from_directory(
        os.path.join(DATA, split),
        image_size=(IMG, IMG),
        batch_size=BATCH,
        shuffle=shuffle,
        seed=42,
    )

train_ds = load("train", True)
valid_ds = load("valid", False)
test_ds = load("test", False)
class_names = train_ds.class_names
print("classes:", class_names)

augment = tf.keras.Sequential([
    tf.keras.layers.RandomFlip("horizontal"),
    tf.keras.layers.RandomRotation(0.08),
    tf.keras.layers.RandomZoom(0.15),
])

base = tf.keras.applications.MobileNetV2(
    input_shape=(IMG, IMG, 3), include_top=False, weights="imagenet")
base.trainable = False

inputs = tf.keras.Input(shape=(IMG, IMG, 3))
x = augment(inputs)
x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
x = base(x, training=False)
x = tf.keras.layers.GlobalAveragePooling2D()(x)
x = tf.keras.layers.Dropout(0.3)(x)
outputs = tf.keras.layers.Dense(len(class_names), activation="softmax")(x)
model = tf.keras.Model(inputs, outputs)

model.compile(optimizer=tf.keras.optimizers.Adam(1e-3),
              loss="sparse_categorical_crossentropy",
              metrics=["accuracy"])
cb = [tf.keras.callbacks.EarlyStopping(patience=4, restore_best_weights=True,
                                       monitor="val_accuracy")]
print("== stage 1: head only ==")
model.fit(train_ds, validation_data=valid_ds, epochs=15, callbacks=cb, verbose=2)

# Stage 2: unfreeze the top of the base for light fine-tuning.
base.trainable = True
for layer in base.layers[:-30]:
    layer.trainable = False
model.compile(optimizer=tf.keras.optimizers.Adam(1e-5),
              loss="sparse_categorical_crossentropy",
              metrics=["accuracy"])
print("== stage 2: fine-tune top layers ==")
model.fit(train_ds, validation_data=valid_ds, epochs=5, callbacks=cb, verbose=2)

loss, acc = model.evaluate(test_ds, verbose=0)
print(f"TEST accuracy: {acc:.3f} (loss {loss:.3f}) on {sum(1 for _ in test_ds.unbatch())} images")

y_true, y_pred = [], []
for imgs, labels in test_ds:
    preds = model.predict(imgs, verbose=0).argmax(axis=1)
    y_true += labels.numpy().tolist()
    y_pred += preds.tolist()
n = len(class_names)
cm = np.zeros((n, n), dtype=int)
for t, p in zip(y_true, y_pred):
    cm[t, p] += 1
print("confusion matrix (rows=true, cols=pred):")
print("labels:", class_names)
print(cm)

model.save(os.path.join(OUT, "dino_classifier.keras"))
with open(os.path.join(OUT, "labels.json"), "w") as f:
    json.dump(class_names, f)
print("saved to", OUT)
