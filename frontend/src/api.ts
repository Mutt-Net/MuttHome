import type { CalendarEvent, ScriptList, ScriptResult, WorkflowResult, AuthStatus } from './types'

export async function fetchCalendarEvents(days = 60): Promise<CalendarEvent[]> {
  const r = await fetch(`/api/calendar/events?days=${days}`)
  if (!r.ok) throw new Error(`Calendar fetch failed: ${r.status}`)
  return r.json()
}

export async function fetchScripts(): Promise<ScriptList> {
  const r = await fetch('/api/scripts')
  if (!r.ok) throw new Error('Scripts fetch failed')
  return r.json()
}

export async function runScript(name: string): Promise<ScriptResult> {
  const r = await fetch('/api/scripts/run', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name }),
  })
  if (!r.ok) throw new Error(`Script run failed: ${r.status}`)
  return r.json()
}

export async function runWorkflow(workflow: string): Promise<WorkflowResult> {
  const r = await fetch('/api/workflows/run', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ workflow }),
  })
  if (!r.ok) {
    const err = await r.json().catch(() => ({}))
    throw new Error(err.error ?? `Workflow failed: ${r.status}`)
  }
  return r.json()
}

export async function fetchAuthStatus(): Promise<AuthStatus> {
  const r = await fetch('/api/auth/status')
  if (!r.ok) throw new Error('Auth status fetch failed')
  return r.json()
}

export async function triggerReauth(): Promise<{ status: string }> {
  const r = await fetch('/api/auth/reauth', { method: 'POST' })
  if (!r.ok) throw new Error('Reauth failed')
  return r.json()
}
