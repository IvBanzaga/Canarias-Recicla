# Aplicación Web Moderna — React, TypeScript & Vite

![Banner principal del proyecto](./src/assets/images/readme_project_banner_1798194848705.jpg)

Documentación técnica oficial del proyecto. Esta aplicación web moderna está construida sobre **React 19**, **TypeScript**, **Vite 8** y **Tailwind CSS v4**, con soporte preparado para integración con **Express** y utilidades de desarrollo actuales.

---

## 📑 Índice

1. [Descripción del Proyecto](#-descripción-del-proyecto)
2. [Vista Visual y Arquitectura](#-vista-visual-y-arquitectura)
3. [Tecnologías del Proyecto](#-tecnologías-del-proyecto)
4. [Estructura de Directorios](#-estructura-de-directorios)
5. [Requisitos Previos](#-requisitos-previos)
6. [Instalación y Ejecución](#-instalación-y-ejecución)
7. [Variables de Entorno](#-variables-de-entorno)
8. [Scripts Disponibles](#-scripts-disponibles)
9. [Buenas Prácticas de Seguridad](#-buenas-prácticas-de-seguridad)
10. [Contribuir](#contribuir)
11. [Licencia](#licencia)
12. [Autor](#autor)

---

## 📌 Descripción del Proyecto

Este repositorio proporciona una base sólida, modular y escalable para el desarrollo de aplicaciones web SPA (Single Page Application) y arquitecturas híbridas con servidor Node.js/Express.

### Características principales

- **Renderizado rápido con Vite 8:** Compilación ultrarrápida en desarrollo y empaquetado optimizado para producción.
- **Tipado estricto con TypeScript:** Mayor mantenibilidad, autocompletado y prevención temprana de errores.
- **Estilos con Tailwind CSS v4:** Diseño utilitario moderno con configuración minimalista integrada mediante plugin oficial de Vite.
- **Arquitectura modular en React 19:** Componentes funcionales limpios y reutilizables.
- **Gestión segura de configuración:** Separación clara de variables de entorno mediante `.env.example`, sin exponer credenciales en el código fuente.

---

## 🖼️ Vista Visual y Arquitectura

### Arquitectura por Capas

El diseño del proyecto separa claramente la capa de presentación (interfaz en React + Tailwind CSS), la capa de construcción y recursos estáticos (Vite + assets optimizados) y el soporte para servicios de servidor (Express + variables de entorno gestionadas externamente).

![Diagrama visual de la arquitectura modular por capas](./src/assets/images/project_architecture_overview_1798194851188.jpg)

### Entorno de Desarrollo y Flujo de Trabajo

Pensado para ofrecer una experiencia fluida de desarrollo frontend, verificación estática de tipos y entrega continua con estructura clara para colaboradores.

![Entorno de trabajo y flujo de desarrollo del proyecto](./src/assets/images/developer_workspace_preview_1798194852139.jpg)

---

## 🛠️ Tecnologías del Proyecto

| Categoría | Tecnología | Propósito |
| :--- | :--- | :--- |
| **Interfaz (UI)** | React 19 | Construcción de componentes declarativos |
| **Lenguaje** | TypeScript | Tipado estático y seguridad en tiempo de compilación |
| **Empaquetador** | Vite 8 | Servidor de desarrollo y build de producción |
| **Estilos** | Tailwind CSS v4 | Sistema de diseño utilitario y responsivo |
| **Iconografía** | Lucide React | Conjunto de iconos vectoriales ligeros |
| **Servidor / API** | Express & TSX | Soporte para rutas backend cuando sea necesario |
| **Configuración** | dotenv | Carga local de variables de entorno sin exponer secretos |

---

## 📂 Estructura de Directorios

```text
.
├── .env.example          # Plantilla de variables de entorno (sin valores reales)
├── .gitignore            # Archivos excluidos del control de versiones
├── index.html            # Documento HTML de entrada y metadatos SEO
├── LICENSE               # Archivo de licencia del repositorio
├── metadata.json         # Metadatos generales de la aplicación
├── package.json          # Dependencias y scripts de automatización
├── README.md             # Documentación principal del proyecto
├── tsconfig.json         # Configuración del compilador TypeScript
├── vite.config.ts        # Configuración de Vite y gestión de recursos
└── src/
    ├── assets/
    │   └── images/       # Recursos gráficos e ilustraciones del proyecto
    ├── App.tsx           # Componente raíz de la aplicación
    ├── index.css         # Hoja de estilos global con Tailwind CSS
    └── main.tsx          # Punto de montaje de React en el DOM
```

---

## 📋 Requisitos Previos

Antes de iniciar, asegúrate de contar con las siguientes herramientas instaladas en tu entorno local:

- **Node.js** `>= 20.x`
- **npm** `>= 10.x` (o gestor compatible)
- **Git** para el control de versiones

---

## 🚀 Instalación y Ejecución

1. **Clonar el repositorio**

```bash
git clone <URL_DEL_REPOSITORIO>
cd <NOMBRE_DEL_DIRECTORIO>
```

2. **Instalar las dependencias**

```bash
npm install
```

3. **Configurar variables de entorno locales**

Crea un archivo `.env` a partir de la plantilla `.env.example` y completa tus propios valores en local:

```bash
cp .env.example .env
```

4. **Iniciar el servidor de desarrollo**

```bash
npm run dev
```

La aplicación estará disponible en `http://localhost:3000`.

5. **Compilar para producción**

```bash
npm run build
```

---

## 🔐 Variables de Entorno

> **Nota de seguridad:** Por razones de seguridad, **este documento no incluye claves, tokens ni credenciales reales**.

Las variables requeridas se encuentran documentadas únicamente como referencia en el archivo `.env.example`:

| Variable | Descripción | Obligatoria |
| :--- | :--- | :--- |
| `APP_URL` | URL pública donde se despliega la aplicación | Opcional en local |
| `GEMINI_API_KEY` | Clave de servicio configurada exclusivamente mediante secretos del entorno | Solo si se habilitan funciones de IA en servidor |

- Mantén siempre el archivo `.env` listado en `.gitignore`.
- Nunca incluyas claves privadas en el código fuente del cliente ni en el historial de commits.

---

## ⚙️ Scripts Disponibles

| Comando | Descripción |
| :--- | :--- |
| `npm run dev` | Levanta el servidor de desarrollo en el puerto `3000` |
| `npm run build` | Genera el bundle optimizado de producción en `dist/` |
| `npm run preview` | Previsualiza localmente la compilación de producción |
| `npm run lint` | Ejecuta la verificación de tipos con TypeScript (`tsc --noEmit`) |
| `npm run clean` | Elimina los artefactos compilados anteriores |

---

## 🛡️ Buenas Prácticas de Seguridad

- Revisar los cambios antes de hacer commit para evitar filtrar archivos `.env` o credenciales.
- Validar las entradas de usuario y mantener actualizadas las dependencias del proyecto.
- Gestionar los secretos únicamente a través del proveedor de entorno o despliegue.

---

## Contribuir

- Abrir un issue describiendo la propuesta.
- Crear un fork y enviar un pull request con tests y descripción clara.

## Licencia

Licencia del proyecto (ej.: MIT). Añadir archivo [LICENSE](./LICENSE) en el repositorio.

## Autor

👨‍💻 **Iván Bazaga**  
🚀 Desarrollador Frontend especializado en Angular y ecosistemas  

Estudiante Intermedio con pasión por crear aplicaciones web modernas y eficientes. Este proyecto representa la aplicación práctica de conceptos avanzados.

### ☎️ Información de Contacto

| Plataforma | Enlace | Descripción |
| :--- | :--- | :--- |
| **GitHub** | [@IvBanzaga](https://github.com/IvBanzaga) | Repositorios y proyectos de código |
| **LinkedIn** | [Iván Bazaga](https://www.linkedin.com/in/ivan-bazaga) | Perfil profesional y networking |
| **Email** | [ivan.cpweb@gmail.com](mailto:ivan.cpweb@gmail.com) | Contacto directo para oportunidades |
| **Portfolio** | [Ivandevs.netlify.app](https://ivandevs.netlify.app) | Showcase de proyectos y skills |
| **Proyecto** | [Creamiproyecto.com](https://creamiproyecto.com) | Showcase de proyectos y skills |

### 🧰 Stack Tecnológico de Especialización

```text
Frontend: Java SprinBoot • Astro • Angular 20 • TypeScript • RxJS • Bootstrap 5 • HTML5 • CSS3
Tools: Angular CLI • Git • VS Code • Prettier • Jasmine • Karma
```
