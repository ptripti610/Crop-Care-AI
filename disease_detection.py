import json
from functools import lru_cache

import numpy as np
import onnxruntime as ort
from huggingface_hub import hf_hub_download
from PIL import Image


MODEL_REPO = "onnx-community/mobilenet_v2_1.0_224-plant-disease-identification-ONNX"


@lru_cache(maxsize=1)
def load_model():

    model_path = hf_hub_download(
        repo_id=MODEL_REPO,
        filename="onnx/model.onnx"
    )

    config_path = hf_hub_download(
        repo_id=MODEL_REPO,
        filename="config.json"
    )

    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    raw_labels = config["id2label"]

    labels = [
        raw_labels.get(str(i), raw_labels.get(i))
        for i in range(len(raw_labels))
    ]

    session = ort.InferenceSession(
        model_path,
        providers=["CPUExecutionProvider"]
    )

    return session, labels


def preprocess_image(image):

    image = image.convert("RGB")

    width, height = image.size
    scale = 256 / min(width, height)

    new_width = round(width * scale)
    new_height = round(height * scale)

    image = image.resize(
        (new_width, new_height),
        Image.Resampling.BILINEAR
    )

    left = (new_width - 224) // 2
    top = (new_height - 224) // 2

    image = image.crop(
        (left, top, left + 224, top + 224)
    )

    array = np.asarray(image, dtype=np.float32) / 255.0
    array = (array - 0.5) / 0.5

    array = np.transpose(array, (2, 0, 1))

    return np.expand_dims(array, axis=0).astype(np.float32)


def parse_disease_label(label):

    label = label.strip()

    # Handle healthy plant labels
    if label.lower().startswith("healthy "):

        crop = label[8:].strip()

        if crop.lower().endswith(" plant"):
            crop = crop[:-6].strip()

        return crop, "Healthy"

    # Handle labels containing "with"
    if " with " in label:

        crop, disease = label.split(" with ", 1)

        return crop.strip(), disease.strip()

    # Handle labels containing ___
    if "___" in label:

        crop, disease = label.split("___", 1)

        return (
            crop.replace("_", " ").strip(),
            disease.replace("_", " ").strip()
        )

    return label, "Unknown"


def inspect_leaf(uploaded_image):

    try:

        session, labels = load_model()

        image = Image.open(uploaded_image)

        input_data = preprocess_image(image)

        input_name = session.get_inputs()[0].name
        output_name = session.get_outputs()[0].name

        output = session.run(
            [output_name],
            {input_name: input_data}
        )[0][0]

        # Convert model output into probabilities
        scores = output.astype(np.float64)

        scores = np.exp(scores - np.max(scores))
        scores = scores / np.sum(scores)

        # Get best prediction
        best_index = int(np.argmax(scores))

        confidence = float(scores[best_index])

        predicted_label = labels[best_index]

        if predicted_label is None:
            raise ValueError("Model class label is missing.")

        crop, disease = parse_disease_label(predicted_label)

        # Get top 3 predictions
        top_indices = np.argsort(scores)[::-1][:3]

        top_predictions = []

        for i in top_indices:

            label = labels[int(i)]

            if label is None:
                continue

            pred_crop, pred_disease = parse_disease_label(label)

            top_predictions.append({
                "crop": pred_crop,
                "disease": pred_disease,
                "label": label,
                "confidence": float(scores[int(i)])
            })

        # Return final prediction
        return {
            "crop": crop,
            "disease": disease,
            "confidence": confidence,
            "top_predictions": top_predictions,
            "healthy": "healthy" in disease.lower(),
            "success": True
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }
