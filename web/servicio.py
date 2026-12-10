import io
import os
from functools import lru_cache
from pathlib import Path

# Los .h5 de Teachable Machine necesitan Keras 2 (tf_keras): se activa antes de cargar TensorFlow
os.environ.setdefault("TF_USE_LEGACY_KERAS", "1")

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

RUTA_MODELO = Path(__file__).resolve().parent / "modelo"
TAMANO = (224, 224)


def leer_etiquetas(ruta):
    etiquetas = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea:
            continue
        # Formato de Teachable Machine: "0 Nombre de la clase"
        partes = linea.split(" ", 1)
        etiquetas.append(partes[1] if len(partes) == 2 and partes[0].isdigit() else linea)
    return etiquetas


@lru_cache(maxsize=1)
def cargar():
    """Carga el modelo una sola vez y lo reutiliza en las siguientes peticiones."""
    import tensorflow as tf

    modelo = tf.keras.models.load_model(RUTA_MODELO / "keras_model.h5", compile=False)
    etiquetas = leer_etiquetas(RUTA_MODELO / "labels.txt")
    return modelo, etiquetas


def clasificar(contenido):
    """Recibe los bytes de una imagen y devuelve la clase, la confianza y las probabilidades."""
    try:
        imagen = Image.open(io.BytesIO(contenido)).convert("RGB")
    except (UnidentifiedImageError, OSError):
        raise ValueError("El archivo no es una imagen válida.")

    # Mismo preprocesamiento que el código de ejemplo de Teachable Machine
    imagen = ImageOps.fit(imagen, TAMANO, Image.Resampling.LANCZOS)
    datos = (np.asarray(imagen, dtype=np.float32) / 127.5) - 1

    modelo, etiquetas = cargar()
    probs = modelo.predict(datos[np.newaxis, ...], verbose=0)[0]
    mejor = int(np.argmax(probs))
    return {
        "clase": etiquetas[mejor],
        "confianza": round(float(probs[mejor]), 4),
        "probabilidades": {e: round(float(p), 4) for e, p in zip(etiquetas, probs)},
    }