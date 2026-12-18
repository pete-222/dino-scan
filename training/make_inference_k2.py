# Rebuild the inference-only model with tf_keras (Keras 2 format), which the
# TensorFlow.js converter and loader expect. Weights are copied from the
# trained Keras 3 model, and outputs are checked against it.
import sys, os, numpy as np
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
import keras as keras3
import tf_keras as k2

SRC, DST = sys.argv[1], sys.argv[2]
orig = keras3.models.load_model(SRC)
base_orig = orig.get_layer("mobilenetv2_1.00_224")
head_orig = orig.layers[-1]

inp = k2.Input(shape=(224, 224, 3))
x = k2.layers.Rescaling(1/127.5, offset=-1.0)(inp)
base = k2.applications.MobileNetV2(input_shape=(224, 224, 3), include_top=False, weights=None)
base.set_weights(base_orig.get_weights())
x = base(x, training=False)
x = k2.layers.GlobalAveragePooling2D()(x)
out = k2.layers.Dense(head_orig.units, activation="softmax")(x)
new = k2.Model(inp, out)
new.layers[-1].set_weights(head_orig.get_weights())
new.save(DST, save_format="h5")

rng = np.random.default_rng(0)
xs = rng.uniform(0, 255, size=(4, 224, 224, 3)).astype("float32")
a = orig.predict(xs, verbose=0)
b = new.predict(xs, verbose=0)
print("max abs diff:", float(np.abs(a - b).max()))
