import { useState, useRef, useEffect } from 'react'
import Sidebar from './components/Sidebar'
import ChatView from './components/ChatView'
import ToolsPanel from './components/ToolsPanel'
import WelcomeScreen from './components/WelcomeScreen'

function App() {
    const [conversations, setConversations] = useState([])
    const [currentConversation, setCurrentConversation] = useState(null)
    const [messages, setMessages] = useState([])
    const [isLoading, setIsLoading] = useState(false)
    const [showToolsPanel, setShowToolsPanel] = useState(false)
    const [tools, setTools] = useState([])

    // Load tools on mount
    useEffect(() => {
        fetchTools()
    }, [])

    const fetchTools = async () => {
        try {
            const response = await fetch('/api/tools')
            const data = await response.json()
            setTools(data.tools || [])
        } catch (error) {
            console.error('Failed to fetch tools:', error)
        }
    }

    const handleNewChat = () => {
        setCurrentConversation(null)
        setMessages([])
    }

    const handleSelectConversation = (conversation) => {
        setCurrentConversation(conversation)
        // Load messages for this conversation
        // fetchMessages(conversation.id)
    }

    const handleSendMessage = async (message) => {
        if (!message.trim() || isLoading) return

        // Add user message
        const userMessage = {
            id: Date.now().toString(),
            role: 'user',
            content: message,
            timestamp: new Date().toISOString()
        }
        setMessages(prev => [...prev, userMessage])
        setIsLoading(true)

        // Add placeholder for assistant message
        const assistantMessage = {
            id: (Date.now() + 1).toString(),
            role: 'assistant',
            content: '',
            reactTrace: [],
            isStreaming: true,
            timestamp: new Date().toISOString()
        }
        setMessages(prev => [...prev, assistantMessage])

        try {
            // Send request and handle SSE
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message })
            })

            const reader = response.body.getReader()
            const decoder = new TextDecoder()

            let buffer = ''

            while (true) {
                const { done, value } = await reader.read()
                if (done) break

                buffer += decoder.decode(value, { stream: true })
                const lines = buffer.split('\n')
                buffer = lines.pop() || ''

                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        try {
                            const data = JSON.parse(line.slice(6))
                            handleSSEEvent(data, assistantMessage.id)
                        } catch (e) {
                            console.error('Failed to parse SSE data:', e)
                        }
                    }
                }
            }
        } catch (error) {
            console.error('Chat error:', error)
            setMessages(prev => prev.map(msg =>
                msg.id === assistantMessage.id
                    ? { ...msg, content: '發生錯誤，請稍後再試。', isStreaming: false }
                    : msg
            ))
        } finally {
            setIsLoading(false)
            setMessages(prev => prev.map(msg =>
                msg.id === assistantMessage.id
                    ? { ...msg, isStreaming: false }
                    : msg
            ))
        }
    }

    const handleSSEEvent = (event, messageId) => {
        setMessages(prev => prev.map(msg => {
            if (msg.id !== messageId) return msg

            const updated = { ...msg }

            switch (event.type) {
                case 'stream':
                    // Append streaming content
                    updated.streamContent = (updated.streamContent || '') + event.content
                    break
                case 'thought':
                    updated.reactTrace = [...(updated.reactTrace || []), {
                        type: 'thought',
                        content: event.content,
                        timestamp: event.timestamp
                    }]
                    break
                case 'action':
                    updated.reactTrace = [...(updated.reactTrace || []), {
                        type: 'action',
                        tool: event.tool,
                        params: event.params,
                        raw: event.raw,
                        timestamp: event.timestamp
                    }]
                    break
                case 'observation':
                    updated.reactTrace = [...(updated.reactTrace || []), {
                        type: 'observation',
                        tool: event.tool,
                        result: event.result,
                        error: event.error,
                        success: event.success,
                        executionTimeMs: event.execution_time_ms,
                        timestamp: event.timestamp
                    }]
                    break
                case 'answer':
                    updated.content = event.content
                    break
                case 'error':
                    updated.reactTrace = [...(updated.reactTrace || []), {
                        type: 'error',
                        content: event.content,
                        timestamp: event.timestamp
                    }]
                    break
                case 'done':
                    updated.isStreaming = false
                    if (event.conversation_id && !currentConversation) {
                        // Could update conversation ID here
                    }
                    break
            }

            return updated
        }))
    }

    const handleExampleClick = (text) => {
        handleSendMessage(text)
    }

    return (
        <div className="app">
            <Sidebar
                conversations={conversations}
                currentConversation={currentConversation}
                onNewChat={handleNewChat}
                onSelectConversation={handleSelectConversation}
            />

            <main className="main-content">
                {messages.length === 0 ? (
                    <WelcomeScreen onExampleClick={handleExampleClick} />
                ) : (
                    <ChatView
                        messages={messages}
                        isLoading={isLoading}
                        onSendMessage={handleSendMessage}
                        onToggleTools={() => setShowToolsPanel(!showToolsPanel)}
                    />
                )}

                {messages.length === 0 && (
                    <div className="chat-input-container">
                        <ChatInput
                            onSend={handleSendMessage}
                            isLoading={isLoading}
                        />
                    </div>
                )}
            </main>

            <ToolsPanel
                isOpen={showToolsPanel}
                onClose={() => setShowToolsPanel(false)}
                tools={tools}
            />
        </div>
    )
}

// Chat Input Component
function ChatInput({ onSend, isLoading }) {
    const [input, setInput] = useState('')
    const textareaRef = useRef(null)

    const handleSubmit = (e) => {
        e.preventDefault()
        if (input.trim() && !isLoading) {
            onSend(input)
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
        // Auto-resize textarea
        const textarea = e.target
        textarea.style.height = 'auto'
        textarea.style.height = Math.min(textarea.scrollHeight, 200) + 'px'
    }

    return (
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
                <span>使用 Ollama 本地模型</span>
            </div>
        </div>
    )
}

export default App
