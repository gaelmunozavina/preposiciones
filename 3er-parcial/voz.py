from __future__ import annotations

import os
import tempfile
import threading
import wave
from typing import Callable

try:
    import speech_recognition as sr
except ImportError:
    sr = None

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

try:
    import sounddevice as sd
    import numpy as np
except ImportError:
    sd = None
    np = None


class InterfazVoz:
    """Maneja reconocimiento de voz (micrófono -> texto) y síntesis de voz (texto -> audio)."""

    def __init__(self, idioma: str = "es-MX", sample_rate: int = 16000) -> None:
        self.idioma = idioma
        self.sample_rate = sample_rate
        self.recognizer = sr.Recognizer() if sr else None
        self._tts_lock = threading.Lock()

    def _tiene_pyaudio(self) -> bool:
        if sr is None:
            return False
        try:
            with sr.Microphone():
                return True
        except Exception:
            return False

    def _grabar_wav_temporal(
        self,
        segundos: float = 4.5,
        on_estado: Callable[[str], None] | None = None,
    ) -> str:
        """Graba audio desde el micrófono usando sounddevice y guarda un WAV temporal."""
        if sd is None or np is None:
            raise RuntimeError(
                "Instala 'sounddevice' y 'numpy' para capturar audio sin pyaudio: "
                "python -m pip install sounddevice numpy"
            )

        if on_estado:
            on_estado(f"Grabando ({segundos:.0f}s)... habla ahora.")

        audio_data = sd.rec(
            int(segundos * self.sample_rate),
            samplerate=self.sample_rate,
            channels=1,
            dtype="int16",
        )
        sd.wait()

        fd, ruta_wav = tempfile.mkstemp(suffix=".wav")
        os.close(fd)

        with wave.open(ruta_wav, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)  # int16 = 2 bytes
            wf.setframerate(self.sample_rate)
            wf.writeframes(audio_data.tobytes())

        return ruta_wav

    def hablar(
        self,
        texto: str,
        en_hilo: bool = True,
        on_error: Callable[[str], None] | None = None,
    ) -> None:
        """Lee un texto en voz alta sin bloquear la interfaz gráfica."""
        limpio = " ".join(texto.strip().split())
        if not limpio:
            return

        def _run() -> None:
            if pyttsx3 is None:
                if on_error:
                    on_error("Instala 'pyttsx3' para escuchar respuestas por voz.")
                return
            with self._tts_lock:
                try:
                    engine = pyttsx3.init()
                    engine.setProperty("rate", 170)
                    for voz in engine.getProperty("voices"):
                        nombre = (getattr(voz, "name", "") or "").lower()
                        idiomas = " ".join(
                            str(x) for x in (getattr(voz, "languages", []) or [])
                        ).lower()
                        if (
                            "spanish" in nombre
                            or "español" in nombre
                            or "es" in idiomas
                            or "mx" in idiomas
                        ):
                            engine.setProperty("voice", voz.id)
                            break
                    engine.say(limpio)
                    engine.runAndWait()
                    engine.stop()
                except Exception as e:
                    if on_error:
                        on_error(f"Error al reproducir voz: {e}")

        if en_hilo:
            threading.Thread(target=_run, daemon=True).start()
        else:
            _run()

    def escuchar_async(
        self,
        on_resultado: Callable[[str], None],
        on_estado: Callable[[str], None] | None = None,
        on_error: Callable[[str], None] | None = None,
        segundos_grabacion: float = 4.5,
    ) -> None:
        """Escucha desde el micrófono en segundo plano y devuelve el texto reconocido."""

        def _worker() -> None:
            if sr is None or self.recognizer is None:
                if on_error:
                    on_error("Instala 'SpeechRecognition' para reconocer voz.")
                return

            ruta_wav: str | None = None
            try:
                if self._tiene_pyaudio():
                    if on_estado:
                        on_estado("Ajustando ruido ambiente...")
                    with sr.Microphone() as source:
                        self.recognizer.adjust_for_ambient_noise(source, duration=0.4)
                        if on_estado:
                            on_estado("Escuchando... habla ahora.")
                        audio = self.recognizer.listen(
                            source,
                            timeout=5.0,
                            phrase_time_limit=segundos_grabacion,
                        )
                else:
                    ruta_wav = self._grabar_wav_temporal(
                        segundos=segundos_grabacion,
                        on_estado=on_estado,
                    )
                    with sr.AudioFile(ruta_wav) as source:
                        audio = self.recognizer.record(source)

                if on_estado:
                    on_estado("Reconociendo voz...")
                texto = self.recognizer.recognize_google(audio, language=self.idioma)
                if on_estado:
                    on_estado("Listo.")
                on_resultado(texto)

            except sr.UnknownValueError:
                if on_estado:
                    on_estado("No se entendió el audio.")
                if on_error:
                    on_error("No se pudo entender lo que dijiste. Habla claro y cerca del micrófono.")
            except sr.RequestError as e:
                if on_estado:
                    on_estado("Error de conexión con el reconocedor.")
                if on_error:
                    on_error(f"Error al consultar el servicio de reconocimiento de voz: {e}")
            except Exception as e:
                if on_estado:
                    on_estado("Error al capturar audio.")
                if on_error:
                    on_error(f"Error con el micrófono: {e}")
            finally:
                if ruta_wav and os.path.exists(ruta_wav):
                    try:
                        os.remove(ruta_wav)
                    except OSError:
                        pass

        threading.Thread(target=_worker, daemon=True).start()
