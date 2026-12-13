"""Space de Hugging Face: separa la batería de una canción con HT-Demucs (CPU).

La web "Drum Kit Extractor" lo llama por la API de Gradio (endpoint /separar).
"""
import os
import tempfile
from pathlib import Path

import gradio as gr
from demucs.api import Separator, save_audio

MAX_MB = 80  # tamaño máximo del archivo subido

# htdemucs: 4 stems en una sola pasada. Se carga una vez al iniciar el Space.
sep = Separator(model="htdemucs", device="cpu", shifts=1, overlap=0.25, progress=False)


def separar(archivo, progress=gr.Progress()):
    if archivo is None:
        raise gr.Error("Subí un archivo de audio.")
    ruta = archivo if isinstance(archivo, str) else archivo.name
    if os.path.getsize(ruta) > MAX_MB * 1024 * 1024:
        raise gr.Error(f"El archivo supera {MAX_MB} MB.")

    largo_tramo = int(sep.model.segment * sep.samplerate)

    def avance(d):
        if d.get("state") == "end":
            try:
                frac = (d["segment_offset"] + largo_tramo) / max(1, d["audio_length"])
                progress(min(0.98, 0.05 + 0.93 * frac), desc="Separando la batería")
            except Exception:
                pass

    sep.update_parameter(callback=avance)
    progress(0.02, desc="Leyendo el audio")
    _, stems = sep.separate_audio_file(Path(ruta))

    salida = os.path.join(tempfile.mkdtemp(), "drums.wav")
    save_audio(stems["drums"], salida, samplerate=sep.samplerate, bits_per_sample=24)
    return salida


demo = gr.Interface(
    fn=separar,
    inputs=gr.File(label="Canción", file_types=["audio"]),
    outputs=gr.File(label="Batería (WAV 24 bits)"),
    api_name="separar",
    title="Drum Kit Separator",
    description="Separa la batería de una canción con HT-Demucs. Pensado para usarse desde la web Drum Kit Extractor.",
    flagging_mode="never",
)
demo.queue(default_concurrency_limit=1, max_size=8)

if __name__ == "__main__":
    demo.launch()
