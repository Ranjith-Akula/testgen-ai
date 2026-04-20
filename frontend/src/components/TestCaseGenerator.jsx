import { useState } from 'react'
import { FileText, Settings, Download } from 'lucide-react'
import { api } from '../services/api'
import { ProviderSelector } from './ProviderSelector'

export function TestCaseGenerator({ onGenerateComplete }) {
  const [query, setQuery] = useState('')
  const [numQuestions, setNumQuestions] = useState(5)
  const [difficulty, setDifficulty] = useState('medium')
  const [questionType, setQuestionType] = useState('multiple_choice')
  const [provider, setProvider] = useState('openai')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [result, setResult] = useState(null)

  const handleGenerate = async () => {
    if (!query.trim() || loading) return

    setLoading(true)
    setError(null)

    try {
      const response = await api.generateTestCases({
        query,
        num_questions: numQuestions,
        difficulty,
        question_type: questionType,
        provider
      })

      setResult(response)
      onGenerateComplete?.(response)
    } catch (err) {
      setError(err.message || 'Failed to generate test cases')
    } finally {
      setLoading(false)
    }
  }

  const handleExport = async (format) => {
    try {
      const blob = await api.exportTestCases(result.test_cases, format)
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `test_cases.${format === 'csv' ? 'csv' : 'json'}`
      a.click()
      window.URL.revokeObjectURL(url)
    } catch (err) {
      setError(err.message || 'Export failed')
    }
  }

  return (
    <div className="card">
      <h2>Generate Test Cases</h2>

      <div style={{ display: 'grid', gap: '1rem', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))' }}>
        <div>
          <label style={{ display: 'block', marginBottom: '0.5rem' }}>Topic/Query</label>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g., Python decorators"
            className="input"
            style={{ marginBottom: 0 }}
          />
        </div>

        <div>
          <label style={{ display: 'block', marginBottom: '0.5rem' }}>Number of Questions</label>
          <input
            type="number"
            value={numQuestions}
            onChange={(e) => setNumQuestions(Number(e.target.value))}
            min="1"
            max="20"
            className="input"
            style={{ marginBottom: 0 }}
          />
        </div>

        <div>
          <label style={{ display: 'block', marginBottom: '0.5rem' }}>Difficulty</label>
          <select
            value={difficulty}
            onChange={(e) => setDifficulty(e.target.value)}
            className="select"
            style={{ width: '100%', marginBottom: 0 }}
          >
            <option value="easy">Easy</option>
            <option value="medium">Medium</option>
            <option value="hard">Hard</option>
          </select>
        </div>

        <div>
          <label style={{ display: 'block', marginBottom: '0.5rem' }}>Question Type</label>
          <select
            value={questionType}
            onChange={(e) => setQuestionType(e.target.value)}
            className="select"
            style={{ width: '100%', marginBottom: 0 }}
          >
            <option value="multiple_choice">Multiple Choice</option>
            <option value="true_false">True/False</option>
            <option value="short_answer">Short Answer</option>
          </select>
        </div>

        <div>
          <label style={{ display: 'block', marginBottom: '0.5rem' }}>Provider</label>
          <ProviderSelector value={provider} onChange={setProvider} />
        </div>
      </div>

      <button
        className="btn"
        onClick={handleGenerate}
        disabled={loading || !query.trim()}
        style={{ marginTop: '1rem' }}
      >
        {loading ? <span className="loading" /> : <><FileText size={18} style={{ marginRight: '0.5rem' }} /> Generate</>}
      </button>

      {error && <div className="error">{error}</div>}

      {result && (
        <div style={{ marginTop: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <h3>Generated {result.test_cases.length} Questions</h3>
            <div style={{ display: 'flex', gap: '0.5rem' }}>
              <button className="btn btn-secondary" onClick={() => handleExport('json')}>
                <Download size={16} style={{ marginRight: '0.5rem' }} /> JSON
              </button>
              <button className="btn btn-secondary" onClick={() => handleExport('csv')}>
                <Download size={16} style={{ marginRight: '0.5rem' }} /> CSV
              </button>
            </div>
          </div>

          <div style={{ display: 'grid', gap: '1rem' }}>
            {result.test_cases.map((tc, i) => (
              <div
                key={i}
                style={{
                  padding: '1rem',
                  border: '1px solid #ddd',
                  borderRadius: '6px',
                  background: '#fafafa'
                }}
              >
                <p style={{ fontWeight: 'bold', marginBottom: '0.75rem' }}>
                  {i + 1}. {tc.question}
                </p>
                {tc.options && (
                  <ul style={{ marginLeft: '1.5rem', marginBottom: '0.75rem' }}>
                    {tc.options.map((opt, j) => (
                      <li
                        key={j}
                        style={{
                          color: j === tc.correct_answer ? '#28a745' : 'inherit',
                          fontWeight: j === tc.correct_answer ? 'bold' : 'normal'
                        }}
                      >
                        {opt} {j === tc.correct_answer && '✓'}
                      </li>
                    ))}
                  </ul>
                )}
                {tc.explanation && (
                  <p style={{ color: '#666', fontSize: '0.875rem', fontStyle: 'italic' }}>
                    {tc.explanation}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
