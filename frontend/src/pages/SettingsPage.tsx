import { ScriptPanel } from '../components/ScriptPanel'
import { IntegrationsPanel } from '../components/IntegrationsPanel'
import styles from './SettingsPage.module.css'

export function SettingsPage() {
  return (
    <div className={styles.page}>
      <section className={styles.section}>
        <div className={styles.sectionHeading}>AD-HOC RUNS</div>
        <ScriptPanel />
      </section>

      <section className={styles.section}>
        <div className={styles.sectionHeading}>INTEGRATIONS</div>
        <IntegrationsPanel />
      </section>
    </div>
  )
}
