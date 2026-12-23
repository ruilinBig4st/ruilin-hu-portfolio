import gc
import random
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score
from sklearn.preprocessing import label_binarize
from tensorflow.keras import layers, models, regularizers
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras.applications.resnet import (
    ResNet50,
    ResNet101,
    preprocess_input as resnet_preprocess,
)
from tensorflow.keras.applications.efficientnet import (
    EfficientNetB0,
    preprocess_input as efficientnet_preprocess,
)
from tensorflow.keras.applications.vgg16 import (
    VGG16,
    preprocess_input as vgg16_preprocess,
)
from tensorflow.keras.applications.densenet import (
    DenseNet201,
    preprocess_input as densenet_preprocess,
)
from tensorflow.keras.utils import to_categorical


# i. Data exploration and preprocessing

SEED = 42
random.seed(SEED)
np.random.seed(SEED)
tf.random.set_seed(SEED)

tf.get_logger().setLevel("ERROR")

DATA_DIR = Path("defungi")  # change to your dataset path if needed
class_names = ["C1", "C2", "C3", "C4", "C5"]
class_to_idx = {name: i for i, name in enumerate(class_names)}
IMG_SIZE = (224, 224)
NUM_CLASSES = 5
MAX_PER_CLASS = None  # set to 30 for a quick sanity check, None for final submission


def get_image_paths_by_class(data_dir, class_names, max_per_class=None):
    all_data = []
    for cls in class_names:
        cls_dir = data_dir / cls
        if not cls_dir.exists():
            raise FileNotFoundError(f"cannot find file: {cls_dir}")

        imgs = []
        for ext in ["*.jpg", "*.jpeg", "*.png", "*.bmp", "*.webp"]:
            imgs.extend(list(cls_dir.glob(ext)))

        random.shuffle(imgs)
        if max_per_class is not None:
            imgs = imgs[:max_per_class]

        for p in imgs:
            all_data.append((str(p), class_to_idx[cls]))
    return all_data


def split_by_class(data, train_ratio=0.75, val_ratio=0.15, test_ratio=0.10, seed=42):
    rng = random.Random(seed)
    train_data, val_data, test_data = [], [], []

    for cls_idx in range(NUM_CLASSES):
        cls_items = [x for x in data if x[1] == cls_idx]
        rng.shuffle(cls_items)

        n = len(cls_items)
        n_train = int(n * train_ratio)
        n_val = int(n * val_ratio)

        train_data.extend(cls_items[:n_train])
        val_data.extend(cls_items[n_train:n_train + n_val])
        test_data.extend(cls_items[n_train + n_val:])

        print(
            f"class {class_names[cls_idx]}: total={n}, "
            f"train={n_train}, val={n_val}, test={n - n_train - n_val}"
        )

    rng.shuffle(train_data)
    rng.shuffle(val_data)
    rng.shuffle(test_data)
    return train_data, val_data, test_data


def load_raw_dataset(data_list, img_size=IMG_SIZE):
    images, labels = [], []
    for path, label in data_list:
        img = tf.keras.utils.load_img(path, target_size=img_size)
        img = tf.keras.utils.img_to_array(img)
        images.append(img)
        labels.append(label)

    X = np.asarray(images, dtype=np.float32)
    y = to_categorical(np.asarray(labels), num_classes=NUM_CLASSES)
    return X, y


all_data = get_image_paths_by_class(DATA_DIR, class_names, max_per_class=MAX_PER_CLASS)
print("Total images:", len(all_data))

train_data, val_data, test_data = split_by_class(all_data)

X_train, y_train = load_raw_dataset(train_data)
X_val, y_val = load_raw_dataset(val_data)
X_test, y_test = load_raw_dataset(test_data)

print("Train:", X_train.shape, y_train.shape)
print("Val  :", X_val.shape, y_val.shape)
print("Test :", X_test.shape, y_test.shape)


# ii. Empirical regularization via data augmentation

# Applied only inside the training model graph.
data_augmentation = tf.keras.Sequential(
    [
        layers.RandomFlip("horizontal"),
        layers.RandomRotation(0.05),
        layers.RandomZoom(0.05),
        layers.RandomTranslation(0.05, 0.05),
        layers.RandomContrast(0.05),
        layers.RandomCrop(210, 210),
        layers.Resizing(224, 224),
    ],
    name="data_augmentation",
)


def get_preprocess_fn(model_name):
    if model_name in ("ResNet50", "ResNet101"):
        return resnet_preprocess
    if model_name == "EfficientNetB0":
        return efficientnet_preprocess
    if model_name == "VGG16":
        return vgg16_preprocess
    if model_name == "DenseNet201":
        return densenet_preprocess
    raise ValueError(f"Unknown model name: {model_name}")



