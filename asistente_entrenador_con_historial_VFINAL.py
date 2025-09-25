import pyttsx3
import speech_recognition as sr
import pywhatkit
import datetime
import random
import re
import time
import json
import os

# ====================================================
# CONFIGURACIÓN Y VARIABLES GLOBALES
# ====================================================

# Voz utilizada para hablar
id3 = "HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Speech\\Voices\\Tokens\\TTS_MS_ES-ES_HELENA_11.0"

# Estados de la aplicación
asistente_activo = False  
entrenamiento_activo = False

# Archivo para guardar el historial
HISTORIAL_FILE = "historial_entrenamientos.json"

# Cargar el historial de entrenamientos desde un archivo JSON (si existe)
def cargar_historial():
    if os.path.exists(HISTORIAL_FILE):  # Si el archivo existe
        with open(HISTORIAL_FILE, "r", encoding="utf-8") as f:  # Abrir en modo lectura
            return json.load(f)  # Retornar contenido como lista
    return []  # Si no existe, retornar lista vacía

# Guardar el historial de entrenamientos en un archivo JSON
def guardar_historial(historial):
    with open(HISTORIAL_FILE, "w", encoding="utf-8") as f: # Abrir en modo escritura
        json.dump(historial, f, indent=4, ensure_ascii=False)  # Guardar el historial en el archivo con formato JSON

# Cargar historial al iniciar el asistente
historial_entrenamientos = cargar_historial()




# ====================================================
# BASE DE DATOS DE NÚMEROS Y EJERCICIOS
# ====================================================

# Conversión de números en texto a enteros
numeros_basicos = {
    "cero": 0, "un": 1, "uno": 1, "dos": 2, "tres": 3, "cuatro": 4,
    "cinco": 5, "seis": 6, "siete": 7, "ocho": 8, "nueve": 9,
    "diez": 10, "once": 11, "doce": 12, "trece": 13, "catorce": 14,
    "quince": 15, "dieciséis": 16, "diecisiete": 17, "dieciocho": 18, "diecinueve": 19,
    "veinte": 20, "veinticinco": 25, "treinta": 30, "cuarenta": 40, "cincuenta": 50, "sesenta": 60
}

# Ejercicios por categoría
ejercicios_db = {
    "cardio": [
        {"nombre": "Jumping Jacks", "tiempo": 30, "descripcion": "Salta abriendo y cerrando piernas y brazos"},
        {"nombre": "Burpees", "repeticiones": 10, "descripcion": "Desde parado, agáchate, haz plancha, salta hacia arriba"},
        {"nombre": "Mountain Climbers", "tiempo": 30, "descripcion": "En posición de plancha, lleva las rodillas al pecho alternadamente"},
        {"nombre": "Saltos en el lugar", "tiempo": 45, "descripcion": "Salta en el mismo lugar elevando las rodillas"},
        {"nombre": "Skipping", "tiempo": 60, "descripcion": "Simula correr sin avanzar, elevando las rodillas"}
    ],
    "fuerza": [
        {"nombre": "Flexiones", "repeticiones": 15, "descripcion": "Flexiones de brazos tradicionales"},
        {"nombre": "Sentadillas", "repeticiones": 20, "descripcion": "Baja como si te fueras a sentar, mantén la espalda recta"},
        {"nombre": "Plancha", "tiempo": 60, "descripcion": "Mantén el cuerpo recto apoyado en antebrazos y pies"},
        {"nombre": "Lunges", "repeticiones": 10, "descripcion": "Zancadas alternando piernas"},
        {"nombre": "Abdominales", "repeticiones": 20, "descripcion": "Acostado, eleva el torso hacia las rodillas"}
    ],
    "estiramiento": [
        {"nombre": "Estiramiento de cuello", "tiempo": 20, "descripcion": "Inclina la cabeza hacia los lados suavemente"},
        {"nombre": "Estiramiento de brazos", "tiempo": 30, "descripcion": "Estira cada brazo cruzándolo sobre el pecho"},
        {"nombre": "Estiramiento de piernas", "tiempo": 45, "descripcion": "Toca los pies con las manos, piernas estiradas"},
        {"nombre": "Gato-Vaca", "repeticiones": 10, "descripcion": "En cuatro patas, arquea y redondea la espalda"},
        {"nombre": "Mariposa", "tiempo": 30, "descripcion": "Sentado, junta las plantas de los pies"}
    ],
    "abdomen": [
        {"nombre": "Crunches", "repeticiones": 25, "descripcion": "Abdominales tradicionales elevando solo los hombros"},
        {"nombre": "Plancha lateral", "tiempo": 30, "descripcion": "Mantén el cuerpo de lado apoyado en un antebrazo"},
        {"nombre": "Bicicleta", "repeticiones": 20, "descripcion": "Acostado, simula pedalear llevando codos a rodillas"},
        {"nombre": "Dead Bug", "repeticiones": 10, "descripcion": "Acostado, extiende brazos y piernas alternadamente"},
        {"nombre": "Russian Twists", "repeticiones": 30, "descripcion": "Sentado, gira el torso de lado a lado"}
    ]
}

