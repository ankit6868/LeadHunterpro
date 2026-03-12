'use client'

import { useRef, useEffect } from 'react'
import { CheckCircle, XCircle, Loader2, Zap } from 'lucide-react'
import type { RunEvent } from '@/lib/api'

function getStyle(type: string): { color: string; icon: React.ReactNode } {
  if (type === 'complete')      return { color: '#10b981', icon: <CheckCircle size={13} /> }
  if (type === 'error')         return { color: '#ef4444', icon: <XCircle size={13} /> }
  if (type === 'warning')       return { color: '#f59e0b', icon: <span>⚠</span> }
  if (type === 'agent_result')  return { color: '#a5b4fc', icon: <CheckCircle size={13} /> }
  if (type === 'agent_start')   return { color: '#60a5fa', icon: <Loader2 size={13} style={{ animation: 'spin 1s linear infinite' }} /> }
  if (type === 'agent_error')   return { color: '#fb923c', icon: <XCircle size={13} /> }
  return { color: '#64748b', icon: <span style={{ fontSize: 10 }}>›</span> }
}

const SOURCE_DOTS: Record<string, string> = {
  linkedin: '#0ea5e9',
  crunchbase: '#f97316',
  techcrunch: '#22c55e',
  claude: '#8b5cf6',
  system: '#64748b',
}

export default function LiveFeed({ events, isRunning }: { events: RunEvent[]; isRunning: boolean }) {
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [events])

  return (
    <div style={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 16, overflow: 'hidden' }}>
      {/* Header */}
      <div style={{ padding: '14px 20px', borderBottom: '1px solid var(--border)', display: 'flex', alignItems: 'center', gap: 10 }}>
        <Zap size={14} color="#6366f1" />
        <span style={{ fontSize: 13, fontWeight: 700, color: '#f1f5f9' }}>Agent Activity</span>
        <div style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: 6 }}>
          <div style={{
            width: 7, height: 7, borderRadius: '50%',
            background: isRunning ? '#10b981' : '#475569',
            boxShadow: isRunning ? '0 0 8px #10b981' : 'none',
            animation: isRunning ? 'pulse 1.5s ease-in-out infinite' : 'none',
          }} />
          <span style={{ fontSize: 11, color: isRunning ? '#10b981' : '#475569', fontWeight: 700 }}>
            {isRunning ? 'SCANNING' : 'DONE'}
          </span>
        </div>
      </div>

      {/* Terminal */}
      <div style={{
        background: '#060d1a', minHeight: 200, maxHeight: 300, overflowY: 'auto',
        padding: '14px 18px',
        fontFamily: "'DM Mono', 'Fira Code', 'SF Mono', monospace",
        fontSize: 12,
      }}>
        {events.length === 0 ? (
          <div style={{ color: '#334155', display: 'flex', alignItems: 'center', gap: 8 }}>
            <span style={{ color: '#3b82f6' }}>$</span>
            <span style={{ animation: 'blink 1.2s infinite', color: '#10b981' }}>▋</span>
            <span>Initializing TinyFish agents...</span>
          </div>
        ) : (
          events.map((event, i) => {
            const s = getStyle(event.type)
            return (
              <div key={i} style={{
                display: 'flex', alignItems: 'flex-start', gap: 9,
                padding: '5px 0',
                borderBottom: i < events.length - 1 ? '1px solid rgba(255,255,255,0.03)' : 'none',
                animation: 'fadeUp 0.2s ease-out',
              }}>
                <span style={{ color: '#334155', minWidth: 20, fontSize: 10, paddingTop: 1 }}>
                  {String(i + 1).padStart(2, '0')}
                </span>
                <span style={{ color: s.color, paddingTop: 1, flexShrink: 0 }}>{s.icon}</span>
                <span style={{ color: '#94a3b8', flex: 1, lineHeight: 1.5 }}>{event.message}</span>
                {event.count !== undefined && (
                  <span style={{ color: '#10b981', fontWeight: 700, marginLeft: 8 }}>+{event.count}</span>
                )}
              </div>
            )
          })
        )}

        {isRunning && (
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, paddingTop: 8, color: '#334155' }}>
            <span style={{ color: '#3b82f6' }}>$</span>
            <span style={{ color: '#10b981', animation: 'blink 1.2s infinite' }}>▋</span>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Source status bar */}
      <div style={{ padding: '12px 20px', borderTop: '1px solid var(--border)', display: 'flex', gap: 16 }}>
        {(['linkedin', 'crunchbase', 'techcrunch'] as const).map(src => {
          const active = events.some(e => e.source === src)
          const done   = events.some(e => e.source === src && e.type === 'agent_result')
          const errored = events.some(e => e.source === src && e.type === 'agent_error')
          const color = errored ? '#ef4444' : done ? SOURCE_DOTS[src] : active ? SOURCE_DOTS[src] : '#334155'
          return (
            <div key={src} style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
              <div style={{
                width: 7, height: 7, borderRadius: '50%', background: color,
                boxShadow: (active && !done && !errored) ? `0 0 8px ${color}` : 'none',
                animation: (active && !done && !errored && isRunning) ? 'pulse 1.5s infinite' : 'none',
              }} />
              <span style={{ fontSize: 12, color: active ? color : '#334155', fontWeight: 600, textTransform: 'capitalize' }}>{src}</span>
              {errored && <span style={{ fontSize: 10, color: '#ef4444' }}>(failed)</span>}
            </div>
          )
        })}
      </div>

      <style>{`
        @keyframes blink { 0%,100%{opacity:1} 50%{opacity:0} }
        @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.3} }
        @keyframes fadeUp { from{opacity:0;transform:translateY(4px)} to{opacity:1;transform:translateY(0)} }
        @keyframes spin { to{transform:rotate(360deg)} }
      `}</style>
    </div>
  )
}
