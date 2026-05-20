import type { CalendarEvent } from '../types'
import styles from './AgendaView.module.css'

interface Props {
  events: CalendarEvent[]
}

function groupByDate(events: CalendarEvent[]): Map<string, CalendarEvent[]> {
  const map = new Map<string, CalendarEvent[]>()
  for (const ev of events) {
    const existing = map.get(ev.date) ?? []
    map.set(ev.date, [...existing, ev])
  }
  return map
}

function formatDate(dateStr: string): string {
  const d = new Date(dateStr + 'T00:00:00')
  return d.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' })
}

export function AgendaView({ events }: Props) {
  if (events.length === 0) {
    return <div className={styles.empty}>No events in the next 60 days.</div>
  }

  const grouped = groupByDate(events)
  const sortedDates = [...grouped.keys()].sort()

  return (
    <div className={styles.agenda}>
      {sortedDates.map(date => (
        <div key={date} className={styles.dayBlock}>
          <div className={styles.dayHeader}>{formatDate(date)}</div>
          {(grouped.get(date) ?? []).map((ev, i) => (
            <div key={i} className={styles.event}>
              <span className={styles.time}>
                {ev.all_day ? 'ALL DAY' : (ev.start_time ?? '??:??')}
              </span>
              <span className={styles.title}>{ev.title}</span>
            </div>
          ))}
        </div>
      ))}
    </div>
  )
}
