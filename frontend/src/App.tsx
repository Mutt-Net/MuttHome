import { useState } from 'react'
import { CalendarPage } from './pages/CalendarPage'
import { SettingsPage } from './pages/SettingsPage'
import styles from './App.module.css'

type Page = 'calendar' | 'settings'

const NAV: { id: Page; label: string }[] = [
  { id: 'calendar', label: 'CALENDAR' },
  { id: 'settings', label: 'SETTINGS' },
]

export function App() {
  const [page, setPage] = useState<Page>('calendar')

  return (
    <div className={styles.shell}>
      <header className={styles.header}>
        <span className={styles.title}>// MUTTHOME</span>
        <span className={styles.subtitle}>Google Integration Hub</span>
      </header>

      <div className={styles.body}>
        <nav className={styles.sidebar}>
          {NAV.map(n => (
            <button
              key={n.id}
              className={`${styles.navItem} ${page === n.id ? styles.navActive : ''}`}
              onClick={() => setPage(n.id)}
            >
              {n.label}
            </button>
          ))}
        </nav>

        <main className={styles.main}>
          {page === 'calendar' && <CalendarPage />}
          {page === 'settings' && <SettingsPage />}
        </main>
      </div>
    </div>
  )
}
