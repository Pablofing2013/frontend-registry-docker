import requests
from flask import Flask, render_template, request, redirect, url_for, jsonify

# Configura la URL de tu Docker Registry.
# Asumiendo que está en el puerto 5000 en localhost como en tu ejemplo.
REGISTRY_URL = "http://localhost:5000"

app = Flask(__name__)

# --- Funciones de la API del Docker Registry ---

def get_repositories():
    """Consulta el endpoint _catalog para obtener la lista de repositorios (imágenes)."""
    try:
        response = requests.get(f"{REGISTRY_URL}/v2/_catalog")
        response.raise_for_status() # Lanza una excepción para errores HTTP
        return response.json().get('repositories', []), None
    except requests.exceptions.RequestException as e:
        return None, f"Error al conectar con el Registry: {e}"

def get_tags(image_name):
    """Consulta el endpoint <imagen>/tags/list para obtener las etiquetas de una imagen."""
    try:
        # Codifica la imagen por si contiene barras, aunque el Docker Registry API v2
        # generalmente espera la ruta completa sin codificación URL para la imagen
        # si es un registro privado simple.
        # image_path = requests.utils.quote(image_name)
        
        response = requests.get(f"{REGISTRY_URL}/v2/{image_name}/tags/list")
        response.raise_for_status() # Lanza una excepción para errores HTTP
        data = response.json()
        return data.get('name'), data.get('tags', []), None
    except requests.exceptions.RequestException as e:
        return None, None, f"Error al consultar las etiquetas para {image_name}: {e}"

# --- Rutas de Flask ---

@app.route('/')
def index():
    """Ruta principal: Muestra la lista de todas las imágenes."""
    repositories, error = get_repositories()
    
    return render_template(
        'index.html',
        repositories=repositories,
        error=error,
        registry_url=REGISTRY_URL
    )

@app.route('/image/<path:image_name>')
def show_tags(image_name):
    """Ruta para ver las etiquetas (tags) de una imagen específica."""
    name, tags, error = get_tags(image_name)

    # Si hay un error, se lo pasamos a la plantilla
    if error:
        return render_template(
            'tags.html', 
            image_name=image_name, 
            tags=None, 
            error=error
        ), 500
        
    return render_template(
        'tags.html', 
        image_name=name, 
        tags=tags, 
        error=None
    )


if __name__ == '__main__':
    # Asegúrate de que tu Docker Registry está corriendo antes de ejecutar Flask.
    # El puerto por defecto para Flask es 5000, así que puede haber conflicto
    # si tu Registry también corre en 5000.
    # Para este ejemplo, estamos asumiendo que el Registry está en 5000 
    # y Flask lo ejecutaremos en otro puerto, por ejemplo, 8080.
    # Si tu Registry está en un puerto diferente (ej: 5001), modifica REGISTRY_URL.
    # O cambia el puerto de ejecución de Flask: app.run(debug=True, port=8080)
    app.run(debug=True, port=8080)