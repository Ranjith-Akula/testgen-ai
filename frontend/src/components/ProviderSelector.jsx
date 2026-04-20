import { useState, useEffect } from 'react'
import { Settings } from 'lucide-react'
import { api } from '../services/api'

export function ProviderSelector({ value, onChange }) {
  const [providers, setProviders] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchProviders = async () => {
      try {
        const data = await api.getProviders()
        setProviders(data.providers || [])
      } catch (err) {
        console.error('Failed to fetch providers:', err)
      } finally {
        setLoading(false)
      }
    }

    fetchProviders()
  }, [])

  if (loading) {
    return <span className="loading" />
  }

  if (providers.length === 0) {
    return (
      <select className="select" onChange={(e) => onChange(e.target.value)} value={value}>
        <option value="openai">OpenAI (default)</option>
      </select>
    )
  }

  return (
    <select className="select" onChange={(e) => onChange(e.target.value)} value={value}>
      {providers.map((p) => (
        <option key={p.name} value={p.name} disabled={!p.configured}>
          {p.name.charAt(0).toUpperCase() + p.name.slice(1)}
          {!p.configured && ' (not configured)'}
        </option>
      ))}
    </select>
  )
}
