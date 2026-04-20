import { Routes, Route } from 'react-router-dom'
import HomePage from './pages/HomePage'
import ResultsPage from './pages/ResultsPage'
import { FileUpload } from './components/FileUpload'
import { ChatInterface } from './components/ChatInterface'
import { TestCaseGenerator } from './components/TestCaseGenerator'
import { DocumentList } from './components/DocumentList'
import { ProviderSelector } from './components/ProviderSelector'

function App() {
  return (
    <div className="app">
      <header className="app-header">
        <h1>RAG Test Generator</h1>
        <nav>
          <a href="/">Home</a>
          <a href="/results">Results</a>
        </nav>
      </header>

      <main className="app-main">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/results" element={<ResultsPage />} />
        </Routes>
      </main>

      <footer className="app-footer">
        <p>Built with FastAPI + React</p>
      </footer>
    </div>
  )
}

export default App
