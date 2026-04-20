import { useState, useEffect } from 'react'
import { File, Trash2, RefreshCw } from 'lucide-react'
import { api } from '../services/api'

export function DocumentList({ refreshTrigger }) {
  const [documents, setDocuments] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const fetchDocuments = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await api.listDocuments()
      setDocuments(data.documents || [])
    } catch (err) {
      setError(err.message || 'Failed to load documents')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchDocuments()
  }, [refreshTrigger])

  const handleDelete = async (filename) => {
    if (!confirm(`Delete ${filename}?`)) return

    try {
      await api.deleteDocument(filename)
      fetchDocuments()
    } catch (err) {
      setError(err.message || 'Delete failed')
    }
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h2>Uploaded Documents</h2>
        <button
          onClick={fetchDocuments}
          className="btn btn-secondary"
          disabled={loading}
          style={{ padding: '0.5rem 1rem' }}
        >
          <RefreshCw size={16} />
        </button>
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: '2rem' }}>
          <span className="loading">Loading...</span>
        </div>
      ) : error ? (
        <div className="error">{error}</div>
      ) : documents.length === 0 ? (
        <p style={{ color: '#999', textAlign: 'center', padding: '2rem' }}>
          No documents uploaded. Upload a file to get started.
        </p>
      ) : (
        <div style={{ display: 'grid', gap: '0.75rem' }}>
          {documents.map((doc, i) => (
            <div
              key={i}
              style={{
                display: 'flex',
                alignItems: 'center',
                padding: '1rem',
                border: '1px solid #ddd',
                borderRadius: '6px',
                background: 'white'
              }}
            >
              <File size={24} color="#667eea" style={{ marginRight: '1rem' }} />
              <div style={{ flex: 1 }}>
                <p style={{ fontWeight: 'bold' }}>{doc.source}</p>
                <p style={{ fontSize: '0.875rem', color: '#666' }}>
                  {doc.chunk_count} chunks • Added {new Date(doc.added_at).toLocaleDateString()}
                </p>
              </div>
              <button
                onClick={() => handleDelete(doc.source)}
                className="btn btn-secondary"
                style={{ padding: '0.5rem 0.75rem' }}
              >
                <Trash2 size={16} />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
