// Canonical API client — all types match backend exactly

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

// Signal types must match backend agents exactly
export type SignalType = 'hiring' | 'funding' | 'product_launch' | 'expansion' | 'new_product'

export interface Lead {
  lead_id: string
  company_name: string
  domain: string
  signal_type: SignalType
  signal_text: string
  score: number
  source: string
  signal_count: number
  all_signals: string[]
  email_draft: { subject: string; body: string }
  enrichment?: {
    company_description?: string
    target_market?: string
    products?: string[]
  }
}

export interface RunEvent {
  type: string
  message: string
  source?: string
  count?: number
  lead_count?: number
  streaming_url?: string
}

export interface ICPConfig {
  industry: string
  company_size: string
  geography: string
  target_titles: string[]
  signals: SignalType[]
  product_name: string
  value_prop: string
  case_study: string
  enrich?: boolean
}

export interface RunSummary {
  run_id: string
  status: string
  created_at: string
  finished_at: string
  lead_count: number
  industry: string
}

export interface Analytics {
  total_runs: number
  completed_runs: number
  total_leads: number
  high_score_leads: number
  avg_score: number
  signal_distribution: Record<string, number>
}

export async function startRun(icp: ICPConfig): Promise<{ run_id: string; status: string }> {
  const res = await fetch(`${API_BASE}/api/runs`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(icp),
  })
  if (!res.ok) throw new Error(`Failed to start run: ${res.statusText}`)
  return res.json()
}

export async function getRun(runId: string): Promise<{ run_id: string; status: string; leads: Lead[] }> {
  const res = await fetch(`${API_BASE}/api/runs/${runId}`)
  if (!res.ok) throw new Error('Run not found')
  return res.json()
}

export function streamRun(
  runId: string,
  onEvent: (e: RunEvent) => void,
  onDone: () => void
): () => void {
  const source = new EventSource(`${API_BASE}/api/runs/${runId}/stream`)
  source.onmessage = (e) => {
    try {
      const event: RunEvent = JSON.parse(e.data)
      onEvent(event)
      if (event.type === 'complete' || event.type === 'error') {
        source.close()
        onDone()
      }
    } catch { /* ignore parse errors */ }
  }
  source.onerror = () => { source.close(); onDone() }
  return () => source.close()
}

export function exportCSV(leads: Lead[], runId: string): void {
  window.open(`${API_BASE}/api/runs/${runId}/export`, '_blank')
}

export async function getAnalytics(): Promise<Analytics> {
  const res = await fetch(`${API_BASE}/api/analytics/summary`)
  if (!res.ok) throw new Error('Failed to fetch analytics')
  return res.json()
}

export async function listRuns(): Promise<RunSummary[]> {
  const res = await fetch(`${API_BASE}/api/runs`)
  if (!res.ok) throw new Error('Failed to fetch runs')
  return res.json()
}

export async function checkHealth(): Promise<{ status: string; tinyfish_key: boolean; openrouter_key: boolean }> {
  const res = await fetch(`${API_BASE}/api/health`)
  if (!res.ok) throw new Error('Health check failed')
  return res.json()
}
