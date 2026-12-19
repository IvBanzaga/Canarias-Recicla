# Recicla Canarias

Aplicación web inicial para consultar información sobre residuos en Tenerife.
El frontend React + Vite se comunica con una API FastAPI que sirve un catálogo
JSON demostrativo.

> Las fichas son ejemplos pendientes de validación municipal. Este scaffold no
> implementa buscador, reconocimiento por fotografía o vídeo, YOLO, OpenCV ni
> integración con Cohere.

## Requisitos

- Node.js 22.12 o posterior y npm.
- Python 3.10 o posterior.

## Configuración

Los ejemplos de entorno están separados por componente:

- Copiar `frontend/.env.example` como `frontend/.env.local`.
- Copiar `backend/.env.example` como `backend/.env`.

`COHERE_API_KEY` es solo un placeholder reservado para una integración futura;
el scaffold no lo utiliza. No guardes claves reales en Git.

## Arquitectura objetivo

- **Vercel:** publicar únicamente el frontend estático de `frontend/` (`npm run
  build`, salida `dist`). No alojar FastAPI, YOLO, OpenCV ni el catálogo como
  funciones de Vercel.
- **Ubuntu Server:** alojar FastAPI, el catálogo JSON y, más adelante, el
  procesamiento de medios y la integración Cohere.
- **Configuración separada:** en desarrollo, `VITE_API_URL` apunta a
  `http://localhost:8000` y `FRONTEND_ORIGINS` permite `http://localhost:5173`.
  En Vercel se configurará `VITE_API_URL` con la URL HTTPS futura del backend;
  en Ubuntu, `FRONTEND_ORIGINS` con el origen exacto del frontend publicado.
- Las claves, incluida `COHERE_API_KEY`, pertenecen únicamente al entorno del
  backend. No añadir secretos a variables `VITE_*`.

El backend actual no depende de Vercel y CORS sólo permite los métodos que
implementa hoy (`GET`). Al incorporar rutas de carga de archivos habrá que
ampliarlo de forma explícita. No se ha configurado ningún proyecto, variable
productiva, servicio de Ubuntu, proxy, túnel, dominio ni despliegue. La forma
segura de exponer la API por HTTPS y su configuración siguen pendientes.

## Instalación

Desde la raíz del repositorio, en PowerShell:

```powershell
Copy-Item frontend\.env.example frontend\.env.local
Copy-Item backend\.env.example backend\.env

Push-Location backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Pop-Location

Push-Location frontend
npm install
Pop-Location
```

En Linux / Ubuntu:

```bash
cp frontend/.env.example frontend/.env.local
cp backend/.env.example backend/.env

cd backend
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
deactivate
cd ..

cd frontend
npm install
cd ..
```

## Ejecución local

Abre dos terminales desde la raíz del repositorio.

Terminal 1 — backend, en PowerShell:

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

En Linux / Ubuntu, activa `backend/.venv` y ejecuta:

```bash
cd backend
uvicorn app.main:app --reload
```

Terminal 2 — frontend:

```powershell
cd frontend
npm run dev
```

Abre la URL que muestra Vite, normalmente `http://localhost:5173`.

## API disponible

- `GET http://localhost:8000/health` — estado básico del backend.
- `GET http://localhost:8000/api/catalog` — catálogo JSON de ejemplo.
- `GET http://localhost:8000/docs` — documentación interactiva de FastAPI.

Para comprobar la compilación del frontend:

```powershell
cd frontend
npm run build
```

## Ejecución futura en Ubuntu Server

Cuando se autorice preparar el servidor, estos comandos instalan y ejecutan
solo el backend en un entorno virtual:

```bash
cd /ruta/al/proyecto/backend
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

El binding a `127.0.0.1` no publica la API en Internet. Para conectarla con
Vercel habrá que elegir y configurar más adelante una entrada HTTPS apropiada,
además del servicio de ejecución y sus permisos. No usar `--reload` en
producción ni exponer el puerto directamente sin revisar la protección del
host.

## Estructura inicial

```text
frontend/                 React + Vite
backend/app/main.py       API FastAPI, CORS y endpoints
backend/app/data/         Catálogo JSON de ejemplo
backend/requirements.txt  Dependencias del backend
```

## Autor

### 👨‍💻 **Iván Bazaga**

🚀 Desarrollador Frontend especializado en Angular y ecosistemas 

Estudiante Intermedio con pasión por crear aplicaciones web modernas y eficientes. Este proyecto representa la aplicación práctica de conceptos avanzados.

### ☎️ Información de Contacto

| Plataforma | Enlace | Descripción |
|------------|--------|-------------|
| GitHub | [@IvBanzaga](https://github.com/IvBanzaga/) | Repositorios y proyectos de código |
| LinkedIn | [Iván Bazaga](https://www.linkedin.com/in/ivan-bazaga-gonzalez/) | Perfil profesional y networking |
| Email | [ivan.cpweb@gmail.com](mailto:ivan.cpweb@gmail.com) | Contacto directo para oportunidades |
| Portfolio | [Ivandevs.netlify.app](https://ivandevs.netlify.app/) | Showcase de proyectos y skills |
| Proyecto | [Creamiproyecto.com](https://creamiproyecto.com/) | Showcase de proyectos y skills |

### 🧰 Stack Tecnológico de Especialización

```
Frontend: Java SprinBoot • Astro • Angular 20 • TypeScript • RxJS • Bootstrap 5 • HTML5 • CSS3
Tools: Angular CLI • Git • VS Code • Prettier • Jasmine • Karma
Learning: NgRx • PWA • Node.js • Express • Mysql •  Oracle
```

**📧 ¿Tienes preguntas o sugerencias?**  
*¡No dudes en abrir un issue o contactarme directamente!*