# iii. Transfer learning model with L2, BN, Dropout, ReLU, Softmax, Adam

def build_model(model_name, input_shape=(224, 224, 3), num_classes=5):
    if model_name == "ResNet50":
        base_model = ResNet50(weights="imagenet", include_top=False, input_shape=input_shape)
    elif model_name == "ResNet101":
        base_model = ResNet101(weights="imagenet", include_top=False, input_shape=input_shape)
    elif model_name == "EfficientNetB0":
        base_model = EfficientNetB0(weights="imagenet", include_top=False, input_shape=input_shape)
    elif model_name == "VGG16":
        base_model = VGG16(weights="imagenet", include_top=False, input_shape=input_shape)
    elif model_name == "DenseNet201":
        base_model = DenseNet201(weights="imagenet", include_top=False, input_shape=input_shape)
    else:
        raise ValueError("Unknown model name")

    base_model.trainable = False
    preprocess_fn = get_preprocess_fn(model_name)

    inputs = layers.Input(shape=input_shape)
    x = data_augmentation(inputs)
    x = layers.Lambda(preprocess_fn, name=f"{model_name}_preprocess")(x)
    x = base_model(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)

    x = layers.Dense(
        128,
        kernel_regularizer=regularizers.l2(1e-4),
        use_bias=False,
    )(x)
    x = layers.BatchNormalization()(x)
    x = layers.Activation("relu")(x)
    x = layers.Dropout(0.2)(x)

    outputs = layers.Dense(num_classes, activation="softmax")(x)

    model = models.Model(inputs, outputs)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model



# iv. Train with early stopping and plot loss curves
# v. Compute precision, recall, F1, and AUC for train/val/test
model_names = ["ResNet50", "ResNet101", "EfficientNetB0", "VGG16", "DenseNet201"]

early_stopping = EarlyStopping(
    monitor="val_loss",
    patience=10,
    restore_best_weights=True,
)


def evaluate_model(model, X, y_true, set_name="Test"):
    y_pred_prob = model.predict(X, verbose=0)
    y_pred = np.argmax(y_pred_prob, axis=1)
    y_true_cls = np.argmax(y_true, axis=1)

    precision = precision_score(y_true_cls, y_pred, average="macro", zero_division=0)
    recall = recall_score(y_true_cls, y_pred, average="macro", zero_division=0)
    f1 = f1_score(y_true_cls, y_pred, average="macro", zero_division=0)

    y_true_bin = label_binarize(y_true_cls, classes=np.arange(NUM_CLASSES))
    try:
        auc = roc_auc_score(y_true_bin, y_pred_prob, average="macro", multi_class="ovr")
    except ValueError:
        auc = float("nan")

    print(f"\n{set_name} Metrics:")
    print(f"Precision: {precision:.4f}")
    print(f"Recall   : {recall:.4f}")
    print(f"F1-score : {f1:.4f}")
    print(f"AUC      : {auc:.4f}")

    return precision, recall, f1, auc


histories = {}
metrics_results = {}
summary_rows = []

for name in model_names:
    print(f"\n====== Training {name} ======")
    model = build_model(name)

    history = model.fit(
        X_train,
        y_train,
        validation_data=(X_val, y_val),
        epochs=100,
        batch_size=5,
        callbacks=[early_stopping],
        verbose=1,
    )

    histories[name] = history

    print(f"\n--- {name} Evaluation ---")
    train_metrics = evaluate_model(model, X_train, y_train, "Train")
    val_metrics = evaluate_model(model, X_val, y_val, "Validation")
    test_metrics = evaluate_model(model, X_test, y_test, "Test")

    metrics_results[name] = {
        "train": train_metrics,
        "val": val_metrics,
        "test": test_metrics,
    }

    summary_rows.append(
        {
            "Model": name,
            "Test Precision": test_metrics[0],
            "Test Recall": test_metrics[1],
            "Test F1": test_metrics[2],
            "Test AUC": test_metrics[3],
        }
    )

    tf.keras.backend.clear_session()
    del model
    gc.collect()


# Plot training and validation loss vs epochs
for name in model_names:
    history = histories[name]
    plt.figure(figsize=(8, 5))
    plt.plot(history.history["loss"], label="Training Loss")
    plt.plot(history.history["val_loss"], label="Validation Loss")
    plt.title(f"{name} Loss vs Epochs")
    plt.xlabel("Epochs")
    plt.ylabel("Loss")
    plt.legend()
    plt.grid(True)
    plt.show()


# Final summary table and best model
summary_df = pd.DataFrame(summary_rows).sort_values("Test F1", ascending=False)
print("\n===== Test-set Summary =====")
print(summary_df.to_string(index=False))

best_model = summary_df.iloc[0]["Model"]
print(f"\nBest model by Test F1: {best_model}")


