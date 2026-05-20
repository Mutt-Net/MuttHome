import { useEffect, useState } from 'react'
import { fetchScripts, runScript, runWorkflow } from '../api'
import type { ScriptList, ScriptResult, WorkflowResult } from '../types'
import styles from './ScriptPanel.module.css'

type RunOutput =
  | { type: 'script'; result: ScriptResult }
  | { type: 'workflow'; result: WorkflowResult }
  | { type: 'error'; message: string }

export function ScriptPanel() {
  const [list, setList] = useState<ScriptList | null>(null)
  const [running, setRunning] = useState<string | null>(null)
  const [output, setOutput] = useState<Map<string, RunOutput>>(new Map())

  useEffect(() => {
    fetchScripts().then(setList).catch(() => setList({ scripts: [], workflows: [] }))
  }, [])

  async function handleScript(name: string) {
    setRunning(name)
    try {
      const result = await runScript(name)
      setOutput(prev => new Map(prev).set(name, { type: 'script', result }))
    } catch (e) {
      setOutput(prev => new Map(prev).set(name, { type: 'error', message: String(e) }))
    } finally {
      setRunning(null)
    }
  }

  async function handleWorkflow(name: string) {
    setRunning(name)
    try {
      const result = await runWorkflow(name)
      setOutput(prev => new Map(prev).set(name, { type: 'workflow', result }))
    } catch (e) {
      setOutput(prev => new Map(prev).set(name, { type: 'error', message: String(e) }))
    } finally {
      setRunning(null)
    }
  }

  function renderOutput(key: string) {
    const out = output.get(key)
    if (!out) return null
    if (out.type === 'error') return <pre className={styles.stderr}>{out.message}</pre>
    if (out.type === 'script') return (
      <div className={styles.outputBox}>
        {out.result.stdout && <pre className={styles.stdout}>{out.result.stdout}</pre>}
        {out.result.stderr && <pre className={styles.stderr}>{out.result.stderr}</pre>}
        <span className={styles.exitCode}>exit {out.result.exit_code}</span>
      </div>
    )
    if (out.type === 'workflow') return (
      <div className={styles.outputBox}>
        <span className={out.result.status === 'completed' ? styles.ok : styles.stderr}>
          {out.result.status}
          {out.result.quest_id ? ` — quest #${out.result.quest_id}` : ''}
          {out.result.error_message ? ` — ${out.result.error_message}` : ''}
        </span>
      </div>
    )
    return null
  }

  if (!list) return <div className={styles.loading}>Loading scripts...</div>

  return (
    <div className={styles.panel}>
      {list.workflows.length > 0 && (
        <section className={styles.section}>
          <div className={styles.sectionTitle}>MUTTAGENT WORKFLOWS</div>
          {list.workflows.map(w => (
            <div key={w} className={styles.item}>
              <div className={styles.itemRow}>
                <span className={styles.itemName}>{w}</span>
                <button
                  className={styles.runBtn}
                  onClick={() => handleWorkflow(w)}
                  disabled={running === w}
                >
                  {running === w ? 'RUNNING...' : 'RUN'}
                </button>
              </div>
              {renderOutput(w)}
            </div>
          ))}
        </section>
      )}

      {list.scripts.length > 0 && (
        <section className={styles.section}>
          <div className={styles.sectionTitle}>SCRIPTS</div>
          {list.scripts.map(s => (
            <div key={s} className={styles.item}>
              <div className={styles.itemRow}>
                <span className={styles.itemName}>{s}</span>
                <button
                  className={styles.runBtn}
                  onClick={() => handleScript(s)}
                  disabled={running === s}
                >
                  {running === s ? 'RUNNING...' : 'RUN'}
                </button>
              </div>
              {renderOutput(s)}
            </div>
          ))}
        </section>
      )}
    </div>
  )
}
