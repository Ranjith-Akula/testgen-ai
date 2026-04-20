import { useState, useRef, useEffect } from 'react'
import { Send, Bot, User } from 'lucide-react'
import { api } from '../services/api'
import { ProviderSelector } from './ProviderSelector'

export function ChatInterface() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [provider, setProvider] = useState('openai')
  const [useRag, setUseRag] = useState(true)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!input.trim() || loading) return

    const userMessage = { role: 'user', content: input }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      const response = await api.chat({
        message: input,
        history: messages,
        provider,
        useRag
      })

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: response.response
      }])
    } catch (err) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Error: ${err.message}`
      }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card">
      <h2>Chat with Documents</h2>

      <div style={{ marginBottom: '1rem', display: 'flex', gap: '1rem', alignItems: 'center' }}>
        <ProviderSelector value={provider} onChange={setProvider} />
        <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <input
            type="checkbox"
            checked={useRag}
            onChange={(e) => setUseRag(e.target.checked)}
          />
          Use RAG context
        </label>
      </div>

      <div
        style={{
          height: '400px',
          overflowY: 'auto',
          border: '1px solid #ddd',
          borderRadius: '6px',
          padding: '1rem',
          marginBottom: '1rem',
          background: '#fafafa'
        }}
      >
        {messages.length === 0 ? (
          <p style={{ color: '#999', textAlign: 'center' }}>
            Ask a question about your uploaded documents
          </p>
        ) : (
          messages.map((msg, i) => (
            <div
              key={i}
              style={{
                display: 'flex',
                gap: '0.75rem',
                marginBottom: '1rem',
                justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start'
              }}
            >
              {msg.role === 'assistant' && (
                <Bot size={24} color="#667eea" style={{ flexShrink: 0 }} />
              )}
              <div
                style={{
                  padding: '0.75rem 1rem',
                  borderRadius: '12px',
                  maxWidth: '70%',
                  background: msg.role === 'user' ? '#667eea' : 'white',
                  color: msg.role === 'user' ? 'white' : '#333',
                  boxShadow: '0 1px 2px rgba(0,0,0,0.1)'
                }}
              >
                {msg.content}
              </div>
              {msg.role === 'user' && (
                <User size={24} color="#667eea" style={{ flexShrink: 0 }} />
              )}
            </div>
          ))
        )}
        {loading && (
          <div style={{ display: 'flex', gap: '0.75rem' }}>
            <Bot size={24} color="#667eea" />
            <span className="loading">Thinking...</span>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} style={{ display: 'flex', gap: '0.5rem' }}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a question..."
          className="input"
          style={{ marginBottom: 0, flex: 1 }}
          disabled={loading}
        />
        <button type="submit" className="btn" disabled={loading || !input.trim()}>
          <Send size={20} />
        </button>
      </form>
    </div>
  )
}
