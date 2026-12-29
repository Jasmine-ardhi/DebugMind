import { useEffect, useState } from 'react'
import { getHealth } from './services/api'

export default function App() {
  const [message, setMessage] = useState('Checking…')

  useEffect(() => {
    getHealth()
      .then((h) => setMessage(`API: ${h.status}, database: ${h.database}`))
      .catch(() => setMessage('API unreachable'))
  }, [])

  return (
    <main className="p-8">
      <h1 className="text-2xl font-bold">DebugMind</h1>
      <p className="mt-2">{message}</p>
    </main>
  )
}
