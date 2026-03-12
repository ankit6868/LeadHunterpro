'use client'

import { useState, useCallback } from 'react'
import { Search, Zap, RefreshCw, Target, Activity, Globe, Package } from 'lucide-react'
import { startRun, getRun, streamRun, type Lead, type RunEvent, type ICPConfig, type SignalType } from '@/lib/api'
import LeadTable from '@/components/LeadTable'
import LiveFeed from '@/components/LiveFeed'

type RunStatus = 'idle' | 'running' | 'completed' | 'failed'

const INDUSTRIES = ['SaaS', 'FinTech', 'HealthTech', 'EdTech', 'E-commerce', 'Enterprise Software', 'AI/ML', 'DevTools', 'HR Tech', 'Marketing Tech', 'Cybersecurity', 'PropTech']
const SIZES = ['1-50', '50-200', '50-500', '200-1000', '500-5000', '1000+']
const GEOS = ['United States', 'United Kingdom', 'Europe', 'North America', 'Global', 'APAC', 'India', 'LATAM']

const SIGNAL_OPTIONS = [
  { key: 'hiring' as SignalType, label: 'Hiring', icon: '👥', sub: 'LinkedIn' },
  { key: 'funding' as SignalType, label: 'Funding', icon: '💰', sub: 'TechCrunch' },
  { key: 'product_launch' as SignalType, label: 'Launches', icon: '🚀', sub: 'TechCrunch' },
  { key: 'expansion' as SignalType, label: 'Expansion', icon: '🌐', sub: 'Google News' },
  { key: 'new_product' as SignalType, label: 'New Products', icon: '📦', sub: 'Product Hunt' },
] as const

