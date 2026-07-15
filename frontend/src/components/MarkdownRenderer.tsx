import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Copy, Check } from 'lucide-react'
import { useState, Suspense, lazy, type ComponentProps } from 'react'

// ── Lazy‑loaded syntax highlighter (heavy ~800 KB) ──
const SyntaxHighlighter = lazy(() =>
  import('react-syntax-highlighter').then((m) => ({
    default: m.Prism,
  }))
)

// Preload the One Dark theme (tiny CSS file)
const oneDarkPromise = import('react-syntax-highlighter/dist/esm/styles/prism/one-dark')
let oneDarkStyle: object | null = null
oneDarkPromise.then(m => { oneDarkStyle = m.default ?? m })

function HighlightedCode({ language, code }: { language: string; code: string }) {
  const [copied, setCopied] = useState(false)
  const style = oneDarkStyle
  const lang = language || 'text'

  const handleCopy = () => {
    navigator.clipboard.writeText(code)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="group relative my-3 overflow-hidden rounded-lg border border-border">
      <div className="flex items-center justify-between bg-surface-raised px-4 py-2">
        <span className="font-mono text-[10px] font-medium uppercase tracking-wider text-text-muted">
          {lang}
        </span>
        <button
          onClick={handleCopy}
          className="flex items-center gap-1.5 font-mono text-[10px] text-text-muted opacity-0 transition-opacity group-hover:opacity-100 hover:text-text-primary"
        >
          {copied ? (
            <>
              <Check size={12} className="text-success" /> Copied
            </>
          ) : (
            <>
              <Copy size={12} /> Copy
            </>
          )}
        </button>
      </div>
      <Suspense
        fallback={
          <pre className="m-0 overflow-x-auto bg-[#0d0d10] p-4 font-mono text-[13px] leading-relaxed text-text-secondary">
            {code}
          </pre>
        }
      >
        <SyntaxHighlighter
          style={style}
          language={lang}
          PreTag="div"
          customStyle={{
            margin: 0,
            borderRadius: 0,
            background: '#0d0d10',
            padding: '1rem',
            fontSize: '13px',
            lineHeight: '1.6',
          }}
        >
          {code}
        </SyntaxHighlighter>
      </Suspense>
    </div>
  )
}

function CodeBlock({ className, children, ...props }: ComponentProps<'code'>) {
  const match = /language-(\w+)/.exec(className || '')
  const code = String(children).replace(/\n$/, '')

  // Inline code
  if (!match && !String(children).includes('\n')) {
    return (
      <code
        className="rounded bg-surface-raised px-1.5 py-0.5 font-mono text-xs text-accent"
        {...props}
      >
        {children}
      </code>
    )
  }

  return <HighlightedCode language={match ? match[1] : 'text'} code={code} />
}

export function MarkdownRenderer({ content }: { content: string }) {
  return (
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      components={{
        code: CodeBlock,
        h1: ({ children }) => (
          <h1 className="mt-4 mb-2 font-display text-lg font-bold text-text-primary first:mt-0">{children}</h1>
        ),
        h2: ({ children }) => (
          <h2 className="mt-3 mb-2 font-display text-base font-semibold text-text-primary first:mt-0">{children}</h2>
        ),
        h3: ({ children }) => (
          <h3 className="mt-3 mb-1.5 font-display text-sm font-semibold text-text-primary first:mt-0">{children}</h3>
        ),
        a: ({ href, children }) => (
          <a href={href} target="_blank" rel="noopener" className="text-accent underline underline-offset-2 hover:text-accent/80">
            {children}
          </a>
        ),
        ul: ({ children }) => <ul className="mt-2 mb-2 list-disc space-y-1 pl-5">{children}</ul>,
        ol: ({ children }) => <ol className="mt-2 mb-2 list-decimal space-y-1 pl-5">{children}</ol>,
        li: ({ children }) => <li className="text-sm leading-relaxed text-text-secondary">{children}</li>,
        table: ({ children }) => (
          <div className="my-3 overflow-x-auto rounded-lg border border-border">
            <table className="min-w-full text-sm">{children}</table>
          </div>
        ),
        thead: ({ children }) => <thead className="bg-surface-raised">{children}</thead>,
        th: ({ children }) => (
          <th className="px-4 py-2 text-left font-mono text-[11px] font-medium uppercase tracking-wider text-text-secondary">{children}</th>
        ),
        td: ({ children }) => (
          <td className="border-t border-border px-4 py-2 text-text-secondary">{children}</td>
        ),
        blockquote: ({ children }) => (
          <blockquote className="my-3 border-l-2 border-accent/50 pl-4 italic text-text-muted">{children}</blockquote>
        ),
        p: ({ children }) => <p className="my-2 text-sm leading-relaxed first:mt-0 last:mb-0">{children}</p>,
        strong: ({ children }) => <strong className="font-semibold text-text-primary">{children}</strong>,
        hr: () => <hr className="my-4 border-border" />,
      }}
    >
      {content}
    </ReactMarkdown>
  )
}
