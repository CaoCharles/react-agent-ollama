import { useState } from 'react'

function ThinkingCard({ steps }) {
    const [expanded, setExpanded] = useState(true)

    const getStepIcon = (type) => {
        switch (type) {
            case 'thought':
                return '💭'
            case 'action':
                return '⚡'
            case 'observation':
                return '👁️'
            case 'answer':
                return '✅'
            case 'error':
                return '❌'
            default:
                return '•'
        }
    }

    const getStepLabel = (type) => {
        switch (type) {
            case 'thought':
                return 'Thought'
            case 'action':
                return 'Action'
            case 'observation':
                return 'Observation'
            case 'answer':
                return 'Answer'
            case 'error':
                return 'Error'
            default:
                return type
        }
    }

    const formatResult = (result) => {
        if (result === null || result === undefined) return ''
        if (typeof result === 'object') {
            return JSON.stringify(result, null, 2)
        }
        return String(result)
    }

    return (
        <div className="react-trace">
            <div
                style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.5rem',
                    padding: '0.5rem',
                    cursor: 'pointer',
                    color: 'var(--text-secondary)',
                    fontSize: '0.75rem'
                }}
                onClick={() => setExpanded(!expanded)}
            >
                <svg
                    width="12"
                    height="12"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2"
                    style={{
                        transform: expanded ? 'rotate(90deg)' : 'rotate(0deg)',
                        transition: 'transform 0.2s'
                    }}
                >
                    <path d="M9 18l6-6-6-6" />
                </svg>
                <span>ReAct 推理過程 ({steps.length} 步驟)</span>
            </div>

            {expanded && steps.map((step, index) => (
                <div key={index} className={`react-step ${step.type}`}>
                    <div className="react-step-header">
                        <span>{getStepIcon(step.type)}</span>
                        <span>{getStepLabel(step.type)}</span>
                        {step.tool && (
                            <span className="tool-badge">
                                {step.tool}
                                {step.executionTimeMs && (
                                    <span className="tool-execution-time">
                                        {step.executionTimeMs}ms
                                    </span>
                                )}
                            </span>
                        )}
                    </div>
                    <div className="react-step-content">
                        {step.type === 'action' && (
                            <code>{step.raw || `${step.tool}[${step.params}]`}</code>
                        )}
                        {step.type === 'observation' && (
                            <>
                                {step.success ? (
                                    <pre>{formatResult(step.result)}</pre>
                                ) : (
                                    <span style={{ color: 'var(--error-text)' }}>
                                        錯誤: {step.error}
                                    </span>
                                )}
                            </>
                        )}
                        {(step.type === 'thought' || step.type === 'answer' || step.type === 'error') && (
                            <span>{step.content}</span>
                        )}
                    </div>
                </div>
            ))}
        </div>
    )
}

export default ThinkingCard
