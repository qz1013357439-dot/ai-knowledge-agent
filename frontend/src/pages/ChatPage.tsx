import { useState, useRef, useEffect, useCallback, type FormEvent, type KeyboardEvent } from 'react'
import { api } from '../lib/api'
import { useAuth } from '../contexts/AuthContext'
import { MarkdownRenderer } from '../components/MarkdownRenderer'
import {
  Send,
  Plus,
  MessageSquare,
  Square,
  RefreshCw,
  PanelLeftClose,
  PanelLeft,
} from 'lucide-react'

interface Message {
  id?: number
  role: 'user' | 'assistant'
  content: string
  created_at?: string
  token_count?: number
}

interface Conversation {
  id: number
  title: string
  message_count: number
  updated_at: string
}

export function ChatPage() {
  const { user } = useAuth()

  // Conversation state
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [activeConvId, setActiveConvId] = useState<number | null>(null)
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [loadingConvs, setLoadingConvs] = useState(true)

  // Message state
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [loadingHistory, setLoadingHistory] = useState(false)

  // Refs
  const scrollRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)
  const abortRef = useRef<AbortController | null>(null)
  const [userScrolledUp, setUserScrolledUp] = useState(false)

  // ── Load conversations on mount ──
  useEffect(() => {
    api<Conversation[]>('/conversations')
      .then(setConversations)
      .catch(() => {})
      .finally(() => setLoadingConvs(false))
  }, [])

  // ── Refresh conversation list (after new messages) ──
  const refreshConversations = useCallback(async () => {
    try {
      const convs = await api<Conversation[]>('/conversations')
      setConversations(convs)
    } catch { /* ignore */ }
  }, [])

  // ── Load conversation messages ──
  const loadConversation = useCallback(async (convId: number) => {
    setActiveConvId(convId)
    setMessages([])
    setLoadingHistory(true)
    try {
      const msgs = await api<Message[]>(`/conversations/${convId}/messages`)
      setMessages(msgs)
    } catch {
      setMessages([])
    } finally {
      setLoadingHistory(false)
      // Scroll to bottom after history loads
      setTimeout(() => {
        if (scrollRef.current) {
          scrollRef.current.scrollTop = scrollRef.current.scrollHeight
        }
      }, 100)
    }
  }, [])

  // ── Auto-scroll (smart: only if user hasn't scrolled up) ──
  useEffect(() => {
    if (!userScrolledUp && scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [messages, userScrolledUp])

  const handleScroll = useCallback(() => {
    const el = scrollRef.current
    if (!el) return
    // If within 120px of bottom, consider "not scrolled up"
    const distanceFromBottom = el.scrollHeight - el.scrollTop - el.clientHeight
    setUserScrolledUp(distanceFromBottom > 120)
  }, [])

  // ── Load LLM settings from localStorage ──
  const getModelSettings = useCallback(() => {
    try {
      const raw = localStorage.getItem('rag-model-settings')
      if (raw) {
        const s = JSON.parse(raw)
        return {
          temperature: s.temperature ?? undefined,
          top_p: s.topP ?? undefined,
          max_tokens: s.maxTokens ?? undefined,
          model: s.model ?? undefined,
        }
      }
    } catch { /* ignore */ }
    return {}
  }, [])

  // ── SSE streaming fetch ──
  const streamFetch = useCallback(async (
    question: string,
    controller: AbortController,
  ) => {
    const token = localStorage.getItem('token')
    const body = JSON.stringify({
      question,
      conversation_id: activeConvId,
      ...getModelSettings(),
    })

    const res = await fetch('/api/chat/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body,
      signal: controller.signal,
    })

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }))
      throw new Error(err.detail || '请求失败')
    }

    const reader = res.body?.getReader()
    if (!reader) throw new Error('无法读取流式响应')

    const decoder = new TextDecoder()
    let buffer = ''
    let fullText = ''

    // Add placeholder assistant message
    setMessages((prev) => [...prev, { role: 'assistant', content: '' }])

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue
        const jsonStr = line.slice(6)
        try {
          const evt = JSON.parse(jsonStr)

          if (evt.type === 'token') {
            fullText += evt.content
            setMessages((prev) => {
              const updated = [...prev]
              updated[updated.length - 1] = { role: 'assistant', content: fullText }
              return updated
            })
          } else if (evt.type === 'done') {
            fullText = evt.full_text || fullText
            // Update with final text
            setMessages((prev) => {
              const updated = [...prev]
              updated[updated.length - 1] = { role: 'assistant', content: fullText }
              return updated
            })
            // Try to extract conversation_id from the done event, or refresh list
            refreshConversations()
          }
          // tool_start / tool_end are silently ignored in UI for now
        } catch {
          // Skip malformed SSE lines
        }
      }
    }
  }, [activeConvId, getModelSettings, refreshConversations])

  // ── Send message ──
  const sendMessage = useCallback(async (question: string) => {
    if (!question.trim() || loading) return

    setInput('')
    setMessages((prev) => [...prev, { role: 'user', content: question }])
    setLoading(true)
    setUserScrolledUp(false)

    const controller = new AbortController()
    abortRef.current = controller

    try {
      await streamFetch(question, controller)
    } catch (err) {
      if (err instanceof DOMException && err.name === 'AbortError') {
        setMessages((prev) => {
          const updated = [...prev]
          const last = updated[updated.length - 1]
          if (last && last.role === 'assistant' && last.content === '') {
            updated[updated.length - 1] = { role: 'assistant', content: '⏹ _生成已停止_' }
          } else {
            updated.push({ role: 'assistant', content: '⏹ _生成已停止_' })
          }
          return updated
        })
      } else {
        setMessages((prev) => {
          const updated = [...prev]
          const last = updated[updated.length - 1]
          const errMsg = `❌ 错误: ${err instanceof Error ? err.message : '请求失败'}`
          if (last && last.role === 'assistant' && last.content === '') {
            updated[updated.length - 1] = { role: 'assistant', content: errMsg }
          } else {
            updated.push({ role: 'assistant', content: errMsg })
          }
          return updated
        })
      }
    } finally {
      setLoading(false)
      abortRef.current = null
    }
  }, [loading, activeConvId, streamFetch])

  // ── Handle form submit ──
  const handleSubmit = useCallback((e?: FormEvent) => {
    e?.preventDefault()
    sendMessage(input)
  }, [input, sendMessage])

  // ── Handle keyboard ──
  const handleKeyDown = useCallback((e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage(input)
    }
  }, [input, sendMessage])

  // ── Stop generation ──
  const stopGeneration = useCallback(() => {
    abortRef.current?.abort()
  }, [])

  // ── Regenerate (resend last user message) ──
  const regenerate = useCallback(() => {
    // Remove last assistant message, resend last user message
    const lastUserIdx = [...messages].reverse().findIndex((m) => m.role === 'user')
    if (lastUserIdx === -1) return
    const actualIdx = messages.length - 1 - lastUserIdx
    const lastUserMsg = messages[actualIdx]
    // Remove everything after and including the last assistant reply
    setMessages((prev) => prev.slice(0, actualIdx + 1))
    sendMessage(lastUserMsg.content)
  }, [messages, sendMessage])

  // ── New chat ──
  const newChat = useCallback(() => {
    setActiveConvId(null)
    setMessages([])
    inputRef.current?.focus()
  }, [])

  // ── Last user message for regenerate ──
  const lastUserMessage = [...messages].reverse().find((m) => m.role === 'user')

  return (
    <div className="relative flex h-full">
      {/* ── Sidebar overlay ── */}
      {sidebarOpen && (
        <>
          <div
            className="absolute inset-0 z-20 bg-black/50 animate-fade-in"
            onClick={() => setSidebarOpen(false)}
          />
          <div className="absolute left-0 top-0 z-30 flex h-full w-64 flex-col border-r border-border bg-surface shadow-2xl animate-fade-in">
            <div className="p-3">
              <button
                onClick={newChat}
                className="flex w-full items-center gap-2 rounded-input border border-border px-3 py-2 font-body text-sm text-text-secondary transition-colors hover:border-accent/30 hover:bg-accent-glow hover:text-accent"
              >
                <Plus size={16} />
                新建对话
              </button>
            </div>

            <div className="flex-1 overflow-y-auto px-2 pb-2">
              {loadingConvs ? (
                <div className="flex items-center justify-center py-8">
                  <span className="inline-block h-4 w-4 animate-spin rounded-full border-2 border-accent/30 border-t-accent" />
                </div>
              ) : conversations.length === 0 ? (
                <p className="px-3 py-6 text-center font-body text-xs text-text-muted">
                  暂无对话记录
                </p>
              ) : (
                <div className="space-y-0.5">
                  {conversations.map((conv) => (
                    <button
                      key={conv.id}
                      onClick={() => loadConversation(conv.id)}
                      className={`group w-full rounded-input px-3 py-2.5 text-left transition-colors ${
                        activeConvId === conv.id
                          ? 'bg-accent-glow ring-1 ring-accent/20'
                          : 'hover:bg-surface-raised'
                      }`}
                    >
                      <div className="flex items-start gap-2">
                        <MessageSquare
                          size={14}
                          className={`mt-0.5 shrink-0 ${
                            activeConvId === conv.id ? 'text-accent' : 'text-text-muted'
                          }`}
                        />
                        <div className="min-w-0 flex-1">
                          <p
                            className={`truncate font-body text-xs ${
                              activeConvId === conv.id
                                ? 'text-text-primary'
                                : 'text-text-secondary'
                            }`}
                          >
                            {conv.title || '新的对话'}
                          </p>
                          <p className="mt-0.5 font-mono text-[10px] text-text-muted">
                            {conv.message_count} 条消息
                          </p>
                        </div>
                      </div>
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        </>
      )}

      {/* ── Chat Area ── */}
      <div className="flex w-full flex-col">
        {/* Top bar */}
        <div className="flex h-11 items-center border-b border-border px-4">
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="mr-3 flex h-7 w-7 items-center justify-center rounded text-text-muted transition-colors hover:bg-surface-raised hover:text-text-secondary"
          >
            {sidebarOpen ? <PanelLeftClose size={16} /> : <PanelLeft size={16} />}
          </button>
          {activeConvId && (
            <span className="truncate font-body text-sm text-text-secondary">
              {conversations.find((c) => c.id === activeConvId)?.title || '对话'}
            </span>
          )}
        </div>

        {/* Messages */}
        <div
          ref={scrollRef}
          onScroll={handleScroll}
          className="flex-1 overflow-y-auto"
        >
          {loadingHistory ? (
            <div className="flex h-full items-center justify-center">
              <div className="flex items-center gap-2 font-mono text-sm text-text-muted">
                <span className="inline-block h-3 w-3 animate-spin rounded-full border-2 border-accent/30 border-t-accent" />
                加载历史消息...
              </div>
            </div>
          ) : messages.length === 0 ? (
            <div className="flex h-full flex-col justify-center text-center px-6">
              <div className="mb-6 flex h-16 w-16 items-center justify-center rounded-2xl bg-accent-glow ring-1 ring-accent/30 mx-auto">
                <MessageSquare size={28} className="text-accent" />
              </div>
              <h2 className="font-display text-xl font-semibold text-text-primary">
                企业级 RAG 智能问答平台
              </h2>
              <p className="mt-2 font-body text-sm leading-relaxed text-text-muted">
                上传文档到知识库后，向 AI Agent 提问。Agent 会自动检索知识库并结合大模型生成精准回答。
              </p>
              <div className="mt-8 grid grid-cols-3 gap-3">
                {[
                  '什么是 RAG？',
                  '总结知识库中的文档',
                  '知识库中有哪些内容？',
                ].map((hint) => (
                  <button
                    key={hint}
                    onClick={() => sendMessage(hint)}
                    className="rounded-full border border-border py-2 font-mono text-xs text-text-secondary transition-colors hover:border-accent/30 hover:bg-accent-glow hover:text-accent"
                  >
                    {hint}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="w-full space-y-0">
              {messages.map((msg, i) => (
                <div
                  key={i}
                  className={`animate-fade-in group flex gap-4 py-4 ${
                    msg.role === 'assistant'
                      ? 'border-b border-border/50'
                      : ''
                  }`}
                  style={{ animationDelay: `${Math.min(i * 0.03, 0.3)}s` }}
                >
                  {/* Avatar */}
                  <div className="shrink-0 mt-0.5">
                    {msg.role === 'user' ? (
                      <div className="flex h-7 w-7 items-center justify-center rounded-full bg-surface-raised ring-1 ring-border">
                        <span className="font-mono text-[10px] font-bold text-text-secondary">
                          {user?.display_name?.charAt(0)?.toUpperCase() || 'U'}
                        </span>
                      </div>
                    ) : (
                      <div className="flex h-7 w-7 items-center justify-center rounded-full bg-accent-glow ring-1 ring-accent/30">
                        <span className="font-mono text-[10px] font-bold text-accent">AI</span>
                      </div>
                    )}
                  </div>

                  {/* Content */}
                  <div className="min-w-0 flex-1">
                    <div className="mb-1 flex items-center gap-2">
                      <span className="font-mono text-[10px] font-medium uppercase tracking-widest text-text-muted">
                        {msg.role === 'user' ? user?.display_name || 'You' : 'Agent'}
                      </span>
                      {msg.token_count && (
                        <span className="font-mono text-[9px] text-text-muted/60">
                          ~{msg.token_count} tokens
                        </span>
                      )}
                    </div>

                    {/* Markdown for assistant, plain for user */}
                    {msg.role === 'assistant' ? (
                      <div className="text-text-primary">
                        <MarkdownRenderer content={msg.content} />
                      </div>
                    ) : (
                      <div className="text-text-primary">
                        <p className="whitespace-pre-wrap text-sm leading-relaxed">{msg.content}</p>
                      </div>
                    )}
                  </div>
                </div>
              ))}

              {/* Loading indicator */}
              {loading && (
                <div className="animate-fade-in flex gap-4 border-b border-border/50 py-4">
                  <div className="mt-0.5 shrink-0">
                    <div className="flex h-7 w-7 items-center justify-center rounded-full bg-accent-glow ring-1 ring-accent/30 animate-pulse-glow">
                      <span className="font-mono text-[10px] font-bold text-accent">AI</span>
                    </div>
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="mb-1">
                      <span className="font-mono text-[10px] font-medium uppercase tracking-widest text-text-muted">
                        Agent
                      </span>
                    </div>
                    <div className="flex items-center gap-1.5 py-1">
                      {[0, 1, 2].map((i) => (
                        <span
                          key={i}
                          className="inline-block h-1.5 w-1.5 rounded-full bg-accent"
                          style={{
                            animation: `typing-dot 1.4s ease-in-out ${i * 0.2}s infinite`,
                          }}
                        />
                      ))}
                      <span className="ml-2 font-mono text-xs text-text-muted">思考中...</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Input area with controls */}
        <div className="border-t border-border bg-surface/50 py-3">
          <div className="w-full">
            {/* Action buttons row */}
            {messages.length > 0 && (
              <div className="mb-2 flex items-center gap-1">
                {lastUserMessage && !loading && (
                  <button
                    onClick={regenerate}
                    className="flex items-center gap-1.5 rounded px-2.5 py-1.5 font-mono text-[10px] text-text-muted transition-colors hover:bg-surface-raised hover:text-text-secondary"
                  >
                    <RefreshCw size={12} />
                    重新生成
                  </button>
                )}
                {loading && (
                  <button
                    onClick={stopGeneration}
                    className="flex items-center gap-1.5 rounded px-2.5 py-1.5 font-mono text-[10px] text-danger transition-colors hover:bg-danger-glow"
                  >
                    <Square size={12} />
                    停止生成
                  </button>
                )}
              </div>
            )}

            {/* Input */}
            <form onSubmit={handleSubmit} className="flex items-end gap-3">
              <textarea
                ref={inputRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="输入问题，Agent 会检索知识库回答... (Enter 发送，Shift+Enter 换行)"
                rows={1}
                className="max-h-36 min-h-[42px] flex-1 resize-none rounded-input border border-border bg-surface px-4 py-2.5 font-body text-sm text-text-primary placeholder:text-text-muted outline-none transition-colors focus:border-accent/50 focus:ring-2 focus:ring-accent-glow"
                disabled={loading}
              />
              {loading ? (
                <button
                  type="button"
                  onClick={stopGeneration}
                  className="flex h-10 w-10 shrink-0 items-center justify-center rounded-input bg-danger/20 text-danger transition-all hover:bg-danger/30 active:scale-95"
                  title="停止生成"
                >
                  <Square size={16} fill="currentColor" />
                </button>
              ) : (
                <button
                  type="submit"
                  disabled={!input.trim()}
                  className="flex h-10 w-10 shrink-0 items-center justify-center rounded-input bg-accent text-accent-foreground transition-all hover:bg-accent/90 active:scale-95 disabled:opacity-30"
                  title="发送 (Enter)"
                >
                  <Send size={16} />
                </button>
              )}
            </form>

            <p className="mt-1.5 text-center font-mono text-[10px] text-text-muted/60">
              AI 回答仅供参考，请核实关键信息
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