# Rutinas predefinidas según nivel
rutinas_predefinidas = {
    "principiante": [
        {"categoria": "estiramiento", "ejercicios": 2},
        {"categoria": "cardio", "ejercicios": 2},
        {"categoria": "fuerza", "ejercicios": 3},
        {"categoria": "estiramiento", "ejercicios": 2}
    ],
    "intermedio": [
        {"categoria": "estiramiento", "ejercicios": 2},
        {"categoria": "cardio", "ejercicios": 3},
        {"categoria": "fuerza", "ejercicios": 4},
        {"categoria": "abdomen", "ejercicios": 3},
        {"categoria": "estiramiento", "ejercicios": 3}
    ],
    "avanzado": [
        {"categoria": "estiramiento", "ejercicios": 3},
        {"categoria": "cardio", "ejercicios": 4},
        {"categoria": "fuerza", "ejercicios": 5},
        {"categoria": "abdomen", "ejercicios": 4},
        {"categoria": "estiramiento", "ejercicios": 3}
    ]
}

# Seguimiento actual
rutina_actual = []
ejercicio_actual = 0




# ====================================================
# FUNCIONES DE UTILIDAD
# ====================================================

# Convertir un texto que contiene un número (ej: 'tres', '15') a entero 
def convertir_a_numero(texto):
    if not texto:
        return None
    texto = texto.lower()
    coincidencia_digito = re.search(r'\d+', texto)

    # Buscar números escritos como dígitos
    if coincidencia_digito:
        return int(coincidencia_digito.group())

    # Buscar números escritos con palabras
    for palabra in texto.split():
        if palabra in numeros_basicos:
            return numeros_basicos[palabra]

    # Corrección aproximada (ej: "diesiseis" = "dieciséis")
    from difflib import get_close_matches
    posibles = get_close_matches(texto, numeros_basicos.keys(), n=1, cutoff=0.7)
    if posibles:
        return numeros_basicos[posibles[0]]
    return None


# Escuchar nuestro micrófono y devolver el audio como texto
def transformar_audio_texto():
    # Almacenar recognizer en variable
    r = sr.Recognizer()

    # Configurar el micrófono
    with sr.Microphone() as origen:
        # Tiempo de espera antes de asumir que el usuario terminó de hablar
        r.pause_threshold = 0.8

        # Informar que comenzó la grabación
        print("Ya puedes hablar")

        try:
            # Escuchar el audio del micrófono
            audio = r.listen(origen, timeout=15, phrase_time_limit=10)

            # Reconocer el texto usando Google
            pedido = r.recognize_google(audio, language="es-ES")

            # Imprimir lo que se reconoció
            print(f"Dijiste: {pedido}")

            # Devolver el texto reconocido
            return pedido

        except sr.UnknownValueError:
            # No se entendió lo que se dijo
            print("No entendí el comando.")
            return "Sigo esperando"
        except sr.RequestError:
            # Error al conectarse con el servicio de reconocimiento
            print("Ups, no hay servicio")
            return "Sigo esperando"
        except:
            # Otro error inesperado
            print("Ups, algo ha salido mal")
            return "Sigo esperando"


# Reproducir mensaje por voz
def hablar(mensaje):
    engine = pyttsx3.init()              # Inicializar motor
    engine.setProperty("voice", id3)     # Voz en español
    engine.setProperty("rate", 150)      # Velocidad
    engine.say(mensaje)                  # Preparar mensaje
    engine.runAndWait()                  # Reproducir


# Dar un saludo de acuerdo a la hora del día
def saludo_inicial():
    # Obtener la hora actual
    hora = datetime.datetime.now()

    if hora.hour < 6 or hora.hour > 20:
        momento = "Buenas noches"
    elif 6 <= hora.hour < 13:
        momento = "Buen día"
    else:
        momento = "Buenas tardes"

    hablar(f"{momento}, soy tu entrenador personal en casa. ¿Listo para entrenar?")




# ====================================================
# FUNCIONES DE ENTRENAMIENTO
# ====================================================

