import { useEffect, useState } from 'react'
import { fetchCalendarEvents } from '../api'
import type { CalendarEvent } from '../types'
import { AgendaView } from '../components/AgendaView'
import { WeekView } from '../components/WeekView'
import { MonthView } from '../components/MonthView'
import styles from './CalendarPage.module.css'

type Tab = 'agenda' | 'week' | 'month'

const TABS: { id: Tab; label: string }[] = [
  { id: 'agenda', label: 'AGENDA' },
  { id: 'week',   label: 'WEEK' },
  { id: 'month',  label: 'MONTH' },
]

export function CalendarPage() {
  const [tab, setTab] = useState<Tab>('agenda')
  const [events, setEvents] = useState<CalendarEvent[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    setLoading(true)
    fetchCalendarEvents(60)
      .then(setEvents)
      .catch(e => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className={styles.page}>
      <div className={styles.tabs}>
        {TABS.map(t => (
          <button
            key={t.id}
            className={`${styles.tab} ${tab === t.id ? styles.tabActive : ''}`}
            onClick={() => setTab(t.id)}
          >
            {t.label}
          </button>
        ))}
      </div>

      {loading && <div className={styles.status}>Loading calendar...</div>}
      {error   && <div className={styles.error}>Error: {error}</div>}

      {!loading && !error && tab === 'agenda' && <AgendaView events={events} />}
      {!loading && !error && tab === 'week'   && <WeekView events={events} />}
      {!loading && !error && tab === 'month'  && <MonthView events={events} />}
    </div>
  )
}
