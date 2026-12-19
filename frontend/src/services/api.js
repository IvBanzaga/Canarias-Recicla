const API_BASE_URL = (
  import.meta.env.VITE_API_URL || 'http://localhost:8000'
).replace(/\/+$/, '')

async function getJson(path) {
  const response = await fetch(`${API_BASE_URL}${path}`)

  if (!response.ok) {
    throw new Error(`El backend respondió con el estado ${response.status}.`)
  }

  return response.json()
}

export function fetchHealth() {
  return getJson('/health')
}

export async function fetchCatalog() {
  const catalog = await getJson('/api/catalog')

  if (!Array.isArray(catalog.items)) {
    throw new Error('El backend devolvió un catálogo con un formato inválido.')
  }

  return catalog
}
