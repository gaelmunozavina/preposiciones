# Sistema Experto: Lógica Proposicional, Encadenamientos y Voz

Proyecto de Sistemas Expertos desarrollado en Python con interfaz gráfica en Tkinter, base de conocimiento en `reglas.json`, motores de inferencia por encadenamiento hacia adelante y hacia atrás, e interfaz de voz (dictado por micrófono y lectura en voz alta).

## Estructura del proyecto

- `app_grafica.py`: Interfaz gráfica (Tkinter) con pestañas para gestionar proposiciones/reglas, visualizar grafos/árboles semánticos, ejecutar encadenamientos y usar la interfaz de voz.
- `proposiciones.py`: Motor lógico y manejo de base de conocimiento (`reglas.json`), incluyendo encadenamiento adelante y encadenamiento atrás.
- `voz.py`: Módulo de voz (`InterfazVoz`) para captura de audio (`sounddevice` + `numpy` con respaldo de `SpeechRecognition`), transcripción y síntesis de voz (`pyttsx3`).
- `reglas.json`: Base de reglas y hechos proposicionales.

---

## Instalación

### 1. Requisitos previos
- **Python 3.15** (o compatible con el entorno del proyecto) en Windows 11.
- Conexión a internet para el reconocimiento de voz con Google (`recognize_google`).
- Micrófono y altavoces/audífonos configurados en el sistema.

### 2. Instalar dependencias en PowerShell
Abre PowerShell (o la terminal integrada de Visual Studio Code) dentro de la carpeta del proyecto y ejecuta:

```powershell
python -m pip install pyttsx3 sounddevice numpy SpeechRecognition
