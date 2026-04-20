import { useState } from 'react'
import { FileUpload } from '../components/FileUpload'
import { ChatInterface } from '../components/ChatInterface'
import { TestCaseGenerator } from '../components/TestCaseGenerator'
import { DocumentList } from '../components/DocumentList'

export default function HomePage() {
  const [refreshDocs, setRefreshDocs] = useState(0)

  const handleUploadSuccess = () => {
    setRefreshDocs(prev => prev + 1)
  }

  return (
    <div style={{ display: 'grid', gap: '1.5rem', gridTemplateColumns: '1fr' }}>
      <FileUpload onUploadSuccess={handleUploadSuccess} />
      <DocumentList refreshTrigger={refreshDocs} />
      <ChatInterface />
      <TestCaseGenerator />
    </div>
  )
}
