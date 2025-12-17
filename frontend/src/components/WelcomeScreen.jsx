function WelcomeScreen({ onExampleClick }) {
    const examples = [
        {
            icon: '📈',
            text: '台積電今天股價多少？換算成日幣大概是多少？',
            color: '#22c55e'
        },
        {
            icon: '🌤️',
            text: '今天台北的天氣如何？',
            color: '#3b82f6'
        },
        {
            icon: '🧮',
            text: '計算 ((100 + 50) * 1.05) 的複利三年後是多少？',
            color: '#f59e0b'
        },
        {
            icon: '📚',
            text: '幫我查詢維基百科上關於人工智慧的介紹',
            color: '#8b5cf6'
        }
    ]

    return (
        <div className="welcome-screen">
            <div className="welcome-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
                    <path d="M12 2L2 7L12 12L22 7L12 2Z" />
                    <path d="M2 17L12 22L22 17" />
                    <path d="M2 12L12 17L22 12" />
                </svg>
            </div>

            <h1 className="welcome-title">ReAct AI Agent</h1>

            <p className="welcome-subtitle">
                使用 ReAct（Reasoning + Acting）框架的智慧助手，
                能夠透明地展示思考過程，並使用真實工具來回答您的問題。
            </p>

            <div className="example-prompts">
                {examples.map((example, index) => (
                    <button
                        key={index}
                        className="example-prompt"
                        onClick={() => onExampleClick(example.text)}
                    >
                        <div
                            className="example-prompt-icon"
                            style={{ background: `${example.color}20`, color: example.color }}
                        >
                            {example.icon}
                        </div>
                        <span className="example-prompt-text">{example.text}</span>
                    </button>
                ))}
            </div>

            <div style={{
                marginTop: '2rem',
                display: 'flex',
                gap: '1rem',
                flexWrap: 'wrap',
                justifyContent: 'center'
            }}>
                <FeatureBadge icon="🔧" text="8 個內建工具" />
                <FeatureBadge icon="🧠" text="透明推理過程" />
                <FeatureBadge icon="⚡" text="即時串流回應" />
                <FeatureBadge icon="🔒" text="本地 Ollama 模型" />
            </div>
        </div>
    )
}

function FeatureBadge({ icon, text }) {
    return (
        <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            padding: '0.5rem 1rem',
            background: 'var(--bg-tertiary)',
            borderRadius: 'var(--radius-full)',
            fontSize: '0.8125rem',
            color: 'var(--text-secondary)'
        }}>
            <span>{icon}</span>
            <span>{text}</span>
        </div>
    )
}

export default WelcomeScreen