# Pedir al usuario un nivel y preparar una rutina predefinida con ejercicios al azar 
def seleccionar_rutina_predefinida():
    global rutina_actual # Permite modificar la rutina desde esta función
    rutina_actual = [] # Reiniciar/limpiar rutina actual

    hablar("¿Qué nivel de rutina prefieres? Principiante, intermedio o avanzado")

    # Escuchar un nivel elegido por el usuario
    while True:
        nivel = transformar_audio_texto()
        if not nivel: continue
        nivel = nivel.lower()
        if "principiante" in nivel:
            rutina_seleccionada = rutinas_predefinidas["principiante"]; break
        elif "intermedio" in nivel:
            rutina_seleccionada = rutinas_predefinidas["intermedio"]; break
        elif "avanzado" in nivel:
            rutina_seleccionada = rutinas_predefinidas["avanzado"]; break
        else:
            hablar("Por favor, elige entre principiante, intermedio o avanzado")
    
    # Construir rutina tomando ejercicios aleatorios por categoría       
    for bloque in rutina_seleccionada:
        categoria = bloque["categoria"] # Tipo de ejercicio (cardio, fuerza, etc.)
        cantidad = bloque["ejercicios"] # Número de ejercicios deseados

        # Seleccionar ejercicios aleatorios de esa categoría
        ejercicios = random.sample(ejercicios_db[categoria], min(cantidad, len(ejercicios_db[categoria])))
        rutina_actual.extend(ejercicios) # Agregar ejercicios a la rutina

    hablar(f"Rutina {nivel} preparada con {len(rutina_actual)} ejercicios.")


# Crear una rutina personalizada pregutando al usuario el tipo y numero de ejercicios
def crear_rutina_personalizada():
    global rutina_actual
    rutina_actual = []

    hablar("¿Cuántos ejercicios quieres agregar?")

    # Obtener la cantidad de ejercicios
    while True:
        respuesta = transformar_audio_texto()
        cantidad = convertir_a_numero(respuesta)
        if cantidad and cantidad > 0:
            break
        hablar("No entendí la cantidad. Dime un número.")
    
    # Solicitar tipo y agregar ejercicios aleatorios
    for i in range(cantidad):
        hablar(f"Ejercicio {i+1}. ¿Qué tipo de ejercicio? Cardio, fuerza, estiramiento o abdomen.")
        
        while True:
            categoria = transformar_audio_texto()
            if categoria:
                categoria = categoria.lower()
                if categoria in ejercicios_db:
                    ejercicio = random.choice(ejercicios_db[categoria]) # Seleccionar ejercicio al azar
                    rutina_actual.append(ejercicio) # Agregar a la rutina
                    hablar(f"Agregado: {ejercicio['nombre']}") 
                    break

            hablar("No entendí. Repite: cardio, fuerza, estiramiento o abdomen.")
    
    hablar(f"Rutina personalizada con {len(rutina_actual)} ejercicios lista para empezar.")


# Temporizador con cuenta regresiva (hacia atrás) para ejercicios con tiempo o descansos
def temporizador_regresivo(segundos, es_descanso=False):
    mitad = segundos // 2 # Mitad del tiempo para aviso

    for restante in range(segundos, 0, -1):
        if es_descanso and restante <= 3:
            hablar(str(restante)) # Contar últimos 3 segundos en descanso

        elif not es_descanso:
            if restante == mitad: hablar("¡Vas por la mitad!") # Aviso en mitad del ejercicio
            if restante <= 10: hablar(str(restante)) # Contar últimos 10 segundos del ejercicio
        time.sleep(1) # Esperar 1 segundo
    
    hablar("¡Tiempo!" if not es_descanso else "¡Continuamos!")


# Esperar hasta que el usuario diga "listo" o "termine" para continuar
def esperar_confirmacion():
    hablar("Dime 'listo' cuando termines.")
    while True:
        respuesta = transformar_audio_texto()
        if respuesta and ("listo" in respuesta or "terminé" in respuesta):
            hablar("¡Perfecto!")
            break
        

