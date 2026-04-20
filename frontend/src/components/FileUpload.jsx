import { useState } from 'react'
import { Upload, File, X } from 'lucide-react'
import { api } from '../services/api'

export function FileUpload({ onUploadSuccess }) {
  const [dragActive, setDragActive] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(null)

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0])
    }
  }

  const handleChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0])
    }
  }

  const handleFile = async (file) => {
    setUploading(true)
    setError(null)
    setSuccess(null)

    try {
      const result = await api.uploadDocument(file)
      setSuccess(`Uploaded ${result.filename} (${result.chunks_added} chunks)`)
      onUploadSuccess?.(result)
    } catch (err) {
      setError(err.message || 'Upload failed')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="card">
      <h2>Upload Documents</h2>
      <p style={{ marginBottom: '1rem', color: '#666' }}>
        Supported formats: PDF, TXT, MD, DOCX
      </p>

      <div
        className={`upload-zone ${dragActive ? 'drag-active' : ''}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        style={{
          border: `2px dashed ${dragActive ? '#667eea' : '#ddd'}`,
          borderRadius: '8px',
          padding: '2rem',
          textAlign: 'center',
          cursor: 'pointer',
          background: dragActive ? '#f0f4ff' : 'transparent',
          transition: 'all 0.2s'
        }}
      >
        <input
          type="file"
          id="file-upload"
          onChange={handleChange}
          accept=".pdf,.txt,.md,.docx"
          style={{ display: 'none' }}
        />
        <label htmlFor="file-upload" style={{ cursor: 'pointer' }}>
          <Upload size={48} color="#667eea" style={{ marginBottom: '1rem' }} />
          <p>
            {uploading ? (
              <span className="loading">Uploading...</span>
            ) : (
              'Drop file here or click to upload'
            )}
          </p>
        </label>
      </div>

      {error && <div className="error">{error}</div>}
      {success && <div className="success">{success}</div>}
    </div>
  )
}
