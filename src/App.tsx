import { useEffect, useState } from 'react';
import { Check, Copy, Download, ExternalLink, X } from 'lucide-react';
import readmeRaw from '../README.md?raw';
import { CodeSnippet } from './components/CodeSnippet';
import { MediaFigure } from './components/MediaFigure';

const HERO_IMAGE = '/src/assets/images/readme_project_banner_1798194848705.jpg';
const ARCHITECTURE_IMAGE = '/src/assets/images/project_architecture_overview_1798194851188.jpg';
const WORKSPACE_IMAGE = '/src/assets/images/developer_workspace_preview_1798194852139.jpg';

interface SectionItem {
  id: string;
  label: string;
}

const TOC_ITEMS: SectionItem[] = [
  { id: 'descripcion', label: '01. Descripción del Proyecto' },
  { id: 'arquitectura', label: '02. Vista Visual y Arquitectura' },
  { id: 'tecnologias', label: '03. Tecnologías del Proyecto' },
  { id: 'estructura', label: '04. Estructura de Directorios' },
  { id: 'instalacion', label: '05. Requisitos e Instalación' },
  { id: 'variables', label: '06. Variables de Entorno' },
  { id: 'scripts', label: '07. Scripts Disponibles' },
  { id: 'contribuir', label: '08. Contribuir' },
  { id: 'licencia', label: '09. Licencia' },
  { id: 'autor', label: '10. Autor y Contacto' },
];

const TECH_ROWS = [
  { category: 'Interfaz (UI)', tech: 'React 19', purpose: 'Construcción de componentes declarativos' },
  { category: 'Lenguaje', tech: 'TypeScript', purpose: 'Tipado estático y seguridad en compilación' },
  { category: 'Empaquetador', tech: 'Vite 8', purpose: 'Servidor de desarrollo y build de producción' },
  { category: 'Estilos', tech: 'Tailwind CSS v4', purpose: 'Sistema de diseño utilitario y responsivo' },
  { category: 'Iconografía', tech: 'Lucide React', purpose: 'Conjunto de iconos vectoriales ligeros' },
  { category: 'Servidor / API', tech: 'Express & TSX', purpose: 'Soporte para rutas backend cuando sea necesario' },
  { category: 'Configuración', tech: 'dotenv', purpose: 'Carga local de variables sin exponer secretos' },
];

const SCRIPT_ROWS = [
  { cmd: 'npm run dev', desc: 'Levanta el servidor de desarrollo en el puerto 3000' },
  { cmd: 'npm run build', desc: 'Genera el bundle optimizado de producción en dist/' },
  { cmd: 'npm run preview', desc: 'Previsualiza localmente la compilación de producción' },
  { cmd: 'npm run lint', desc: 'Ejecuta la verificación de tipos con TypeScript (tsc --noEmit)' },
  { cmd: 'npm run clean', desc: 'Elimina los artefactos compilados anteriores' },
];

const ENV_ROWS = [
  {
    name: 'APP_URL',
    desc: 'URL pública donde se despliega la aplicación',
    required: 'Opcional en local',
  },
  {
    name: 'GEMINI_API_KEY',
    desc: 'Clave de servicio configurada exclusivamente mediante secretos del entorno',
    required: 'Solo si se habilitan funciones de IA en servidor',
  },
];

const CONTACT_ROWS = [
  {
    platform: 'GitHub',
    label: '@IvBanzaga',
    href: 'https://github.com/IvBanzaga',
    desc: 'Repositorios y proyectos de código',
  },
  {
    platform: 'LinkedIn',
    label: 'Iván Bazaga',
    href: 'https://www.linkedin.com/in/ivan-bazaga',
    desc: 'Perfil profesional y networking',
  },
  {
    platform: 'Email',
    label: 'ivan.cpweb@gmail.com',
    href: 'mailto:ivan.cpweb@gmail.com',
    desc: 'Contacto directo para oportunidades',
  },
  {
    platform: 'Portfolio',
    label: 'Ivandevs.netlify.app',
    href: 'https://ivandevs.netlify.app',
    desc: 'Showcase de proyectos y skills',
  },
  {
    platform: 'Proyecto',
    label: 'Creamiproyecto.com',
    href: 'https://creamiproyecto.com',
    desc: 'Showcase de proyectos y skills',
  },
];

