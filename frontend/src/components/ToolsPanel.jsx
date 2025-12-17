import { useState } from 'react'

function ToolsPanel({ isOpen, onClose, tools }) {
    const [testResults, setTestResults] = useState({})
    const [testInput, setTestInput] = useState({})

    const handleTest = async (toolName) => {
        const params = testInput[toolName] || ''
        if (!params.trim()) return

        setTestResults(prev => ({
            ...prev,
            [toolName]: { loading: true }
        }))

        try {
            const response = await fetch(`/api/tools/${toolName}/test`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ params })
            })
            const data = await response.json()
            setTestResults(prev => ({
                ...prev,
                [toolName]: data
            }))
        } catch (error) {
            setTestResults(prev => ({
                ...prev,
                [toolName]: { success: false, error: error.message }
            }))
        }
    }

    const getToolIcon = (name) => {
        const icons = {
            stock: '📈',
            forex: '💱',
            calc: '🧮',
            search: '🔍',
            weather: '🌤️',
            wiki: '📚',
            time: '🕐',
            translate: '🌐'
        }
        return icons[name] || '🔧'
    }

    return (
        <div className={`tools-panel ${isOpen ? 'open' : ''}`}>
            <div className="tools-panel-header">
                <h2 className="tools-panel-title">可用工具</h2>
                <button className="close-panel-btn" onClick={onClose}>
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <line x1="18" y1="6" x2="6" y2="18" />
                        <line x1="6" y1="6" x2="18" y2="18" />
                    </svg>
                </button>
            </div>

            <div className="tools-list">
                {tools.map((tool) => (
                    <div key={tool.name} className="tool-card">
                        <div className="tool-card-header">
                            <div className="tool-name">
                                <span style={{ marginRight: '0.5rem' }}>{getToolIcon(tool.name)}</span>
                                {tool.name}
                            </div>
                            <div className={`tool-toggle ${tool.enabled ? 'enabled' : ''}`} />
                        </div>

                        <div className="tool-description">{tool.description}</div>
                        <div className="tool-usage">{tool.usage}</div>

                        {/* Test Section */}
                        <div style={{ marginTop: '0.75rem' }}>
                            <div style={{ display: 'flex', gap: '0.5rem' }}>
                                <input
                                    type="text"
                                    placeholder="輸入測試參數..."
                                    value={testInput[tool.name] || ''}
                                    onChange={(e) => setTestInput(prev => ({
                                        ...prev,
                                        [tool.name]: e.target.value
                                    }))}
                                    style={{
                                        flex: 1,
                                        padding: '0.5rem',
                                        background: 'var(--bg-secondary)',
                                        border: '1px solid var(--bg-tertiary)',
                                        borderRadius: 'var(--radius-sm)',
                                        color: 'var(--text-primary)',
                                        fontSize: '0.8125rem'
                                    }}
                                />
                                <button
                                    onClick={() => handleTest(tool.name)}
                                    disabled={testResults[tool.name]?.loading}
                                    style={{
                                        padding: '0.5rem 1rem',
                                        background: 'var(--accent-primary)',
                                        border: 'none',
                                        borderRadius: 'var(--radius-sm)',
                                        color: 'white',
                                        fontSize: '0.8125rem',
                                        cursor: 'pointer'
                                    }}
                                >
                                    測試
                                </button>
                            </div>

                            {testResults[tool.name] && !testResults[tool.name].loading && (
                                <div style={{
                                    marginTop: '0.5rem',
                                    padding: '0.5rem',
                                    background: testResults[tool.name].success
                                        ? 'var(--action-bg)'
                                        : 'var(--error-bg)',
                                    borderRadius: 'var(--radius-sm)',
                                    fontSize: '0.75rem',
                                    fontFamily: 'var(--font-mono)',
                                    whiteSpace: 'pre-wrap',
                                    wordBreak: 'break-all',
                                    maxHeight: '150px',
                                    overflow: 'auto'
                                }}>
                                    {testResults[tool.name].success
                                        ? JSON.stringify(testResults[tool.name].result, null, 2)
                                        : testResults[tool.name].error
                                    }
                                    {testResults[tool.name].execution_time_ms && (
                                        <div style={{
                                            marginTop: '0.25rem',
                                            color: 'var(--text-muted)',
                                            fontSize: '0.7rem'
                                        }}>
                                            執行時間: {testResults[tool.name].execution_time_ms}ms
                                        </div>
                                    )}
                                </div>
                            )}
                        </div>
                    </div>
                ))}

                {tools.length === 0 && (
                    <div style={{
                        padding: '2rem',
                        textAlign: 'center',
                        color: 'var(--text-muted)'
                    }}>
                        載入工具中...
                    </div>
                )}
            </div>
        </div>
    )
}

export default ToolsPanel
