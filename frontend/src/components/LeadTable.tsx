'use client'

import { useState } from 'react'
import { Mail, Download, Copy, Check, TrendingUp, Briefcase, Newspaper, Globe, Package, ChevronDown, ChevronUp } from 'lucide-react'
import { exportCSV, type Lead } from '@/lib/api'

const SIGNAL_CONFIG: Record<string, { label: string; color: string; bg: string; Icon: typeof Briefcase }> = {
  hiring:         { label: 'Hiring',        color: '#0ea5e9', bg: 'rgba(14,165,233,0.1)',  Icon: Briefcase  },
  funding:        { label: 'Funding',       color: '#f97316', bg: 'rgba(249,115,22,0.1)', Icon: TrendingUp },
  product_launch: { label: 'Product Launch',color: '#22c55e', bg: 'rgba(34,197,94,0.1)',  Icon: Newspaper  },
  expansion:      { label: 'Expansion',     color: '#a855f7', bg: 'rgba(168,85,247,0.1)', Icon: Globe      },
  new_product:    { label: 'New Product',   color: '#ec4899', bg: 'rgba(236,72,153,0.1)', Icon: Package    },
}

function ScoreBadge({ score }: { score: number }) {
  const color = score >= 75 ? '#10b981' : score >= 55 ? '#f59e0b' : '#64748b'
  return (
    <span style={{
      display: 'inline-flex', alignItems: 'center',
      background: `${color}20`, border: `1px solid ${color}40`,
      borderRadius: 6, padding: '3px 8px',
      fontSize: 12, fontWeight: 700, color,
    }}>
      {score}
    </span>
  )
}

