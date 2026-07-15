import { useState, useEffect, useCallback } from 'react'
import { api } from '../lib/api'
import { useAuth } from '../contexts/AuthContext'
import { Upload, FileText, Search, Trash2, AlertTriangle, CheckCircle, Clock, XCircle, Database } from 'lucide-react'

interface DocRecord {
  id: number
  filename: string
  file_type: string
  file_size: number | null
  chunk_count: number | null
  status: string
  uploaded_by: number | null
  created_at: string | null
}

const statusConfig: Record<string, { icon: typeof CheckCircle; label: string; className: string }> = {
  completed: { icon: CheckCircle, label: '已完成', className: 'text-success' },
  processing: { icon: Clock, label: '处理中', className: 'text-accent' },
  uploading: { icon: Clock, label: '上传中', className: 'text-accent' },
  failed: { icon: XCircle, label: '失败', className: 'text-danger' },
}

function formatSize(bytes: number | null): string {
  if (!bytes) return '-'
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

function formatDate(iso: string | null): string {
  if (!iso) return '-'
  return new Date(iso).toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

export function DocumentsPage() {
  const { user } = useAuth()
  const isAdmin = user?.role === 'admin'

  const [docs, setDocs] = useState<DocRecord[]>([])
  const [loading, setLoading] = useState(true)
  const [keyword, setKeyword] = useState('')
  const [uploading, setUploading] = useState(false)
  const [dragOver, setDragOver] = useState(false)
  const [error, setError] = useState('')
  const [deleteConfirm, setDeleteConfirm] = useState<DocRecord | null>(null)

  // Load documents
  const loadDocs = useCallback(async () => {
    try {
      const res = await api<DocRecord[]>(`/documents${keyword ? `?keyword=${encodeURIComponent(keyword)}` : ''}`)
      setDocs(res)
    } catch { /* ignore */ }
    finally { setLoading(false) }
  }, [keyword])

  useEffect(() => { loadDocs() }, [loadDocs])

  // Upload
  const uploadFile = async (file: File) => {
    if (!isAdmin) { setError('仅管理员可上传'); return }
    setError('')
    setUploading(true)
    try {
      const form = new FormData()
      form.append('file', file)
      await api('/upload', { method: 'POST', body: form })
      loadDocs()
    } catch (err) {
      setError(err instanceof Error ? err.message : '上传失败')
    } finally { setUploading(false) }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault(); setDragOver(false)
    const file = e.dataTransfer.files?.[0]
    if (file) uploadFile(file)
  }

  // Delete
  const handleDelete = async (doc: DocRecord) => {
    try {
      await api(`/documents/${doc.id}`, { method: 'DELETE' })
      setDocs((prev) => prev.filter((d) => d.id !== doc.id))
    } catch (err) {
      setError(err instanceof Error ? err.message : '删除失败')
    }
    setDeleteConfirm(null)
  }

  return (
    <div className="flex h-full flex-col overflow-y-auto p-6">
      <div className="mx-auto w-full max-w-4xl space-y-6 animate-fade-in">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="font-display text-2xl font-bold text-text-primary">知识库文档</h1>
            <p className="mt-1 font-body text-sm text-text-muted">
              {docs.length} 个文档 · 上传 PDF、DOCX、TXT
            </p>
          </div>
        </div>

        {/* Upload zone (admin only) */}
        {isAdmin && (
          <div
            onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
            onDragLeave={() => setDragOver(false)}
            onDrop={handleDrop}
            onClick={() => document.getElementById('file-upload')?.click()}
            className={`group cursor-pointer rounded-panel border-2 border-dashed p-8 text-center transition-all ${
              dragOver ? 'border-accent bg-accent-glow' : 'border-border hover:border-accent/40 hover:bg-surface'
            }`}
          >
            <input
              id="file-upload"
              type="file"
              accept=".pdf,.docx,.txt"
              onChange={(e) => { const f = e.target.files?.[0]; if (f) uploadFile(f); (e.target as HTMLInputElement).value = '' }}
              className="hidden"
            />
            {uploading ? (
              <div className="space-y-2">
                <div className="mx-auto h-10 w-10 animate-spin rounded-full border-2 border-accent/30 border-t-accent" />
                <p className="font-display text-sm font-medium text-text-secondary">解析文档中...</p>
              </div>
            ) : (
              <div className="space-y-2">
                <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl bg-accent-glow ring-1 ring-accent/30 group-hover:scale-105 transition-transform">
                  <Upload size={22} className="text-accent" />
                </div>
                <p className="font-display text-sm font-medium text-text-secondary">拖拽或点击上传文档</p>
                <p className="font-mono text-xs text-text-muted">PDF · DOCX · TXT</p>
              </div>
            )}
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="flex items-center gap-3 rounded-panel border border-danger/30 bg-danger-glow px-5 py-3">
            <AlertTriangle size={16} className="text-danger shrink-0" />
            <span className="font-mono text-xs text-danger">{error}</span>
            <button onClick={() => setError('')} className="ml-auto text-text-muted hover:text-text-primary">
              <XCircle size={14} />
            </button>
          </div>
        )}

        {/* Search */}
        <div className="relative">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-text-muted" />
          <input
            type="text"
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
            placeholder="搜索文档..."
            className="w-full rounded-input border border-border bg-surface py-2.5 pl-10 pr-4 font-body text-sm text-text-primary outline-none transition-colors focus:border-accent/50 focus:ring-2 focus:ring-accent-glow"
          />
        </div>

        {/* Document table */}
        {loading ? (
          <div className="flex justify-center py-12">
            <span className="inline-block h-5 w-5 animate-spin rounded-full border-2 border-accent/30 border-t-accent" />
          </div>
        ) : docs.length === 0 ? (
          <div className="py-16 text-center">
            <Database size={40} className="mx-auto text-text-muted/40" />
            <p className="mt-4 font-body text-sm text-text-muted">
              {keyword ? '没有匹配的文档' : '暂无文档，上传第一个文档开始构建知识库'}
            </p>
          </div>
        ) : (
          <div className="overflow-hidden rounded-panel border border-border">
            <table className="w-full">
              <thead>
                <tr className="border-b border-border bg-surface">
                  <th className="px-5 py-3 text-left font-mono text-[10px] font-medium uppercase tracking-wider text-text-muted">文档</th>
                  <th className="px-5 py-3 text-left font-mono text-[10px] font-medium uppercase tracking-wider text-text-muted hidden sm:table-cell">类型</th>
                  <th className="px-5 py-3 text-right font-mono text-[10px] font-medium uppercase tracking-wider text-text-muted hidden md:table-cell">大小</th>
                  <th className="px-5 py-3 text-right font-mono text-[10px] font-medium uppercase tracking-wider text-text-muted">Chunks</th>
                  <th className="px-5 py-3 text-center font-mono text-[10px] font-medium uppercase tracking-wider text-text-muted hidden sm:table-cell">状态</th>
                  <th className="px-5 py-3 text-right font-mono text-[10px] font-medium uppercase tracking-wider text-text-muted hidden lg:table-cell">时间</th>
                  {isAdmin && <th className="px-5 py-3 w-10" />}
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {docs.map((doc) => {
                  const st = statusConfig[doc.status] || statusConfig.completed
                  const StatusIcon = st.icon
                  return (
                    <tr key={doc.id} className="transition-colors hover:bg-surface-raised/50">
                      <td className="px-5 py-3.5">
                        <div className="flex items-center gap-3">
                          <FileText size={16} className="text-accent shrink-0" />
                          <span className="font-body text-sm text-text-primary truncate max-w-[200px]">{doc.filename}</span>
                        </div>
                      </td>
                      <td className="px-5 py-3.5 hidden sm:table-cell">
                        <span className="font-mono text-[11px] uppercase text-text-muted">{doc.file_type}</span>
                      </td>
                      <td className="px-5 py-3.5 text-right hidden md:table-cell">
                        <span className="font-mono text-xs text-text-secondary">{formatSize(doc.file_size)}</span>
                      </td>
                      <td className="px-5 py-3.5 text-right">
                        <span className="font-mono text-xs text-text-secondary">{doc.chunk_count ?? '-'}</span>
                      </td>
                      <td className="px-5 py-3.5 hidden sm:table-cell">
                        <div className="flex items-center justify-center gap-1.5">
                          <StatusIcon size={14} className={st.className} />
                          <span className={`font-mono text-[10px] ${st.className}`}>{st.label}</span>
                        </div>
                      </td>
                      <td className="px-5 py-3.5 text-right hidden lg:table-cell">
                        <span className="font-mono text-xs text-text-muted">{formatDate(doc.created_at)}</span>
                      </td>
                      {isAdmin && (
                        <td className="px-2 py-3.5">
                          <button
                            onClick={() => setDeleteConfirm(doc)}
                            className="flex h-7 w-7 items-center justify-center rounded text-text-muted opacity-0 group-hover:opacity-100 hover:bg-danger-glow hover:text-danger transition-all"
                            title="删除"
                          >
                            <Trash2 size={14} />
                          </button>
                        </td>
                      )}
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Delete confirmation modal */}
      {deleteConfirm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-base/80 backdrop-blur-sm" onClick={() => setDeleteConfirm(null)}>
          <div className="w-full max-w-sm rounded-panel border border-border bg-surface p-6 shadow-2xl animate-fade-in" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center gap-3 mb-4">
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-danger-glow">
                <AlertTriangle size={20} className="text-danger" />
              </div>
              <div>
                <h3 className="font-display text-sm font-semibold text-text-primary">确认删除</h3>
                <p className="font-body text-xs text-text-muted">此操作不可撤销</p>
              </div>
            </div>
            <p className="mb-5 font-mono text-xs text-text-secondary truncate">{deleteConfirm.filename}</p>
            <div className="flex gap-3">
              <button onClick={() => setDeleteConfirm(null)} className="flex-1 rounded-input border border-border py-2 font-body text-sm text-text-secondary hover:bg-surface-raised transition-colors">
                取消
              </button>
              <button onClick={() => handleDelete(deleteConfirm)} className="flex-1 rounded-input bg-danger py-2 font-body text-sm font-medium text-white hover:bg-danger/90 transition-colors">
                删除
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