const DIRECTORY_TREE = `.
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
    └── main.tsx          # Punto de montaje de React en el DOM`;

const INSTALL_COMMANDS = `# 1. Clonar el repositorio
git clone <URL_DEL_REPOSITORIO>
cd <NOMBRE_DEL_DIRECTORIO>

# 2. Instalar dependencias
npm install

# 3. Preparar variables locales desde la plantilla (sin claves en git)
cp .env.example .env

# 4. Iniciar servidor de desarrollo en http://localhost:3000
npm run dev`;

const SPECIALIZATION_STACK = `Frontend: Java SprinBoot • Astro • Angular 20 • TypeScript • RxJS • Bootstrap 5 • HTML5 • CSS3
Tools: Angular CLI • Git • VS Code • Prettier • Jasmine • Karma`;

export default function App() {
  const [viewMode, setViewMode] = useState<'preview' | 'raw'>('preview');
  const [copiedFull, setCopiedFull] = useState(false);
  const [activeSection, setActiveSection] = useState<string>('descripcion');
  const [lightboxImage, setLightboxImage] = useState<{
    src: string;
    alt: string;
    caption: string;
  } | null>(null);

  useEffect(() => {
    if (viewMode !== 'preview') {
      return;
    }

    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries.find((entry) => entry.isIntersecting);
        if (visible?.target.id) {
          setActiveSection(visible.target.id);
        }
      },
      { rootMargin: '-18% 0px -70% 0px', threshold: 0.05 },
    );

    for (const item of TOC_ITEMS) {
      const element = document.getElementById(item.id);
      if (element) {
        observer.observe(element);
      }
    }

    return () => observer.disconnect();
  }, [viewMode]);

  useEffect(() => {
    if (!lightboxImage) {
      return;
    }
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setLightboxImage(null);
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [lightboxImage]);

  const handleCopyMarkdown = async () => {
    try {
      await navigator.clipboard.writeText(readmeRaw);
      setCopiedFull(true);
      window.setTimeout(() => setCopiedFull(false), 2000);
    } catch {
      setCopiedFull(false);
    }
  };

  const handleDownloadReadme = () => {
    const blob = new Blob([readmeRaw], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = 'README.md';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const rawLines = readmeRaw.split('\n');

  return (
    <div className="min-h-screen bg-[#FAFAF9] text-stone-900">
      {/* Top Bar Contract: 3 exact zones separated by gap-8 */}
      <header className="sticky top-0 z-30 border-b border-stone-200/90 bg-[#FAFAF9]/95 backdrop-blur-sm">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-8 px-6 py-4">
          <a
            href="#top"
            className="font-serif text-lg font-semibold tracking-tight text-stone-950 whitespace-nowrap shrink-0"
          >
            README.md
          </a>

          <nav
            aria-label="Navegación principal"
            className="hidden items-center gap-7 text-sm font-medium text-stone-600 md:flex"
          >
            <a
              href="#indice"
              onClick={() => setViewMode('preview')}
              className="transition-colors duration-150 hover:text-stone-950 whitespace-nowrap shrink-0"
            >
              Índice
            </a>
            <a
              href="#arquitectura"
              onClick={() => setViewMode('preview')}
              className="transition-colors duration-150 hover:text-stone-950 whitespace-nowrap shrink-0"
            >
              Arquitectura
            </a>
            <a
              href="#instalacion"
              onClick={() => setViewMode('preview')}
              className="transition-colors duration-150 hover:text-stone-950 whitespace-nowrap shrink-0"
            >
              Instalación
            </a>
            <a
              href="#autor"
              onClick={() => setViewMode('preview')}
              className="transition-colors duration-150 hover:text-stone-950 whitespace-nowrap shrink-0"
            >
              Autor
            </a>
          </nav>

          <button
            type="button"
            onClick={handleDownloadReadme}
            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-xs font-semibold text-white transition-colors duration-150 hover:bg-blue-700 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 whitespace-nowrap shrink-0"
          >
            <Download className="h-3.5 w-3.5" aria-hidden="true" />
            <span>Descargar README</span>
          </button>
        </div>
      </header>

      <main id="top" className="mx-auto max-w-7xl px-6 py-10 lg:py-14">
        {/* Document toolbar above reading canvas */}
        <div className="mb-10 flex flex-wrap items-center justify-between gap-4 border-b border-stone-200 pb-6">
          <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-stone-500">
            <span className="font-mono font-medium text-stone-900">/README.md</span>
            <span aria-hidden="true">·</span>
            <span>Sin claves ni secretos</span>
            <span aria-hidden="true">·</span>
            <span className="tabular-nums">3 ilustraciones integradas</span>
            <span aria-hidden="true">·</span>
            <span>Licencia MIT</span>
          </div>

          <div className="flex items-center gap-3">
            <div
              role="tablist"
              aria-label="Modo de visualización"
              className="inline-flex items-center gap-1 rounded-lg bg-stone-200/70 p-1"
            >
              <button
                type="button"
                role="tab"
                aria-selected={viewMode === 'preview'}
                onClick={() => setViewMode('preview')}
                className={`rounded-md px-3 py-1.5 text-xs font-medium transition-colors duration-150 whitespace-nowrap shrink-0 ${
                  viewMode === 'preview'
                    ? 'bg-white text-stone-950 shadow-xs'
                    : 'text-stone-600 hover:text-stone-950'
                }`}
              >
                Vista Previa
              </button>
              <button
                type="button"
                role="tab"
                aria-selected={viewMode === 'raw'}
                onClick={() => setViewMode('raw')}
                className={`rounded-md px-3 py-1.5 text-xs font-medium transition-colors duration-150 whitespace-nowrap shrink-0 ${
                  viewMode === 'raw'
                    ? 'bg-white text-stone-950 shadow-xs'
                    : 'text-stone-600 hover:text-stone-950'
                }`}
              >
                Código Markdown
              </button>
            </div>

            <button
              type="button"
              onClick={handleCopyMarkdown}
              className="inline-flex items-center gap-2 rounded-lg border border-stone-300 bg-white px-3.5 py-2 text-xs font-medium text-stone-800 transition-colors duration-150 hover:border-stone-400 hover:bg-stone-50 focus-visible:outline-2 focus-visible:outline-blue-600 whitespace-nowrap shrink-0"
            >
              {copiedFull ? (
                <>
                  <Check className="h-3.5 w-3.5 text-emerald-600" aria-hidden="true" />
                  <span>Markdown copiado</span>
                </>
              ) : (
                <>
                  <Copy className="h-3.5 w-3.5 text-stone-500" aria-hidden="true" />
                  <span>Copiar Markdown</span>
                </>
              )}
            </button>
          </div>
        </div>

        {viewMode === 'raw' ? (
          <section aria-label="Código fuente de README.md">
            <div className="overflow-hidden rounded-2xl border border-stone-200 bg-stone-950 text-stone-100">
              <div className="flex items-center justify-between border-b border-stone-800 px-6 py-3.5">
                <span className="font-mono text-xs text-stone-400">
                  README.md · <span className="tabular-nums">{rawLines.length}</span> líneas
                </span>
                <button
                  type="button"
                  onClick={handleCopyMarkdown}
                  className="inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium text-stone-300 transition-colors hover:bg-stone-800 hover:text-white whitespace-nowrap shrink-0"
                >
                  {copiedFull ? (
                    <>
                      <Check className="h-3.5 w-3.5 text-emerald-400" aria-hidden="true" />
                      <span>Copiado</span>
                    </>
                  ) : (
                    <>
                      <Copy className="h-3.5 w-3.5" aria-hidden="true" />
                      <span>Copiar todo</span>
                    </>
                  )}
                </button>
              </div>
              <div className="overflow-x-auto p-6">
                <pre className="font-mono text-[13px] leading-6">
                  {rawLines.map((line, index) => (
                    <div key={index} className="table-row">
                      <span className="table-cell select-none pr-6 text-right text-stone-600 tabular-nums">
                        {index + 1}
                      </span>
                      <span className="table-cell whitespace-pre text-stone-200">
                        {line || ' '}
                      </span>
                    </div>
                  ))}
                </pre>
              </div>
            </div>
          </section>
        ) : (
          <div className="grid grid-cols-1 gap-12 lg:grid-cols-[240px_minmax(0,1fr)] lg:items-start">
            {/* Sticky Editorial Table of Contents */}
            <aside className="hidden lg:sticky lg:top-24 lg:block">
              <p className="mb-4 text-xs font-semibold text-stone-900">Índice del documento</p>
              <nav aria-label="Índice de secciones" className="space-y-1.5">
                {TOC_ITEMS.map((item) => {
                  const isActive = activeSection === item.id;
                  return (
                    <a
                      key={item.id}
                      href={`#${item.id}`}
                      className={`block py-1 text-[13px] transition-colors duration-150 ${
                        isActive
                          ? 'font-semibold text-blue-600'
                          : 'text-stone-500 hover:text-stone-900'
                      }`}
                    >
                      {item.label}
                    </a>
                  );
                })}
              </nav>
            </aside>

            {/* Primary Document Canvas */}
            <article className="rounded-2xl border border-stone-200/90 bg-white px-6 py-10 sm:px-12 sm:py-14">
              {/* Hero Header */}
              <header className="mb-10">
                <p className="mb-3 text-xs font-medium text-stone-500">
                  Documentación oficial del repositorio · React 19 / TypeScript / Vite 8
                </p>
                <h1 className="max-w-3xl font-serif text-3xl font-semibold tracking-tight text-stone-950 [text-wrap:balance] sm:text-4xl lg:text-[2.65rem] lg:leading-[1.15]">
                  Aplicación Web Moderna — React, TypeScript &amp; Vite
                </h1>
                <p className="mt-4 max-w-2xl text-[15px] leading-relaxed text-stone-600">
                  Documentación técnica oficial del proyecto. Construida sobre React 19, TypeScript,
                  Vite 8 y Tailwind CSS v4, con estructura preparada para integración con Express y
                  gestión segura de variables de entorno sin exponer credenciales.
                </p>

                <MediaFigure
                  src={HERO_IMAGE}
                  alt="Banner principal del proyecto con paneles arquitectónicos modulares"
                  caption="Ilustración de portada — Arquitectura modular y sistema de diseño editorial del proyecto."
                  aspectClass="aspect-video"
                  onExpand={setLightboxImage}
                />
              </header>

              {/* Inline Index (visible on all screens & matches README.md TOC) */}
              <section id="indice" className="scroll-mt-24 border-t border-stone-200 py-10">
                <h2 className="font-serif text-2xl font-semibold tracking-tight text-stone-950">
                  Índice
                </h2>
                <ol className="mt-5 grid grid-cols-1 gap-x-8 gap-y-2.5 text-sm text-stone-700 sm:grid-cols-2">
                  {TOC_ITEMS.map((item) => (
                    <li key={item.id}>
                      <a
                        href={`#${item.id}`}
                        className="inline-flex items-baseline gap-2 transition-colors hover:text-blue-600"
                      >
                        <span className="tabular-nums">{item.label}</span>
                      </a>
                    </li>
                  ))}
                </ol>
              </section>

              {/* 01. Descripción */}
              <section id="descripcion" className="scroll-mt-24 border-t border-stone-200 py-10">
                <h2 className="font-serif text-2xl font-semibold tracking-tight text-stone-950">
                  01. Descripción del Proyecto
                </h2>
                <p className="mt-4 max-w-prose text-[15px] leading-relaxed text-stone-600">
                  Este repositorio proporciona una base sólida, modular y escalable para el
                  desarrollo de aplicaciones web SPA (Single Page Application) y arquitecturas
                  híbridas con servidor Node.js/Express.
                </p>

                <ul className="mt-6 space-y-3 text-[15px] leading-relaxed text-stone-700">
                  <li>
                    <strong className="font-semibold text-stone-950">
                      Renderizado rápido con Vite 8:
                    </strong>{' '}
                    Compilación ultrarrápida en desarrollo y empaquetado optimizado para producción.
                  </li>
                  <li>
                    <strong className="font-semibold text-stone-950">
                      Tipado estricto con TypeScript:
                    </strong>{' '}
                    Mayor mantenibilidad, autocompletado y prevención temprana de errores.
                  </li>
                  <li>
                    <strong className="font-semibold text-stone-950">
                      Estilos con Tailwind CSS v4:
                    </strong>{' '}
                    Diseño utilitario moderno con configuración minimalista integrada mediante plugin
                    oficial de Vite.
                  </li>
                  <li>
                    <strong className="font-semibold text-stone-950">
                      Arquitectura modular en React 19:
                    </strong>{' '}
                    Componentes funcionales limpios y reutilizables.
                  </li>
                  <li>
                    <strong className="font-semibold text-stone-950">
                      Gestión segura de configuración:
                    </strong>{' '}
                    Separación clara de variables de entorno mediante{' '}
                    <code className="font-mono text-[13px] text-stone-900">.env.example</code>, sin
                    exponer credenciales en el código fuente.
                  </li>
                </ul>
              </section>

              {/* 02. Vista Visual y Arquitectura */}
              <section id="arquitectura" className="scroll-mt-24 border-t border-stone-200 py-10">
                <h2 className="font-serif text-2xl font-semibold tracking-tight text-stone-950">
                  02. Vista Visual y Arquitectura
                </h2>
                <p className="mt-4 max-w-prose text-[15px] leading-relaxed text-stone-600">
                  El proyecto separa la capa de presentación (React + Tailwind CSS), la capa de
                  construcción y recursos estáticos (Vite + assets optimizados) y el soporte para
                  servicios de servidor con Express.
                </p>

                <MediaFigure
                  src={ARCHITECTURE_IMAGE}
                  alt="Diagrama visual de la arquitectura modular por capas"
                  caption="Arquitectura por capas — Interfaz React, empaquetador Vite y servicios de servidor desacoplados."
                  aspectClass="aspect-video"
                  onExpand={setLightboxImage}
                />

                <h3 className="mt-10 text-lg font-semibold text-stone-950">
                  Entorno de Desarrollo y Flujo de Trabajo
                </h3>
                <p className="mt-2 max-w-prose text-[15px] leading-relaxed text-stone-600">
                  Pensado para ofrecer una experiencia fluida de desarrollo frontend, verificación
                  estática de tipos y entrega continua con estructura clara para colaboradores.
                </p>

                <MediaFigure
                  src={WORKSPACE_IMAGE}
                  alt="Entorno de trabajo y flujo de desarrollo del proyecto"
                  caption="Flujo de trabajo — Desarrollo local ágil con verificación de tipos y documentación viva."
                  aspectClass="aspect-[4/3]"
                  onExpand={setLightboxImage}
                />
              </section>

              {/* 03. Tecnologías */}
              <section id="tecnologias" className="scroll-mt-24 border-t border-stone-200 py-10">
                <h2 className="font-serif text-2xl font-semibold tracking-tight text-stone-950">
                  03. Tecnologías del Proyecto
                </h2>
                <div className="mt-6 overflow-x-auto">
                  <table className="w-full border-collapse text-left text-sm">
                    <thead>
                      <tr className="border-b border-stone-200 text-xs font-semibold text-stone-500">
                        <th className="py-3 pr-6">Categoría</th>
                        <th className="py-3 pr-6">Tecnología</th>
                        <th className="py-3">Propósito</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-stone-100">
                      {TECH_ROWS.map((row) => (
                        <tr key={row.tech}>
                          <td className="py-3.5 pr-6 font-medium text-stone-900 whitespace-nowrap">
                            {row.category}
                          </td>
                          <td className="py-3.5 pr-6 font-mono text-[13px] text-stone-800 whitespace-nowrap">
                            {row.tech}
                          </td>
                          <td className="py-3.5 text-stone-600">{row.purpose}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>

              {/* 04. Estructura */}
              <section id="estructura" className="scroll-mt-24 border-t border-stone-200 py-10">
                <h2 className="font-serif text-2xl font-semibold tracking-tight text-stone-950">
                  04. Estructura de Directorios
                </h2>
                <CodeSnippet code={DIRECTORY_TREE} label="Estructura del proyecto" />
              </section>

              {/* 05. Requisitos e Instalación */}
              <section id="instalacion" className="scroll-mt-24 border-t border-stone-200 py-10">
                <h2 className="font-serif text-2xl font-semibold tracking-tight text-stone-950">
                  05. Requisitos Previos e Instalación
                </h2>
                <p className="mt-4 text-[15px] leading-relaxed text-stone-600">
                  Requisitos recomendados:{' '}
                  <span className="font-mono text-[13px] text-stone-900">Node.js &gt;= 20.x</span> ·{' '}
                  <span className="font-mono text-[13px] text-stone-900">npm &gt;= 10.x</span> ·{' '}
                  <span className="font-mono text-[13px] text-stone-900">Git</span>.
                </p>
                <CodeSnippet code={INSTALL_COMMANDS} label="bash" />
              </section>

              {/* 06. Variables de Entorno */}
              <section id="variables" className="scroll-mt-24 border-t border-stone-200 py-10">
                <h2 className="font-serif text-2xl font-semibold tracking-tight text-stone-950">
                  06. Variables de Entorno
                </h2>
                <div className="mt-4 rounded-xl border border-stone-200 bg-stone-50 p-5 text-sm leading-relaxed text-stone-700">
                  <strong className="font-semibold text-stone-950">Nota de seguridad:</strong> Por
                  razones de seguridad, este documento no incluye claves, tokens ni credenciales
                  reales. Usa únicamente{' '}
                  <code className="font-mono text-[13px] text-stone-900">.env.example</code> como
                  plantilla y mantén tu archivo{' '}
                  <code className="font-mono text-[13px] text-stone-900">.env</code> excluido en{' '}
                  <code className="font-mono text-[13px] text-stone-900">.gitignore</code>.
                </div>

                <div className="mt-6 overflow-x-auto">
                  <table className="w-full border-collapse text-left text-sm">
                    <thead>
                      <tr className="border-b border-stone-200 text-xs font-semibold text-stone-500">
                        <th className="py-3 pr-6">Variable</th>
                        <th className="py-3 pr-6">Descripción</th>
                        <th className="py-3">Obligatoria</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-stone-100">
                      {ENV_ROWS.map((row) => (
                        <tr key={row.name}>
                          <td className="py-3.5 pr-6 font-mono text-[13px] font-medium text-stone-950 whitespace-nowrap">
                            {row.name}
                          </td>
                          <td className="py-3.5 pr-6 text-stone-600">{row.desc}</td>
                          <td className="py-3.5 text-stone-600">{row.required}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>

              {/* 07. Scripts Disponibles */}
              <section id="scripts" className="scroll-mt-24 border-t border-stone-200 py-10">
                <h2 className="font-serif text-2xl font-semibold tracking-tight text-stone-950">
                  07. Scripts Disponibles
                </h2>
                <div className="mt-6 overflow-x-auto">
                  <table className="w-full border-collapse text-left text-sm">
                    <thead>
                      <tr className="border-b border-stone-200 text-xs font-semibold text-stone-500">
                        <th className="py-3 pr-6">Comando</th>
                        <th className="py-3">Descripción</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-stone-100">
                      {SCRIPT_ROWS.map((row) => (
                        <tr key={row.cmd}>
                          <td className="py-3.5 pr-6 font-mono text-[13px] font-medium text-stone-950 whitespace-nowrap">
                            {row.cmd}
                          </td>
                          <td className="py-3.5 text-stone-600">{row.desc}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>

              {/* 08. Contribuir */}
              <section id="contribuir" className="scroll-mt-24 border-t border-stone-200 py-10">
                <h2 className="font-serif text-2xl font-semibold tracking-tight text-stone-950">
                  Contribuir
                </h2>
                <ul className="mt-4 list-disc space-y-2.5 pl-5 text-[15px] leading-relaxed text-stone-700">
                  <li>Abrir un issue describiendo la propuesta.</li>
                  <li>Crear un fork y enviar un pull request con tests y descripción clara.</li>
                </ul>
              </section>

              {/* 09. Licencia */}
              <section id="licencia" className="scroll-mt-24 border-t border-stone-200 py-10">
                <h2 className="font-serif text-2xl font-semibold tracking-tight text-stone-950">
                  Licencia
                </h2>
                <p className="mt-4 text-[15px] leading-relaxed text-stone-700">
                  Licencia del proyecto (ej.: MIT). Archivo{' '}
                  <code className="font-mono text-[13px] text-stone-900">LICENSE</code> incluido en
                  el repositorio.
                </p>
              </section>

              {/* 10. Autor, Contacto y Stack */}
              <section id="autor" className="scroll-mt-24 border-t border-stone-200 pt-10">
                <h2 className="font-serif text-2xl font-semibold tracking-tight text-stone-950">
                  Autor
                </h2>
                <div className="mt-5 space-y-2">
                  <p className="text-lg font-semibold text-stone-950">👨‍💻 Iván Bazaga</p>
                  <p className="text-[15px] font-medium text-stone-800">
                    🚀 Desarrollador Frontend especializado en Angular y ecosistemas
                  </p>
                  <p className="max-w-prose text-[15px] leading-relaxed text-stone-600">
                    Estudiante Intermedio con pasión por crear aplicaciones web modernas y
                    eficientes. Este proyecto representa la aplicación práctica de conceptos
                    avanzados.
                  </p>
                </div>

                <h3 className="mt-10 text-lg font-semibold text-stone-950">
                  ☎️ Información de Contacto
                </h3>
                <div className="mt-4 overflow-x-auto">
                  <table className="w-full border-collapse text-left text-sm">
                    <thead>
                      <tr className="border-b border-stone-200 text-xs font-semibold text-stone-500">
                        <th className="py-3 pr-6">Plataforma</th>
                        <th className="py-3 pr-6">Enlace</th>
                        <th className="py-3">Descripción</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-stone-100">
                      {CONTACT_ROWS.map((row) => (
                        <tr key={row.platform}>
                          <td className="py-3.5 pr-6 font-medium text-stone-900 whitespace-nowrap">
                            {row.platform}
                          </td>
                          <td className="py-3.5 pr-6 whitespace-nowrap">
                            <a
                              href={row.href}
                              target={row.href.startsWith('mailto:') ? undefined : '_blank'}
                              rel={row.href.startsWith('mailto:') ? undefined : 'noreferrer'}
                              className="inline-flex items-center gap-1.5 font-medium text-blue-600 transition-colors hover:text-blue-800"
                            >
                              <span>{row.label}</span>
                              <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
                            </a>
                          </td>
                          <td className="py-3.5 text-stone-600">{row.desc}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <h3 className="mt-10 text-lg font-semibold text-stone-950">
                  🧰 Stack Tecnológico de Especialización
                </h3>
                <CodeSnippet code={SPECIALIZATION_STACK} label="Stack de especialización" />
              </section>
            </article>
          </div>
        )}
      </main>

      <footer className="mt-12 border-t border-stone-200 bg-white/60">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-6 py-6 text-xs text-stone-500">
          <span>© 2026 Iván Bazaga · Licencia MIT</span>
          <div className="flex items-center gap-5">
            <button
              type="button"
              onClick={handleCopyMarkdown}
              className="transition-colors hover:text-stone-900"
            >
              Copiar README.md
            </button>
            <button
              type="button"
              onClick={handleDownloadReadme}
              className="transition-colors hover:text-stone-900"
            >
              Descargar archivo
            </button>
          </div>
        </div>
      </footer>

      {/* Lightbox Modal for full-resolution image inspection */}
      {lightboxImage && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={lightboxImage.alt}
          onClick={() => setLightboxImage(null)}
          className="fixed inset-0 z-50 flex items-center justify-center bg-stone-950/85 p-6 backdrop-blur-sm"
        >
          <div
            onClick={(event) => event.stopPropagation()}
            className="relative w-full max-w-5xl"
          >
            <button
              type="button"
              onClick={() => setLightboxImage(null)}
              aria-label="Cerrar vista ampliada"
              className="absolute -top-12 right-0 inline-flex h-10 w-10 items-center justify-center rounded-lg bg-white/10 text-white transition-colors hover:bg-white/20 focus-visible:outline-2 focus-visible:outline-white"
            >
              <X className="h-5 w-5" aria-hidden="true" />
            </button>
            <img
              src={lightboxImage.src}
              alt={lightboxImage.alt}
              referrerPolicy="no-referrer"
              className="max-h-[80vh] w-full rounded-xl object-contain bg-stone-900"
            />
            <p className="mt-3 text-center text-sm text-stone-300">{lightboxImage.caption}</p>
          </div>
        </div>
      )}
    </div>
  );
}