export default function App() {
  const [industry, setIndustry] = useState('SaaS')
  const [companySize, setCompanySize] = useState('50-500')
  const [geography, setGeography] = useState('United States')
  const [targetTitles, setTargetTitles] = useState('VP Sales, Head of Sales, Sales Director')
  const [signals, setSignals] = useState<SignalType[]>(['hiring', 'funding', 'product_launch'])
  const [productName, setProductName] = useState('')
  const [valueProp, setValueProp] = useState('')
  const [caseStudy, setCaseStudy] = useState('')

  const [runId, setRunId] = useState<string | null>(null)
  const [runStatus, setRunStatus] = useState<RunStatus>('idle')
  const [events, setEvents] = useState<RunEvent[]>([])
  const [leads, setLeads] = useState<Lead[]>([])
  const [selectedLead, setSelectedLead] = useState<Lead | null>(null)
  const [error, setError] = useState<string | null>(null)

  const toggleSignal = (s: SignalType) => {
    setSignals(prev => prev.includes(s) ? prev.filter(x => x !== s) : [...prev, s])
  }

  const handleRun = useCallback(async () => {
    if (signals.length === 0) { setError('Select at least one signal type.'); return }
    setError(null)
    setRunStatus('running')
    setEvents([])
    setLeads([])
    setSelectedLead(null)

    const icp: ICPConfig = {
      industry,
      company_size: companySize,
      geography,
      target_titles: targetTitles.split(',').map(t => t.trim()).filter(Boolean),
      signals,
      product_name: productName,
      value_prop: valueProp,
      case_study: caseStudy,
      enrich: true,
    }

    try {
      const { run_id } = await startRun(icp)
      setRunId(run_id)

      streamRun(
        run_id,
        (event) => setEvents(prev => [...prev, event]),
        async () => {
          try {
            const run = await getRun(run_id)
            setLeads(run.leads || [])
            setRunStatus(run.status === 'completed' ? 'completed' : 'failed')
          } catch {
            setRunStatus('failed')
            setError('Could not fetch results. Check backend is running.')
          }
        }
      )
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Unknown error'
      setRunStatus('failed')
      setError(`Failed to start: ${msg}. Is the backend running on port 8000?`)
    }
  }, [industry, companySize, geography, targetTitles, signals, productName, valueProp, caseStudy])

  const isRunning = runStatus === 'running'

  return (
    <div style={{ minHeight: '100vh', background: 'var(--bg)', color: 'var(--text)' }}>

      {/* Header */}
      <header style={{
        borderBottom: '1px solid var(--border)',
        padding: '0 32px',
        height: 56,
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        background: 'rgba(7,12,24,0.9)',
        backdropFilter: 'blur(12px)',
        position: 'sticky', top: 0, zIndex: 50,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <div style={{
            width: 32, height: 32, borderRadius: 8,
            background: 'linear-gradient(135deg, #6366f1, #8b5cf6)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
          }}>
            <Zap size={16} color="white" />
          </div>
          <span style={{ fontWeight: 700, fontSize: 15, color: '#f1f5f9' }}>LeadHunter Pro</span>
          <span style={{
            fontSize: 10, fontWeight: 700, letterSpacing: '0.08em',
            padding: '2px 8px', borderRadius: 20,
            background: 'rgba(16,185,129,0.15)', color: '#10b981',
            border: '1px solid rgba(16,185,129,0.3)',
          }}>v2.0</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 12, color: 'var(--text-muted)' }}>
          <span style={{ width: 6, height: 6, borderRadius: '50%', background: '#10b981', display: 'inline-block' }} />
          5 Agents | TinyFish + OpenRouter
        </div>
      </header>

      <main style={{ maxWidth: 1360, margin: '0 auto', padding: '32px 24px', display: 'grid', gridTemplateColumns: '380px 1fr', gap: 24, alignItems: 'start' }}>

        {/* LEFT COLUMN: Config */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <div>
            <h1 style={{ fontSize: 22, fontWeight: 800, color: '#f1f5f9', lineHeight: 1.3 }}>
              Find buyers{' '}
              <span style={{ background: 'linear-gradient(90deg,#6366f1,#a78bfa)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
                in motion
              </span>
            </h1>
            <p style={{ fontSize: 13, color: 'var(--text-muted)', marginTop: 4 }}>
              5 AI agents scan the live web for buying signals
            </p>
          </div>

          {/* ICP Card */}
          <Card title="Target Company Profile">
            <Field label="Industry">
              <Select value={industry} onChange={setIndustry} options={INDUSTRIES} />
            </Field>
            <Field label="Company Size">
              <Select value={companySize} onChange={setCompanySize} options={SIZES} labels={SIZES.map(s => `${s} employees`)} />
            </Field>
            <Field label="Geography">
              <Select value={geography} onChange={setGeography} options={GEOS} />
            </Field>
            <Field label="Target Job Titles (comma-separated)">
              <Input value={targetTitles} onChange={setTargetTitles} placeholder="VP Sales, Head of Sales, CRO" />
            </Field>

            <div>
              <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 8, fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.06em' }}>Buying Signals</div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                {SIGNAL_OPTIONS.map(s => (
                  <button key={s.key} onClick={() => toggleSignal(s.key)} style={{
                    padding: '6px 12px', borderRadius: 8, fontSize: 12, fontWeight: 600,
                    border: '1px solid',
                    borderColor: signals.includes(s.key) ? 'rgba(99,102,241,0.5)' : 'var(--border-2)',
                    background: signals.includes(s.key) ? 'rgba(99,102,241,0.15)' : 'var(--surface-2)',
                    color: signals.includes(s.key) ? '#a5b4fc' : 'var(--text-muted)',
                    display: 'flex', alignItems: 'center', gap: 6,
                    transition: 'all 0.15s',
                  }}>
                    {s.icon} {s.label}
                    <span style={{ fontSize: 10, opacity: 0.6 }}>{s.sub}</span>
                  </button>
                ))}
              </div>
            </div>
          </Card>

          {/* Product Card */}
          <Card title="Your Product (for email drafts)">
            <Field label="Product Name">
              <Input value={productName} onChange={setProductName} placeholder="e.g. PipelineAI" />
            </Field>
            <Field label="Value Proposition">
              <textarea
                value={valueProp} onChange={e => setValueProp(e.target.value)}
                placeholder="We help SDR teams 3x pipeline using real-time buyer signals"
                rows={2} style={{
                  width: '100%', background: 'var(--surface-2)', border: '1px solid var(--border-2)',
                  borderRadius: 8, padding: '8px 12px', fontSize: 13, color: 'var(--text)',
                  resize: 'none', lineHeight: 1.5,
                }} />
            </Field>
            <Field label="Proof Point / Customer Win">
              <Input value={caseStudy} onChange={setCaseStudy} placeholder="Acme doubled pipeline in 60 days" />
            </Field>
          </Card>

          {error && (
            <div style={{ background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.3)', borderRadius: 10, padding: '10px 14px', fontSize: 13, color: '#fca5a5' }}>
              {error}
            </div>
          )}

          <button onClick={handleRun} disabled={isRunning || signals.length === 0} style={{
            width: '100%', padding: '14px', borderRadius: 12, border: 'none',
            background: isRunning ? 'var(--surface-2)' : 'linear-gradient(135deg, #6366f1, #8b5cf6)',
            color: isRunning ? 'var(--text-muted)' : 'white',
            fontSize: 14, fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8,
            transition: 'all 0.15s', opacity: signals.length === 0 ? 0.5 : 1,
            boxShadow: isRunning ? 'none' : '0 4px 24px rgba(99,102,241,0.35)',
          }}>
            {isRunning
              ? <><RefreshCw size={16} style={{ animation: 'spin 1s linear infinite' }} /> Scanning live web...</>
              : <><Search size={16} /> Find Leads Now</>
            }
          </button>

        </div>

        {/* RIGHT COLUMN: Results */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>

          {(isRunning || events.length > 0) && (
            <LiveFeed events={events} isRunning={isRunning} />
          )}

          {leads.length > 0 && runId && (
            <LeadTable
              leads={leads}
              runId={runId}
              selectedLead={selectedLead}
              onSelect={setSelectedLead}
            />
          )}

          {runStatus === 'idle' && (
            <div style={{
              border: '1px dashed var(--border-2)', borderRadius: 16, padding: '60px 40px',
              textAlign: 'center', background: 'rgba(13,20,36,0.4)',
            }}>
              <div style={{
                width: 56, height: 56, borderRadius: 16, margin: '0 auto 16px',
                background: 'rgba(99,102,241,0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center',
              }}>
                <Target size={24} color="#6366f1" />
              </div>
              <div style={{ fontWeight: 700, fontSize: 15, color: '#f1f5f9', marginBottom: 8 }}>
                Ready to find buyers
              </div>
              <p style={{ fontSize: 13, color: 'var(--text-muted)', maxWidth: 400, margin: '0 auto', lineHeight: 1.6 }}>
                Configure your ICP and click &quot;Find Leads Now&quot; &mdash; 5 TinyFish agents will scan LinkedIn, TechCrunch, Google News, and Product Hunt in real-time.
              </p>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5,1fr)', gap: 10, marginTop: 32 }}>
                {[
                  { icon: '👥', label: 'LinkedIn', desc: 'Hiring signals', color: '#0ea5e9' },
                  { icon: '💰', label: 'Funding', desc: 'Funding rounds', color: '#f97316' },
                  { icon: '🚀', label: 'TechCrunch', desc: 'Product launches', color: '#22c55e' },
                  { icon: '🌐', label: 'Google News', desc: 'Expansions', color: '#a855f7' },
                  { icon: '📦', label: 'Product Hunt', desc: 'New products', color: '#ec4899' },
                ].map(s => (
                  <div key={s.label} style={{
                    border: `1px solid ${s.color}25`, borderRadius: 10, padding: '12px',
                    background: `${s.color}08`, textAlign: 'left',
                  }}>
                    <div style={{ fontSize: 18, marginBottom: 4 }}>{s.icon}</div>
                    <div style={{ fontSize: 11, fontWeight: 700, color: s.color }}>{s.label}</div>
                    <div style={{ fontSize: 10, color: 'var(--text-muted)', marginTop: 2 }}>{s.desc}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {runStatus === 'completed' && leads.length === 0 && (
            <div style={{ border: '1px solid var(--border)', borderRadius: 16, padding: '40px', textAlign: 'center' }}>
              <Activity size={32} color="var(--text-muted)" style={{ margin: '0 auto 12px' }} />
              <div style={{ fontWeight: 700, color: '#f1f5f9', marginBottom: 6 }}>No leads found</div>
              <p style={{ fontSize: 13, color: 'var(--text-muted)' }}>
                Try broadening your ICP &mdash; different industry, larger size range, or add more signal types.
              </p>
            </div>
          )}
        </div>
      </main>
    </div>
  )
}

function Card({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div style={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 14, padding: '20px' }}>
      <div style={{ fontSize: 11, fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.08em', marginBottom: 16 }}>
        {title}
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
        {children}
      </div>
    </div>
  )
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 6, fontWeight: 500 }}>{label}</div>
      {children}
    </div>
  )
}

function Select({ value, onChange, options, labels }: {
  value: string; onChange: (v: string) => void; options: string[]; labels?: string[]
}) {
  return (
    <select value={value} onChange={e => onChange(e.target.value)} style={{
      width: '100%', background: 'var(--surface-2)', border: '1px solid var(--border-2)',
      borderRadius: 8, padding: '8px 12px', fontSize: 13, color: 'var(--text)',
    }}>
      {options.map((opt, i) => (
        <option key={opt} value={opt}>{labels ? labels[i] : opt}</option>
      ))}
    </select>
  )
}

function Input({ value, onChange, placeholder }: { value: string; onChange: (v: string) => void; placeholder?: string }) {
  return (
    <input value={value} onChange={e => onChange(e.target.value)} placeholder={placeholder} style={{
      width: '100%', background: 'var(--surface-2)', border: '1px solid var(--border-2)',
      borderRadius: 8, padding: '8px 12px', fontSize: 13, color: 'var(--text)',
    }} />
  )
}
