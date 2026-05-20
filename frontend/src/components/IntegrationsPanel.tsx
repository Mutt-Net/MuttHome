import { useEffect, useState } from 'react'
import { fetchAuthStatus, triggerReauth } from '../api'
import type { AuthStatus } from '../types'
import styles from './IntegrationsPanel.module.css'

export function IntegrationsPanel() {
  const [status, setStatus] = useState<AuthStatus | null>(null)
  const [reauthMsg, setReauthMsg] = useState<string | null>(null)

  function load() {
    fetchAuthStatus().then(setStatus).catch(() => setStatus({ valid: false, expiry: null }))
  }

  useEffect(() => { load() }, [])

  async function handleReauth() {
    setReauthMsg(null)
    try {
      const r = await triggerReauth()
      setReauthMsg(r.status)
      setTimeout(load, 3000)
    } catch (e) {
      setReauthMsg(String(e))
    }
  }

  return (
    <div className={styles.panel}>
      <div className={styles.sectionTitle}>GOOGLE AUTH</div>

      <div className={styles.row}>
        <span className={styles.label}>Status</span>
        <span className={status?.valid ? styles.ok : styles.bad}>
          {status === null ? '...' : status.valid ? 'VALID' : 'INVALID / MISSING'}
        </span>
      </div>

      {status?.expiry && (
        <div className={styles.row}>
          <span className={styles.label}>Expires</span>
          <span className={styles.value}>{new Date(status.expiry).toLocaleString('en-GB')}</span>
        </div>
      )}

      <div className={styles.actions}>
        <button className={styles.btn} onClick={handleReauth}>
          RE-AUTH
        </button>
        <button className={styles.btnSecondary} onClick={load}>
          REFRESH
        </button>
      </div>

      {reauthMsg && <div className={styles.msg}>{reauthMsg}</div>}
    </div>
  )
}
