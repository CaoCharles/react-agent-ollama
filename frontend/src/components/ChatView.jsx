import { useState, useRef, useEffect } from 'react'
import ThinkingCard from './ThinkingCard'
import ReactMarkdown from 'react-markdown'

function ChatView({ messages, isLoading, onSendMessage, onToggleTools }) {
    const [input, setInput] = useState('')
    const messagesEndRef = useRef(null)
    const textareaRef = useRef(null)

    // Auto-scroll to bottom
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }, [messages])

    const handleSubmit = (e) => {
        e.preventDefault()
        if (input.trim() && !isLoading) {
            onSendMessage(input)
            setInput('')
            if (textareaRef.current) {
                textareaRef.current.style.height = 'auto'
            }
        }
    }

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            handleSubmit(e)
        }
    }

    const handleInput = (e) => {
        setInput(e.target.value)
        const textarea = e.target
        textarea.style.height = 'auto'
        textarea.style.height = Math.min(textarea.scrollHeight, 200) + 'px'
    }

    return (
        <>
            <header className="chat-header">
                <h1 className="chat-header-title">ReAct AI Agent</h1>
                <div className="chat-header-actions">
                    <button className="header-btn" onClick={onToggleTools} title="工具管理">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z" />
                        </svg>
                    </button>
                </div>
            </header>

            <div className="chat-messages">
                <div className="messages-container">
                    {messages.map((message) => (
                        <div key={message.id} className="message">
                            <div className={`message-avatar ${message.role}`}>
                                {message.role === 'user' ? 'U' : 'AI'}
                            </div>
                            <div className="message-content">
                                <div className="message-role">
                                    {message.role === 'user' ? '使用者' : 'AI 助手'}
                                </div>

                                {message.role === 'user' ? (
                                    <div className="message-text">{message.content}</div>
                                ) : (
                                    <>
                                        {/* Show ReAct trace */}
                                        {message.reactTrace && message.reactTrace.length > 0 && (
                                            <ThinkingCard steps={message.reactTrace} />
                                        )}

                                        {/* Show final answer */}
                                        {message.content && (
                                            <div className="message-text">
                                                <ReactMarkdown>{message.content}</ReactMarkdown>
                                            </div>
                                        )}

                                        {/* Show loading state */}
                                        {message.isStreaming && !message.content && (
                                            <div className="loading-dots">
                                                <span></span>
                                                <span></span>
                                                <span></span>
                                            </div>
                                        )}
                                    </>
                                )}
                            </div>
                        </div>
                    ))}
                    <div ref={messagesEndRef} />
                </div>
            </div>

            <div className="chat-input-container">
                <div className="chat-input-wrapper">
                    <textarea
                        ref={textareaRef}
                        className="chat-input"
                        value={input}
                        onChange={handleInput}
                        onKeyDown={handleKeyDown}
                        placeholder="輸入訊息... (Shift+Enter 換行)"
                        rows={1}
                        disabled={isLoading}
                    />
                    <button
                        className="send-btn"
                        onClick={handleSubmit}
                        disabled={!input.trim() || isLoading}
                    >
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M22 2L11 13M22 2L15 22L11 13L2 9L22 2Z" />
                        </svg>
                    </button>
                    <div className="chat-input-hint">
                        <span>AI 可能會產生錯誤資訊，請自行驗證重要資訊</span>
                        <span>Ollama 本地模型</span>
                    </div>
                </div>
            </div>
        </>
    )
}

export default ChatView
