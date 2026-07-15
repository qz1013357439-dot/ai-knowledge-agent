import { useState, useEffect } from 'react'
import { Settings, Cpu, Thermometer, Hash, Save } from 'lucide-react'

const MODEL_OPTIONS = [
  { value: 'deepseek-v4-pro', label: 'DeepSeek V4 Pro', desc: '最新旗舰，综合能力最强' },
  { value: 'deepseek-chat', label: 'DeepSeek Chat', desc: '通用对话，性价比高' },
  { value: 'deepseek-reasoner', label: 'DeepSeek Reasoner', desc: '推理增强，擅长逻辑分析' },
]

interface ModelSettings {
  model: string
  temperature: number
  topP: number
  maxTokens: number
}

const defaults: ModelSettings = { model: 'deepseek-v4-pro', temperature: 0.7, topP: 0.9, maxTokens: 2048 }

function loadSettings(): ModelSettings {
  try {
    const raw = localStorage.getItem('rag-model-settings')
    if (raw) return { ...defaults, ...JSON.parse(raw) }
  } catch { /* ignore */ }
  return { ...defaults }
}

function saveSettings(s: ModelSettings) {
  localStorage.setItem('rag-model-settings', JSON.stringify(s))
}

export function SettingsPage() {
  const [settings, setSettings] = useState<ModelSettings>(loadSettings)
  const [saved, setSaved] = useState(false)

  useEffect(() => { saveSettings(settings) }, [settings])

  const handleSave = () => {
    saveSettings(settings)
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  const update = (key: keyof ModelSettings, value: number | string) => {
    setSettings((prev) => ({ ...prev, [key]: value }))
  }

  return (
    <div className="flex h-full flex-col overflow-y-auto p-6">
      <div className="mx-auto w-full max-w-2xl space-y-8 animate-fade-in">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="font-display text-2xl font-bold text-text-primary">设置</h1>
            <p className="mt-1 font-body text-sm text-text-muted">
              LLM 模型参数配置
            </p>
          </div>
          <button
            onClick={handleSave}
            className="flex items-center gap-2 rounded-input bg-accent px-4 py-2 font-body text-sm font-medium text-accent-foreground transition-all hover:bg-accent/90 active:scale-95"
          >
            {saved ? (
              <>已保存</>
            ) : (
              <>
                <Save size={14} /> 保存
              </>
            )}
          </button>
        </div>

        {/* Model selector */}
        <div className="rounded-panel border border-border bg-surface p-5 space-y-4">
          <div className="flex items-center gap-3">
            <Cpu size={18} className="text-accent" />
            <div>
              <p className="font-display text-sm font-semibold text-text-primary">模型选择</p>
              <p className="font-mono text-xs text-text-muted">切换不同的大语言模型（切换后首次提问需重建 Agent）</p>
            </div>
          </div>
          <div className="grid gap-2">
            {MODEL_OPTIONS.map((opt) => (
              <label
                key={opt.value}
                className={`flex cursor-pointer items-start gap-3 rounded-input border p-3 transition-colors ${
                  settings.model === opt.value
                    ? 'border-accent/50 bg-accent-glow'
                    : 'border-border hover:bg-surface-raised'
                }`}
              >
                <input
                  type="radio"
                  name="model"
                  value={opt.value}
                  checked={settings.model === opt.value}
                  onChange={() => update('model', opt.value)}
                  className="mt-0.5 accent-accent"
                />
                <div>
                  <p className="font-display text-sm font-medium text-text-primary">{opt.label}</p>
                  <p className="font-mono text-[11px] text-text-muted">{opt.value} — {opt.desc}</p>
                </div>
              </label>
            ))}
          </div>
        </div>

        {/* Temperature */}
        <div className="rounded-panel border border-border bg-surface p-5 space-y-4">
          <div className="flex items-center gap-3">
            <Thermometer size={18} className="text-accent" />
            <div>
              <p className="font-display text-sm font-semibold text-text-primary">Temperature</p>
              <p className="font-mono text-xs text-text-muted">控制回复的随机性和创造性</p>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <input
              type="range"
              min="0"
              max="2"
              step="0.1"
              value={settings.temperature}
              onChange={(e) => update('temperature', parseFloat(e.target.value))}
              className="flex-1 accent-accent"
            />
            <span className="w-12 text-right font-mono text-sm text-text-primary tabular-nums">
              {settings.temperature.toFixed(1)}
            </span>
          </div>
          <div className="flex justify-between font-mono text-[10px] text-text-muted">
            <span>精确 0</span>
            <span>平衡 1.0</span>
            <span>创造 2.0</span>
          </div>
        </div>

        {/* Top P */}
        <div className="rounded-panel border border-border bg-surface p-5 space-y-4">
          <div className="flex items-center gap-3">
            <Hash size={18} className="text-accent" />
            <div>
              <p className="font-display text-sm font-semibold text-text-primary">Top P</p>
              <p className="font-mono text-xs text-text-muted">Nucleus sampling 概率阈值</p>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <input
              type="range"
              min="0"
              max="1"
              step="0.05"
              value={settings.topP}
              onChange={(e) => update('topP', parseFloat(e.target.value))}
              className="flex-1 accent-accent"
            />
            <span className="w-12 text-right font-mono text-sm text-text-primary tabular-nums">
              {settings.topP.toFixed(2)}
            </span>
          </div>
          <div className="flex justify-between font-mono text-[10px] text-text-muted">
            <span>保守 0</span>
            <span>默认 0.9</span>
            <span>多样 1.0</span>
          </div>
        </div>

        {/* Max Tokens */}
        <div className="rounded-panel border border-border bg-surface p-5 space-y-4">
          <div className="flex items-center gap-3">
            <Settings size={18} className="text-accent" />
            <div>
              <p className="font-display text-sm font-semibold text-text-primary">最大输出长度</p>
              <p className="font-mono text-xs text-text-muted">单次回复最大 Token 数</p>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <input
              type="range"
              min="256"
              max="8192"
              step="256"
              value={settings.maxTokens}
              onChange={(e) => update('maxTokens', parseInt(e.target.value))}
              className="flex-1 accent-accent"
            />
            <span className="w-16 text-right font-mono text-sm text-text-primary tabular-nums">
              {settings.maxTokens.toLocaleString()}
            </span>
          </div>
          <div className="flex justify-between font-mono text-[10px] text-text-muted">
            <span>简短 256</span>
            <span>标准 2048</span>
            <span>长文 8192</span>
          </div>
        </div>

        <p className="text-center font-mono text-[10px] text-text-muted/60 pb-4">
          设置保存在本地浏览器，后续版本将同步到后端
        </p>
      </div>
    </div>
  )
}