function EmailPanel({ lead, onClose }: { lead: Lead; onClose: () => void }) {
  const [subjectEdit, setSubjectEdit] = useState(lead.email_draft?.subject || '')
  const [bodyEdit, setBodyEdit]       = useState(lead.email_draft?.body    || '')
  const [copied, setCopied]           = useState(false)

  function copy() {
    navigator.clipboard.writeText(`Subject: ${subjectEdit}\n\n${bodyEdit}`)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const sig = SIGNAL_CONFIG[lead.signal_type as keyof typeof SIGNAL_CONFIG] || SIGNAL_CONFIG.product_launch

  return (
    <div style={{
      position: 'fixed', inset: 0, zIndex: 200,
      display: 'flex', alignItems: 'flex-start', justifyContent: 'flex-end',
      background: 'rgba(0,0,0,0.5)',
    }} onClick={onClose}>
      <div onClick={e => e.stopPropagation()} style={{
        width: 460, height: '100vh', overflowY: 'auto',
        background: 'var(--surface)', borderLeft: '1px solid var(--border)',
        display: 'flex', flexDirection: 'column',
        animation: 'slideInRight 0.2s ease-out',
      }}>
        {/* Header */}
        <div style={{ padding: '20px 24px', borderBottom: '1px solid var(--border)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
            <div>
              <div style={{ fontWeight: 700, fontSize: 17, color: '#f1f5f9', marginBottom: 6 }}>{lead.company_name}</div>
              <div style={{ display: 'inline-flex', alignItems: 'center', gap: 6, background: sig.bg, borderRadius: 6, padding: '3px 10px' }}>
                <sig.Icon size={12} color={sig.color} />
                <span style={{ fontSize: 12, color: sig.color, fontWeight: 600 }}>{sig.label}</span>
              </div>
            </div>
            <button onClick={onClose} style={{ background: 'none', border: 'none', color: 'var(--text-muted)', fontSize: 20, lineHeight: 1, padding: 4 }}>×</button>
          </div>
        </div>

        {/* Signal */}
        <div style={{ padding: '16px 24px', borderBottom: '1px solid var(--border)', background: `${sig.color}06` }}>
          <div style={{ fontSize: 10, fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: 6 }}>Buying Signal</div>
          <p style={{ fontSize: 13, color: 'var(--text)', lineHeight: 1.6 }}>{lead.signal_text}</p>
          <div style={{ marginTop: 10, display: 'flex', alignItems: 'center', gap: 8 }}>
            <ScoreBadge score={lead.score} />
            <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>signal score</span>
            {lead.signal_count > 1 && (
              <span style={{ fontSize: 11, color: '#a5b4fc', background: 'rgba(99,102,241,0.15)', padding: '2px 8px', borderRadius: 20, border: '1px solid rgba(99,102,241,0.3)' }}>
                {lead.signal_count} signals
              </span>
            )}
          </div>
        </div>

        {/* Email editor */}
        <div style={{ flex: 1, padding: '20px 24px', display: 'flex', flexDirection: 'column', gap: 16 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <Mail size={15} color="#8b5cf6" />
            <span style={{ fontWeight: 700, fontSize: 14, color: '#f1f5f9' }}>Personalized Email</span>
            <span style={{ marginLeft: 'auto', fontSize: 10, color: '#a78bfa', background: 'rgba(139,92,246,0.1)', padding: '2px 8px', borderRadius: 4, border: '1px solid rgba(139,92,246,0.25)' }}>
              OpenRouter AI · Editable
            </span>
          </div>

          <div>
            <div style={{ fontSize: 10, fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: 6 }}>Subject</div>
            <input
              value={subjectEdit}
              onChange={e => setSubjectEdit(e.target.value)}
              style={{
                width: '100%', background: 'var(--surface-2)', border: '1px solid var(--border-2)',
                borderRadius: 8, padding: '9px 12px', fontSize: 14, fontWeight: 600, color: '#f1f5f9',
              }}
            />
          </div>

          <div style={{ flex: 1 }}>
            <div style={{ fontSize: 10, fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: 6 }}>Body</div>
            <textarea
              value={bodyEdit}
              onChange={e => setBodyEdit(e.target.value)}
              rows={8}
              style={{
                width: '100%', background: 'var(--surface-2)', border: '1px solid var(--border-2)',
                borderRadius: 8, padding: '12px', fontSize: 13, color: 'var(--text)',
                lineHeight: 1.75, resize: 'vertical', minHeight: 180,
              }}
            />
          </div>

          <button onClick={copy} style={{
            display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8,
            padding: '11px', borderRadius: 10, border: '1px solid var(--border-2)',
            background: copied ? 'rgba(16,185,129,0.15)' : 'var(--surface-2)',
            color: copied ? '#10b981' : 'var(--text)',
            fontSize: 14, fontWeight: 600, transition: 'all 0.15s',
          }}>
            {copied ? <Check size={15} /> : <Copy size={15} />}
            {copied ? 'Copied to clipboard!' : 'Copy email'}
          </button>
        </div>
      </div>

    </div>
  )
}

export default function LeadTable({
  leads, runId, selectedLead, onSelect,
}: {
  leads: Lead[]
  runId: string
  selectedLead: Lead | null
  onSelect: (lead: Lead | null) => void
}) {
  const [sortBy, setSortBy] = useState<'score' | 'signal_type'>('score')

  const sorted = [...leads].sort((a, b) =>
    sortBy === 'score' ? b.score - a.score : a.signal_type.localeCompare(b.signal_type)
  )

  return (
    <>
      <div style={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 16, overflow: 'hidden' }}>
        {/* Header */}
        <div style={{ padding: '16px 20px', borderBottom: '1px solid var(--border)', display: 'flex', alignItems: 'center', gap: 12 }}>
          <div>
            <div style={{ fontWeight: 700, fontSize: 15, color: '#f1f5f9' }}>Leads Found</div>
            <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 2 }}>
              {leads.length} companies with active buying signals
            </div>
          </div>
          <div style={{ marginLeft: 'auto', display: 'flex', gap: 8 }}>
            <button
              onClick={() => setSortBy(s => s === 'score' ? 'signal_type' : 'score')}
              style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '7px 12px', borderRadius: 8, border: '1px solid var(--border-2)', background: 'var(--surface-2)', color: 'var(--text-muted)', fontSize: 12 }}
            >
              Sort: {sortBy === 'score' ? 'Score ↓' : 'Signal'}
            </button>
            <button
              onClick={() => exportCSV(leads, runId)}
              style={{ display: 'flex', alignItems: 'center', gap: 7, padding: '7px 14px', borderRadius: 8, border: '1px solid var(--border-2)', background: 'var(--surface-2)', color: 'var(--text)', fontSize: 13, fontWeight: 600 }}
            >
              <Download size={14} /> Export CSV
            </button>
          </div>
        </div>

        {/* Rows */}
        <div>
          {sorted.map((lead) => {
            const sig = SIGNAL_CONFIG[lead.signal_type as keyof typeof SIGNAL_CONFIG] || SIGNAL_CONFIG.product_launch
            const isSelected = selectedLead?.lead_id === lead.lead_id

            return (
              <div
                key={lead.lead_id}
                onClick={() => onSelect(isSelected ? null : lead)}
                style={{
                  padding: '14px 20px',
                  borderBottom: '1px solid var(--border)',
                  cursor: 'pointer',
                  background: isSelected ? 'rgba(99,102,241,0.06)' : 'transparent',
                  transition: 'background 0.15s',
                  display: 'flex', alignItems: 'flex-start', gap: 14,
                }}
                onMouseEnter={e => { if (!isSelected) (e.currentTarget as HTMLElement).style.background = 'rgba(255,255,255,0.02)' }}
                onMouseLeave={e => { if (!isSelected) (e.currentTarget as HTMLElement).style.background = 'transparent' }}
              >
                {/* Score */}
                <div style={{ paddingTop: 2 }}>
                  <ScoreBadge score={lead.score} />
                </div>

                {/* Info */}
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 5 }}>
                    <span style={{ fontWeight: 700, fontSize: 14, color: '#f1f5f9' }}>{lead.company_name}</span>
                    {lead.domain && (
                      <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>{lead.domain}</span>
                    )}
                    {lead.signal_count > 1 && (
                      <span style={{ fontSize: 10, color: '#a5b4fc', background: 'rgba(99,102,241,0.15)', padding: '1px 7px', borderRadius: 20, border: '1px solid rgba(99,102,241,0.3)' }}>
                        {lead.signal_count} signals
                      </span>
                    )}
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 5 }}>
                    <span style={{ display: 'inline-flex', alignItems: 'center', gap: 5, background: sig.bg, borderRadius: 6, padding: '3px 9px' }}>
                      <sig.Icon size={11} color={sig.color} />
                      <span style={{ fontSize: 11, color: sig.color, fontWeight: 600 }}>{sig.label}</span>
                    </span>
                    <span style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'capitalize' }}>via {lead.source}</span>
                  </div>
                  <p style={{ fontSize: 12, color: 'var(--text-muted)', lineHeight: 1.5, overflow: 'hidden', display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical' as const }}>
                    {lead.signal_text}
                  </p>
                </div>

                {/* Email indicator */}
                <div style={{ display: 'flex', alignItems: 'center', gap: 4, color: lead.email_draft?.subject ? '#8b5cf6' : 'var(--text-muted)', fontSize: 12, fontWeight: 600, paddingTop: 2 }}>
                  <Mail size={14} />
                  {isSelected ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {selectedLead && (
        <EmailPanel lead={selectedLead} onClose={() => onSelect(null)} />
      )}
    </>
  )
}
