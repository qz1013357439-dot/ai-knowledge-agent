import { useState, type FormEvent } from 'react'
import { useNavigate, Navigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { Key, User, Shield } from 'lucide-react'

export function LoginPage() {
  const { user, loading, login } = useAuth()
  const navigate = useNavigate()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  if (loading) return null
  if (user) return <Navigate to="/chat" replace />

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    if (!username || !password) {
      setError('请输入用户名和密码')
      return
    }
    setError('')
    setSubmitting(true)
    try {
      await login(username, password)
      navigate('/chat')
    } catch (err) {
      setError(err instanceof Error ? err.message : '登录失败')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="flex h-screen bg-base">
      {/* ── Left: Brand ── */}
      <div className="relative hidden w-[42%] flex-col justify-between overflow-hidden bg-surface p-12 lg:flex">
        {/* Ambient glow */}
        <div className="pointer-events-none absolute -top-40 -left-40 h-[600px] w-[600px] rounded-full bg-accent/5 blur-[120px]" />

        <div className="relative z-10">
          <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-xl bg-accent-glow ring-1 ring-accent/40">
            <Shield size={24} className="text-accent" />
          </div>
          <h1 className="mt-8 font-display text-4xl font-bold leading-tight text-text-primary">
            Enterprise
            <br />
            <span className="text-accent">RAG</span> Agent
          </h1>
          <p className="mt-4 max-w-sm font-body text-base leading-relaxed text-text-secondary">
            企业级知识库智能问答平台。上传文档，构建私有知识库，AI Agent 精准回答。
          </p>
        </div>

        <div className="relative z-10">
          <div className="flex gap-6 font-mono text-xs text-text-muted">
            <span>DeepSeek V4</span>
            <span className="text-border">|</span>
            <span>FAISS Vector</span>
            <span className="text-border">|</span>
            <span>LangGraph</span>
          </div>
        </div>
      </div>

      {/* ── Right: Login Form ── */}
      <div className="flex flex-1 items-center justify-center p-8">
        <div className="w-full max-w-[380px] animate-slide-up">
          {/* Mobile logo */}
          <div className="mb-10 flex items-center gap-3 lg:hidden">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-accent-glow ring-1 ring-accent/30">
              <Shield size={20} className="text-accent" />
            </div>
            <span className="font-display text-lg font-bold text-text-primary">
              Enterprise RAG
            </span>
          </div>

          <h2 className="font-display text-2xl font-semibold text-text-primary">
            登录
          </h2>
          <p className="mt-1 font-body text-sm text-text-muted">
            使用管理员账号登录以管理知识库
          </p>

          <form onSubmit={handleSubmit} className="mt-8 space-y-5">
            {/* Username */}
            <div className="space-y-2">
              <label className="font-mono text-[11px] font-medium uppercase tracking-wider text-text-muted">
                用户名
              </label>
              <div className="relative">
                <User
                  size={16}
                  className="absolute left-3 top-1/2 -translate-y-1/2 text-text-muted"
                />
                <input
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  placeholder="admin"
                  className="w-full rounded-input border border-border bg-surface px-4 py-2.5 pl-10 font-body text-sm text-text-primary placeholder:text-text-muted outline-none transition-colors focus:border-accent/50 focus:ring-2 focus:ring-accent-glow"
                />
              </div>
            </div>

            {/* Password */}
            <div className="space-y-2">
              <label className="font-mono text-[11px] font-medium uppercase tracking-wider text-text-muted">
                密码
              </label>
              <div className="relative">
                <Key
                  size={16}
                  className="absolute left-3 top-1/2 -translate-y-1/2 text-text-muted"
                />
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full rounded-input border border-border bg-surface px-4 py-2.5 pl-10 font-body text-sm text-text-primary placeholder:text-text-muted outline-none transition-colors focus:border-accent/50 focus:ring-2 focus:ring-accent-glow"
                />
              </div>
            </div>

            {/* Error */}
            {error && (
              <div className="rounded-input border border-danger/30 bg-danger-glow px-4 py-2.5 font-mono text-xs text-danger">
                {error}
              </div>
            )}

            {/* Submit */}
            <button
              type="submit"
              disabled={submitting}
              className="mt-2 flex w-full items-center justify-center gap-2 rounded-input bg-accent py-2.5 font-display text-sm font-semibold text-accent-foreground transition-all hover:bg-accent/90 active:scale-[0.98] disabled:opacity-50"
            >
              {submitting ? (
                <>
                  <span className="inline-block h-3 w-3 animate-spin rounded-full border-2 border-accent-foreground/30 border-t-accent-foreground" />
                  验证中...
                </>
              ) : (
                '登录'
              )}
            </button>
          </form>

          <p className="mt-8 text-center font-mono text-[10px] text-text-muted">
            默认账号: admin / admin123
          </p>
        </div>
      </div>
    </div>
  )
}
