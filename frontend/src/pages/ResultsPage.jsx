import { useState } from 'react'
import { FileText, Download, BarChart } from 'lucide-react'

export default function ResultsPage() {
  const [testCases, setTestCases] = useState(() => {
    const saved = localStorage.getItem('testCases')
    return saved ? JSON.parse(saved) : []
  })

  const handleExport = (format) => {
    const content = format === 'csv'
      ? convertToCSV(testCases)
      : JSON.stringify({ test_cases: testCases, count: testCases.length }, null, 2)

    const blob = new Blob([content], { type: format === 'csv' ? 'text/csv' : 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `test_cases.${format}`
    a.click()
    URL.revokeObjectURL(url)
  }

  const convertToCSV = (cases) => {
    const header = 'Question,Option A,Option B,Option C,Option D,Correct Answer,Explanation\n'
    const rows = cases.map(tc => {
      const options = tc.options || []
      const correct = typeof tc.correct_answer === 'number'
        ? (options[tc.correct_answer] || tc.correct_answer)
        : tc.correct_answer
      return `"${tc.question}","${options[0] || ''}","${options[1] || ''}","${options[2] || ''}","${options[3] || ''}","${correct}","${tc.explanation || ''}"`
    }).join('\n')
    return header + rows
  }

  const summary = {
    total: testCases.length,
    withExplanations: testCases.filter(tc => tc.explanation).length,
    multipleChoice: testCases.filter(tc => tc.type === 'multiple_choice').length
  }

  return (
    <div className="card">
      <h2>Test Case Results</h2>

      {testCases.length === 0 ? (
        <div style={{ textAlign: 'center', padding: '3rem', color: '#999' }}>
          <FileText size={48} style={{ marginBottom: '1rem', opacity: 0.5 }} />
          <p>No test cases generated yet.</p>
          <p>Go to Home and use the Test Case Generator.</p>
        </div>
      ) : (
        <>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
            <div style={{ display: 'flex', gap: '1rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <BarChart size={20} color="#667eea" />
                <span>{summary.total} questions</span>
              </div>
              <span style={{ color: '#666' }}>
                {summary.withExplanations} with explanations
              </span>
            </div>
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
            {testCases.map((tc, i) => (
              <div
                key={i}
                style={{
                  padding: '1.25rem',
                  border: '1px solid #ddd',
                  borderRadius: '8px',
                  background: '#fafafa'
                }}
              >
                <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '0.75rem' }}>
                  <span style={{
                    fontSize: '0.75rem',
                    padding: '0.25rem 0.5rem',
                    background: tc.difficulty === 'easy' ? '#d4edda' :
                               tc.difficulty === 'medium' ? '#fff3cd' : '#f8d7da',
                    color: tc.difficulty === 'easy' ? '#155724' :
                           tc.difficulty === 'medium' ? '#856404' : '#721c24',
                    borderRadius: '4px',
                    textTransform: 'capitalize'
                  }}>
                    {tc.difficulty || 'medium'}
                  </span>
                  <span style={{
                    fontSize: '0.75rem',
                    padding: '0.25rem 0.5rem',
                    background: '#e9ecef',
                    color: '#495057',
                    borderRadius: '4px',
                    textTransform: 'capitalize'
                  }}>
                    {tc.type || 'multiple_choice'}
                  </span>
                </div>

                <p style={{ fontWeight: 'bold', marginBottom: '1rem', fontSize: '1.1rem' }}>
                  {i + 1}. {tc.question}
                </p>

                {tc.options && (
                  <ul style={{ marginLeft: '1.5rem', marginBottom: '1rem' }}>
                    {tc.options.map((opt, j) => (
                      <li
                        key={j}
                        style={{
                          padding: '0.5rem',
                          marginBottom: '0.25rem',
                          background: j === tc.correct_answer ? '#d4edda' : 'transparent',
                          borderRadius: '4px',
                          fontWeight: j === tc.correct_answer ? 'bold' : 'normal'
                        }}
                      >
                        {String.fromCharCode(65 + j)}. {opt}
                        {j === tc.correct_answer && ' ✓'}
                      </li>
                    ))}
                  </ul>
                )}

                {tc.explanation && (
                  <div style={{
                    padding: '0.75rem',
                    background: '#f8f9fa',
                    borderRadius: '4px',
                    borderLeft: '3px solid #667eea'
                  }}>
                    <strong>Explanation:</strong> {tc.explanation}
                  </div>
                )}
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  )
}
