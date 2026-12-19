import { useEffect, useState } from 'react'
import { fetchCatalog, fetchHealth } from './services/api.js'
import './App.css'

function App() {
  const [catalog, setCatalog] = useState(null)
  const [backendStatus, setBackendStatus] = useState('loading')
  const [errorMessage, setErrorMessage] = useState('')

  useEffect(() => {
    let isActive = true

    async function loadInitialData() {
      try {
        const [health, catalogData] = await Promise.all([
          fetchHealth(),
          fetchCatalog(),
        ])

        if (!isActive) return

        setBackendStatus(health.status === 'ok' ? 'connected' : 'unavailable')
        setCatalog(catalogData)
      } catch (error) {
        if (!isActive) return

        setBackendStatus('unavailable')
        setErrorMessage(
          error instanceof Error
            ? error.message
            : 'No se pudo cargar el catálogo.',
        )
      }
    }

    void loadInitialData()

    return () => {
      isActive = false
    }
  }, [])

  return (
    <main className="page-shell">
      <header className="site-header">
        <a className="brand" href="/" aria-label="Recicla Canarias, inicio">
          <span className="brand-mark" aria-hidden="true">
            RC
          </span>
          <span>Recicla Canarias</span>
        </a>
        <span className={`connection-status connection-status--${backendStatus}`}>
          <span className="status-dot" aria-hidden="true" />
          {backendStatus === 'connected'
            ? 'Backend conectado'
            : backendStatus === 'loading'
              ? 'Conectando…'
              : 'Backend no disponible'}
        </span>
      </header>

      <section className="intro" aria-labelledby="page-title">
        <p className="eyebrow">Una guía sencilla para separar mejor</p>
        <h1 id="page-title">Cada residuo, en su lugar.</h1>
        <p className="intro-copy">
          Consulta el catálogo inicial de Tenerife. La información se muestra
          como ejemplo hasta que sus orientaciones se validen por municipio.
        </p>
      </section>

      <section className="catalog-section" aria-labelledby="catalog-title">
        <div className="section-heading">
          <div>
            <p className="eyebrow">Catálogo inicial</p>
            <h2 id="catalog-title">
              {catalog?.territory?.name ?? 'Residuos de Tenerife'}
            </h2>
          </div>
          {catalog && (
            <span className="item-count">
              {catalog.items.length} ejemplos
            </span>
          )}
        </div>

        {errorMessage ? (
          <p className="notice notice--error" role="alert">
            No se pudo cargar la información: {errorMessage}
          </p>
        ) : !catalog ? (
          <p className="notice" role="status">
            Cargando el catálogo…
          </p>
        ) : (
          <>
            <p className="catalog-note">
              Estas fichas son datos de demostración; no son instrucciones
              municipales verificadas.
            </p>
            <ul className="catalog-list">
              {catalog.items.map((item) => (
                <li className="catalog-card" key={item.id}>
                  <div className="catalog-card-heading">
                    <h3>{item.name}</h3>
                    <span className="pending-label">
                      Pendiente de validar
                    </span>
                  </div>
                  <p>{item.description}</p>
                </li>
              ))}
            </ul>
          </>
        )}
      </section>

      <footer className="site-footer">
        <span>Recicla Canarias</span>
        <span>Proyecto inicial · Tenerife</span>
      </footer>
    </main>
  )
}

export default App
