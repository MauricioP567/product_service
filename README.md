# Product Service - Django + DRF + Docker

API REST para gestión de productos (CRUD), contenerizada con Docker, Docker Compose y PostgreSQL, aplicando buenas prácticas de seguridad, multi-stage build y health checks.

---

## 📐 Diagrama de Arquitectura

```text
[Cliente / Postman / Navegador]
               │
               ▼
┌─────────────────────────────┐        ┌──────────────────────────────┐
│    web (Django + Gunicorn)  │◄──────►│    db (PostgreSQL 15-alpine) │
│    Puerto: 8000:8000        │        │    Puerto interno: 5432/tcp  │
│    Usuario: appuser(no-root)│        │    (NO expuesto al host)     │
└─────────────────────────────┘        └──────────────────────────────┘
               │                                       │
               └──────── Red interna: app_network ────┘
                               │
                     Volumen: postgres_data




🛠️ Tecnologías Utilizadas
Backend: Python 3.11, Django 5.1, Django REST Framework

Base de Datos: PostgreSQL 15 (Alpine)

Servidor de Aplicación: Gunicorn (reemplaza a runserver)

Contenedores: Docker, Docker Compose v2

🚀 Instalación y Despliegue
Prerrequisitos
Docker Desktop instalado y corriendo.

Git (opcional, para clonar el repositorio).

Pasos para levantar el proyecto
Clonar el repositorio (o abrir la carpeta del proyecto):

Bash
git clone [https://github.com/TU_USUARIO/product_service.git](https://github.com/TU_USUARIO/product_service.git)
cd product_service
Configurar las variables de entorno:
Crea un archivo .env en la raíz del proyecto basándote en el archivo .env.example:

Bash
cp .env.example .env
Construir y levantar los contenedores:

Bash
docker compose up --build -d
Verificar que los servicios estén corriendo y saludables:

Bash
docker compose ps
Acceder a la API:

Health Check: http://localhost:8000/api/health/

Lista de Productos: http://localhost:8000/api/products/

📡 Lista de Endpoints Disponibles
GET /api/health/: Verifica el estado del servicio y la conexión a PostgreSQL.

GET /api/products/: Lista todos los productos (soporta búsqueda ?search= y ordenación ?ordering=).

POST /api/products/: Crea un nuevo producto.

GET /api/products/{id}/: Obtiene el detalle de un producto.

PUT/PATCH /api/products/{id}/: Actualiza un producto.

DELETE /api/products/{id}/: Elimina un producto.

GET /api/products/low_stock/: Lista productos con stock menor a 10 (Endpoint personalizado).

GET/POST /api/categorias/: Lista o crea categorías.

🧪 Pruebas y Población de Datos
Bash
# 1. Crear categorías
curl.exe -X POST http://localhost:8000/api/categorias/ -H "Content-Type: application/json" -d "{\"nombre\": \"Electrónica\"}"
curl.exe -X POST http://localhost:8000/api/categorias/ -H "Content-Type: application/json" -d "{\"nombre\": \"Ropa\"}"

# 2. Crear productos
curl.exe -X POST http://localhost:8000/api/products/ -H "Content-Type: application/json" -d "{\"nombre\": \"Laptop HP\", \"precio\": \"2500.00\", \"stock\": 15, \"categoria\": 1}"
curl.exe -X POST http://localhost:8000/api/products/ -H "Content-Type: application/json" -d "{\"nombre\": \"Mouse Logitech\", \"precio\": \"45.50\", \"stock\": 8, \"categoria\": 1}"
curl.exe -X POST http://localhost:8000/api/products/ -H "Content-Type: application/json" -d "{\"nombre\": \"Polo Algodón\", \"precio\": \"35.00\", \"stock\": 50, \"categoria\": 2}"

# 3. Verificar la lista de productos
curl.exe http://localhost:8000/api/products/
⚙️ Decisiones Técnicas Documentadas
Multi-stage Build: Se utilizan dos etapas (builder y runtime). La etapa builder instala las herramientas de compilación necesarias para psycopg2 (build-essential, libpq-dev). La etapa final solo copia las dependencias ya compiladas y la librería de ejecución (libpq5), reduciendo drásticamente el tamaño de la imagen y la superficie de ataque.

Usuario No-Root: Por seguridad, el contenedor no corre como root. Se creó el usuario appuser y el grupo appgroup, y se le asignó la propiedad de los archivos del proyecto mediante --chown.

Aislamiento de la Base de Datos: El servicio db no tiene mapeado el puerto 5432 hacia el host (ports). Solo es accesible internamente a través de la red app_network. Esto evita exponer la base de datos a la red local de la máquina anfitriona.

Variables de Entorno: Las credenciales y configuraciones sensibles no están hardcodeadas en el docker-compose.yml. Se utiliza un archivo .env (ignorado por Git) y se provee un .env.example como plantilla.

Healthcheck y Dependencias: El servicio web tiene un depends_on con condition: service_healthy, lo que garantiza que Django no intente conectarse ni migrar la base de datos hasta que PostgreSQL esté completamente listo (evitando errores de connection refused al arrancar).

Gunicorn: Se usa Gunicorn (con 3 workers y 2 hilos) en lugar de runserver, ya que este último está diseñado únicamente para desarrollo y no es seguro ni eficiente para producción.

Caché de Capas en Docker: Se copia únicamente el requirements.txt antes que el resto del código. Si solo se modifica el código fuente, Docker reutiliza la capa de instalación de dependencias, acelerando los builds.

🛠️ Problemas Encontrados y Soluciones
Error de conexión a PostgreSQL al inicio

Solución aplicada: Django intentaba conectarse antes de que PostgreSQL estuviera listo. Se solucionó agregando un healthcheck al servicio db y usando depends_on: condition: service_healthy en el servicio web.

Error de escalado (port is already allocated)

Solución aplicada: Al ejecutar docker compose up --scale web=2 -d, el segundo contenedor falla porque intenta mapear el mismo puerto 8000:8000 del host. Para escalar en producción se debe implementar un reverse proxy (Nginx/Traefik) o eliminar el mapeo de puertos al host. Esto se documenta como limitación del despliegue local.

python-dotenv could not parse statement

Solución aplicada: El archivo .env tenía un formato incorrecto o caracteres BOM. Se solucionó guardándolo estrictamente en UTF-8 sin BOM y eliminando comillas en los valores.


## Evidencias
### 1. Proyecto Django Funcional
Estructura del proyecto y archivos principales en VS Code.
![Estructura del proyecto y archivos principales en VS Code](./capturas/01_estructura.png)

### 2. Dockerfile Optimizado (Multi-stage y No-Root)
Verificación de que el contenedor no corre como root.
![Verificación de usuario no-root en el contenedor](./capturas/02_whoami_appuser.png)

### 3. Docker Compose Configurado
Servicios levantados. Nota que `db` no expone el puerto al host y `web` está saludable.
![Servicios levantados con Docker Compose](./capturas/03_docker_ps.png)

### 4. Health Check Implementado
Endpoint `/api/health/` verificando la conexión a la base de datos.
![Endpoint de health check verificando conexión a BD](./capturas/04_health_check.png)

### 5. Despliegue Validado (Endpoints y Recursos)
Prueba desde Postman o Navegador de la API.
![Prueba de endpoints de la API](./capturas/05_postman_products.png)

Consumo de recursos de los contenedores.
![Consumo de recursos con docker stats](./capturas/06_docker_stats.png)

Logs de Gunicorn mostrando peticiones exitosas.
![Logs de Gunicorn](./capturas/07_docker_logs.png)

### 6. Prueba de Escalado (Limitación de Puerto)
Evidencia del error esperado al intentar escalar sin un balanceador de carga.
![Error esperado al intentar escalar sin balanceador](./capturas/08_escalado_error.png)