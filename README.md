# 🎙️ Asistente de Entrenamiento por Voz en Python 

Este proyecto es un asistente virtual por voz que guía al usuario en la realización de rutinas de entrenamiento físico en casa. Funciona completamente por comandos hablados, utilizando reconocimiento de voz, texto a voz y temporizadores personalizados.

---

##  Funcionalidades principales

- Activación por voz del entrenador.
- Rutinas **predefinidas** por nivel: principiante, intermedio, avanzado.
- Rutinas **personalizadas** según categorías (cardio, fuerza, estiramiento, abdomen).
- Reconocimiento de números en palabras y dígitos.
- Temporizadores automáticos y descansos.
- Historial de entrenamientos guardado en archivo JSON.
- Consejos aleatorios para mejorar la rutina.
- Reproducción de videos de ejercicios en YouTube (opcional).

---

##  Tecnologías utilizadas

- Python 3
- `speechrecognition` (reconocimiento de voz)
- `pyttsx3` (texto a voz offline)
- `pywhatkit` (YouTube)
- `pyaudio`, `pipwin`, `pygame`
- `json`, `datetime`, `random`, `os`, etc.

---

## ⚙️ Instalación (Windows)

### 1. Clonar el repositorio


git clone https://github.com/tuUsuario/tuRepositorio.git
cd tuRepositorio


### 2. Crear y activar entorno virtual
python -m venv venv
venv\Scripts\activate

### 3. (Opcional) Actualizar pip y wheel
pip install --upgrade pip
pip install wheel

### 4. Instalar dependencias
pip install -r requirements.txt

### 5. Ejecutar el asistente
python asistente-entrenador-voz.py

### 6. Desactivar entorno (cuando termines)
deactivate
