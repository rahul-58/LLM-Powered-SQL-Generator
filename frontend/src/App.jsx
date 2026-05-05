import { useEffect, useState } from 'react'
import TableResult from './components/TableResult'

const API_BASE = 'http://127.0.0.1:8000'

const EXAMPLES = [
  'Show all customers from San Jose',
  'What are the top 3 orders by total amount?',
  'How many orders has each customer placed?',
  'List products in Electronics ordered by price descending',
]

export default function App() {
  const [question, setQuestion] = useState(EXAMPLES[0])
  const [schema, setSchema] = useState('Loading schema...')
  const [sql, setSql] = useState('')
  const [explanation, setExplanation] = useState('')
  const [warnings, setWarnings] = useState([])
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    fetch(`${API_BASE}/api/schema`)
      .then((res) => res.json())
      .then((data) => setSchema(data.schema))
      .catch(() => setSchema('Could not load schema.'))
  }, [])

  const generateSql = async () => {
    setLoading(true)
    setError('')
    setResults(null)
    try {
      const response = await fetch(`${API_BASE}/api/generate-sql`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question }),
      })
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'Failed to generate SQL')
      setSql(data.sql)
      setExplanation(data.explanation)
      setWarnings(data.warnings || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const runSql = async () => {
    setLoading(true)
    setError('')
    try {
      const response = await fetch(`${API_BASE}/api/execute`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ sql }),
      })
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'Failed to run SQL')
      setResults(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <div className="hero">
        <div>
          <h1>LLM Powered SQL Query Generator</h1>
          <p>Ask questions in plain English. The backend uses FastAPI and a local Ollama model to generate safe SQL.</p>
        </div>
        <div className="badge">Local model only</div>
      </div>

      <div className="grid">
        <section className="card">
          <h2>Ask a question</h2>
          <div className="examples">
            {EXAMPLES.map((example) => (
              <button key={example} onClick={() => setQuestion(example)}>{example}</button>
            ))}
          </div>
          <textarea value={question} onChange={(e) => setQuestion(e.target.value)} rows={5} />
          <div className="actions">
            <button onClick={generateSql} disabled={loading}>Generate SQL</button>
            <button onClick={runSql} disabled={loading || !sql} className="secondary">Run SQL</button>
          </div>
          {error && <p className="error">{error}</p>}
        </section>

        <section className="card">
          <h2>Generated SQL</h2>
          <pre>{sql || 'Your generated SQL will appear here.'}</pre>
          <h3>Explanation</h3>
          <p>{explanation || 'The model explanation will appear here.'}</p>
          {!!warnings.length && (
            <div>
              <h3>Warnings</h3>
              <ul>
                {warnings.map((warning) => (
                  <li key={warning}>{warning}</li>
                ))}
              </ul>
            </div>
          )}
        </section>
      </div>

      <section className="card">
        <h2>Database schema</h2>
        <pre>{schema}</pre>
      </section>

      <section className="card">
        <h2>Results</h2>
        {results ? (
          <>
            <p className="muted">Returned {results.row_count} rows.</p>
            <TableResult columns={results.columns} rows={results.rows} />
          </>
        ) : (
          <p className="muted">Run a generated query to see results.</p>
        )}
      </section>
    </div>
  )
}
