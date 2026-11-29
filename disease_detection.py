"""Safe placeholder for future crop disease model integration."""
def inspect_leaf(uploaded_image):
    if uploaded_image is None:
        return "Please upload a leaf image."
    return ("Image uploaded successfully, but disease classification is not active. "
            "A trained model, its class labels and validation testing must be added "
            "before this application can provide a disease prediction.")
