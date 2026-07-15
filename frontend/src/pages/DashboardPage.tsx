import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../lib/api'
import { useAuth } from '../contexts/AuthContext'
import {
  Database,
  MessagesSquare,
  Users,
  FileText,
  ArrowUpRight,
  MessageSquare,
} from 'lucide-react'

interface Stats {
  user_count: number
  document_count: number
  conversation_count: number
  chat_count: number
  recent_documents: { id: number; filename: string; file_type: string; status: string; created_at: string }[]
  recent_conversations: { id: number; title: string; message_count: number; updated_at: string }[]
}

const statCards = [
  { key: 'document_count' as const, icon: FileText, label: '文档数', color: 'text-accent', bg: 'bg-accent-glow', link: '/documents' },
  { key: 'conversation_count' as const, icon: MessagesSquare, label: '会话数', color: 'text-blue-400', bg: 'bg-blue-500/10', link: '/chat' },
  { key: 'chat_count' as const, icon: MessageSquare, label: '消息数', color: 'text-emerald-400', bg: 'bg-emerald-500/10', link: '/chat' },
  { key: 'user_count' as const, icon: Users, label: '用户数', color: 'text-violet-400', bg: 'bg-violet-500/10', link: null },
]

function timeAgo(iso: string | null): string {
  if (!iso) return '-'
  const diff = Date.now() - new Date(iso).getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 60) return `${mins} 分钟前`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours} 小时前`
  return `${Math.floor(hours / 24)} 天前`
}

export function DashboardPage() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [stats, setStats] = useState<Stats | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api<Stats>('/dashboard/stats')
      .then(setStats)
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="flex h-full items-center justify-center">
        <span className="inline-block h-5 w-5 animate-spin rounded-full border-2 border-accent/30 border-t-accent" />
      </div>
    )
  }

  return (
    <div className="flex h-full flex-col overflow-y-auto p-6">
      <div className="mx-auto w-full max-w-4xl space-y-8 animate-fade-in">
        {/* Header */}
        <div>
          <h1 className="font-display text-2xl font-bold text-text-primary">
            欢迎回来{user?.display_name ? `，${user.display_name}` : ''}
          </h1>
          <p className="mt-1 font-body text-sm text-text-muted">
            Enterprise RAG Knowledge Agent — 企业知识库智能问答平台
          </p>
        </div>

        {/* Stat cards */}
        <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          {statCards.map(({ key, icon: Icon, label, color, bg, link }) => (
            <div
              key={key}
              onClick={() => link && navigate(link)}
              className={`group rounded-panel border border-border bg-surface p-5 transition-all hover:border-accent/20 hover:bg-surface-raised ${
                link ? 'cursor-pointer' : ''
              }`}
            >
              <div className="flex items-center justify-between mb-3">
                <div className={`flex h-10 w-10 items-center justify-center rounded-xl ${bg} ring-1 ring-border`}>
                  <Icon size={20} className={color} />
                </div>
                {link && <ArrowUpRight size={14} className="text-text-muted opacity-0 transition-opacity group-hover:opacity-100" />}
              </div>
              <p className="font-display text-3xl font-bold text-text-primary tabular-nums">
                {stats ? (stats[key] ?? 0).toLocaleString() : '-'}
              </p>
              <p className="mt-1 font-mono text-[11px] uppercase tracking-wider text-text-muted">{label}</p>
            </div>
          ))}
        </div>

        {/* Recent activity grid */}
        <div className="grid gap-6 lg:grid-cols-2">
          {/* Recent documents */}
          <div className="rounded-panel border border-border bg-surface p-5">
            <div className="flex items-center gap-2 mb-4">
              <Database size={16} className="text-accent" />
              <h2 className="font-display text-sm font-semibold text-text-primary">最近文档</h2>
            </div>
            {stats?.recent_documents?.length ? (
              <div className="space-y-3">
                {stats.recent_documents.map((d) => (
                  <div key={d.id} className="flex items-center gap-3">
                    <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-accent-glow">
                      <FileText size={14} className="text-accent" />
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="truncate font-body text-sm text-text-primary">{d.filename}</p>
                      <p className="font-mono text-[10px] text-text-muted">{d.file_type} · {timeAgo(d.created_at)}</p>
                    </div>
                    <span className={`shrink-0 font-mono text-[10px] px-2 py-0.5 rounded-full ${
                      d.status === 'completed' ? 'bg-emerald-500/10 text-emerald-400' : 'bg-accent-glow text-accent'
                    }`}>
                      {d.status === 'completed' ? '就绪' : d.status}
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="py-4 text-center font-body text-xs text-text-muted">暂无文档</p>
            )}
          </div>

          {/* Recent conversations */}
          <div className="rounded-panel border border-border bg-surface p-5">
            <div className="flex items-center gap-2 mb-4">
              <MessagesSquare size={16} className="text-blue-400" />
              <h2 className="font-display text-sm font-semibold text-text-primary">最近对话</h2>
            </div>
            {stats?.recent_conversations?.length ? (
              <div className="space-y-3">
                {stats.recent_conversations.map((c) => (
                  <div key={c.id} className="flex items-center gap-3">
                    <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-blue-500/10">
                      <MessageSquare size={14} className="text-blue-400" />
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="truncate font-body text-sm text-text-primary">{c.title}</p>
                      <p className="font-mono text-[10px] text-text-muted">{c.message_count} 条消息 · {timeAgo(c.updated_at)}</p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="py-4 text-center font-body text-xs text-text-muted">暂无对话</p>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