# Ejecutar la rutina actual paso a paso, diciendo cada ejercicio y controlando los descansos
def ejecutar_rutina():
    global entrenamiento_activo, ejercicio_actual, historial_entrenamientos

    # Verificar que haya una rutina cargada
    if not rutina_actual:
        hablar("Primero selecciona una rutina.")
        return

    # Inicio de la rutina
    entrenamiento_activo = True
    hablar(f"Comenzamos rutina de {len(rutina_actual)} ejercicios.")
    ejercicios_realizados = []

    # Recorrer y ejecutar cada ejercicio
    for i, ejercicio in enumerate(rutina_actual):
        if not entrenamiento_activo: break
        
        ejercicio_actual = i + 1
        hablar(f"Ejercicio {ejercicio_actual}: {ejercicio['nombre']}")
        hablar(ejercicio['descripcion'])

        # Si el ejercicio es por tiempo o por repeticiones
        if 'tiempo' in ejercicio:
            hablar(f"{ejercicio['tiempo']} segundos. ¡Ya!")
            temporizador_regresivo(ejercicio['tiempo'])
        else:
            hablar(f"{ejercicio['repeticiones']} repeticiones.")
            esperar_confirmacion()
        
        ejercicios_realizados.append(ejercicio)

        # Pausa entre ejercicios (excepto después del último)
        if i < len(rutina_actual) - 1:
            hablar("Descanso de 30 segundos.")
            temporizador_regresivo(30, es_descanso=True)

    # Guardar historial si se completó la rutina
    if entrenamiento_activo:
        historial_entrenamientos.append({
            "fecha": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "cantidad_ejercicios": len(ejercicios_realizados),
            "ejercicios": ejercicios_realizados
        })
        guardar_historial(historial_entrenamientos)
        hablar("¡Rutina completa!")
    
    entrenamiento_activo = False


# Mostrar los últimos 3 entrenamientos del historial
def mostrar_historial():

    # Verificar si hay historial
    if not historial_entrenamientos:
        hablar("No hay entrenamientos registrados.")
        return

    hablar("Últimos entrenamientos:")

    # Recorrer los últimos 3 entrenamientos
    for item in historial_entrenamientos[-3:]:
        hablar(f"Fecha: {item['fecha']}, cantidad de ejercicios: {item['cantidad_ejercicios']}")
        
        # Mostrar detalles de cada ejercicio
        for ejercicio in item['ejercicios']:
            nombre = ejercicio.get("nombre", "Ejercicio")
            if "tiempo" in ejercicio:
                hablar(f" - {nombre}: {ejercicio['tiempo']} segundos")
            elif "repeticiones" in ejercicio:
                hablar(f" - {nombre}: {ejercicio['repeticiones']} repeticiones")
            else:
                hablar(f" - {nombre}")


# Consejos saludables para el usuario
def dar_consejos():
    consejos = [
        "Mantén buena postura durante todos los ejercicios.",
        "Hidrátate antes, durante y después del ejercicio.",
        "El descanso es tan importante como el ejercicio.",
        "Calienta antes de entrenar para evitar lesiones.",
        "Escucha a tu cuerpo y no te sobre exijas."
    ]
    hablar(random.choice(consejos))




# ====================================================
# MANEJO DE COMANDOS PRINCIPALES
# ====================================================

# FUNCION PRINCIPAL que escuha y maneja los comandos del usuario po voz
def manejar_comandos():

    global asistente_activo, entrenamiento_activo
    saludo_inicial()

    while True:

        pedido = transformar_audio_texto()
        if not pedido: continue
        pedido = pedido.lower()

        if "activar entrenador" in pedido:
            asistente_activo = True
            hablar("Entrenador activado. ¿Qué deseas hacer?")

        elif asistente_activo:

            if "rutina predefinida" in pedido or "rutina básica" in pedido:
                seleccionar_rutina_predefinida()
                
            elif "rutina personalizada" in pedido or "crear mi rutina" in pedido:
                crear_rutina_personalizada()

            elif "comenzar entrenamiento" in pedido or "empezar rutina" in pedido:
                ejecutar_rutina()

            elif "parar entrenamiento" in pedido or "detener rutina" in pedido:
                entrenamiento_activo = False
                hablar("Entrenamiento detenido.")

            elif "ver historial" in pedido or "mis entrenamientos" in pedido or "entrenamientos anteriores" in pedido:
                mostrar_historial()

            elif "consejo" in pedido or "dame un consejo" in pedido or "tip" in pedido:
                dar_consejos()

            elif "abrir youtube" in pedido or "buscar en youtube" in pedido or "abrir un video de youtube" in pedido:
                hablar("¿Qué video quieres ver?")
                video_pedido = transformar_audio_texto()
                if video_pedido:
                    pywhatkit.playonyt(f"ejercicios {video_pedido}")

            elif "cerrar asistente" in pedido or "salir" in pedido or "terminar sesión" in pedido or "cerrar programa" in pedido or "salir" in pedido:
                hablar("¡Hasta la próxima sesión!")
                break




# ====================================================
# EJECUCIÓN PRINCIPAL
# ====================================================
if __name__ == "__main__":
    manejar_comandos()
