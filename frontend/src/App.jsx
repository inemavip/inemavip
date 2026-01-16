import { useState, useEffect, useRef } from 'react'
import './index.css'

const API_URL = import.meta.env.VITE_API_URL || '/api'

function App() {
    const [messages, setMessages] = useState([])
    const [input, setInput] = useState('')
    const [loading, setLoading] = useState(false)
    const [stats, setStats] = useState(null)
    const [categories, setCategories] = useState([])
    const messagesEndRef = useRef(null)

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }

    useEffect(() => {
        scrollToBottom()
    }, [messages])

    useEffect(() => {
        fetchStats()
        fetchCategories()

        // Refresh stats every 30 seconds
        const interval = setInterval(() => {
            fetchStats()
            fetchCategories()
        }, 30000)

        return () => clearInterval(interval)
    }, [])

    const fetchStats = async () => {
        try {
            const res = await fetch(`${API_URL}/stats`)
            const data = await res.json()
            setStats(data)
        } catch (error) {
            console.error('Error fetching stats:', error)
        }
    }

    const fetchCategories = async () => {
        try {
            const res = await fetch(`${API_URL}/categories`)
            const data = await res.json()
            setCategories(data)
        } catch (error) {
            console.error('Error fetching categories:', error)
        }
    }

    const handleSubmit = async (e) => {
        e.preventDefault()
        if (!input.trim() || loading) return

        const userMessage = { role: 'user', content: input }
        setMessages(prev => [...prev, userMessage])
        setInput('')
        setLoading(true)

        try {
            const res = await fetch(`${API_URL}/query`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question: input })
            })

            const data = await res.json()

            const assistantMessage = {
                role: 'assistant',
                content: data.answer,
                sources: data.sources,
                confidence: data.confidence
            }

            setMessages(prev => [...prev, assistantMessage])
        } catch (error) {
            const errorMessage = {
                role: 'assistant',
                content: 'Erro ao processar sua pergunta. Verifique se o backend está rodando.',
                error: true
            }
            setMessages(prev => [...prev, errorMessage])
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="app">
            <header className="header">
                <h1>🧠 Telegram AI Memory System</h1>
                <p>Consulte o conhecimento evolutivo extraído dos grupos de IA</p>
            </header>

            <div className="main-content">
                <div className="chat-container">
                    <div className="chat-messages">
                        {messages.length === 0 && (
                            <div className="loading">
                                💬 Faça uma pergunta sobre IA!<br />
                                <small style={{ color: '#999', marginTop: '10px', display: 'block' }}>
                                    Exemplo: "O que a galera sabe sobre Claude 3.5?"
                                </small>
                            </div>
                        )}

                        {messages.map((msg, idx) => (
                            <div key={idx} className={`message ${msg.role}`}>
                                <div className="message-content">
                                    {msg.content}

                                    {msg.sources && msg.sources.length > 0 && (
                                        <div className="sources">
                                            <h4>📚 Fontes</h4>
                                            {msg.sources.slice(0, 3).map((source, sidx) => (
                                                <div key={sidx} className="source-item">
                                                    <div className="source-name">{source.concept_name}</div>
                                                    <div className="source-category">{source.category}</div>
                                                    <div className="source-understanding">
                                                        {source.current_understanding.substring(0, 100)}...
                                                    </div>
                                                </div>
                                            ))}
                                        </div>
                                    )}
                                </div>
                            </div>
                        ))}

                        {loading && (
                            <div className="message assistant">
                                <div className="message-content">
                                    <em>Pensando...</em>
                                </div>
                            </div>
                        )}

                        <div ref={messagesEndRef} />
                    </div>

                    <form onSubmit={handleSubmit} className="chat-input-container">
                        <input
                            type="text"
                            className="chat-input"
                            placeholder="Faça uma pergunta sobre IA..."
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            disabled={loading}
                        />
                        <button
                            type="submit"
                            className="chat-button"
                            disabled={loading || !input.trim()}
                        >
                            {loading ? '⏳' : '📤'} Enviar
                        </button>
                    </form>
                </div>

                <aside className="sidebar">
                    <div className="stats-card">
                        <h2>📊 Estatísticas</h2>
                        {stats ? (
                            <>
                                <div className="stat-item">
                                    <span className="stat-label">Mensagens</span>
                                    <span className="stat-value">{stats.total_messages}</span>
                                </div>
                                <div className="stat-item">
                                    <span className="stat-label">Conceitos</span>
                                    <span className="stat-value">{stats.total_concepts}</span>
                                </div>
                                <div className="stat-item">
                                    <span className="stat-label">Evolução</span>
                                    <span className="stat-value">{stats.total_evolution_events}</span>
                                </div>
                                <div className="stat-item">
                                    <span className="stat-label">Debates</span>
                                    <span className="stat-value">{stats.active_debates}</span>
                                </div>
                            </>
                        ) : (
                            <div className="loading">Carregando...</div>
                        )}
                    </div>

                    <div className="categories-card">
                        <h2>📁 Categorias</h2>
                        {categories.length > 0 ? (
                            categories.slice(0, 6).map((cat, idx) => (
                                <div key={idx} className="category-item">
                                    <span className="category-name">{cat.name}</span>
                                    <span className="category-count">{cat.count}</span>
                                </div>
                            ))
                        ) : (
                            <div className="loading">Nenhuma categoria ainda</div>
                        )}
                    </div>
                </aside>
            </div>
        </div>
    )
}

export default App
