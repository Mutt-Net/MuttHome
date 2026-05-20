import type { CalendarEvent } from '../types'
import styles from './WeekView.module.css'

interface Props {
  events: CalendarEvent[]
}

function getWeekDays(): string[] {
  const days: string[] = []
  const now = new Date()
  const monday = new Date(now)
  monday.setDate(now.getDate() - ((now.getDay() + 6) % 7))
  for (let i = 0; i < 7; i++) {
    const d = new Date(monday)
    d.setDate(monday.getDate() + i)
    days.push(d.toISOString().slice(0, 10))
  }
  return days
}

function formatDayHeader(dateStr: string): { weekday: string; day: string } {
  const d = new Date(dateStr + 'T00:00:00')
  return {
    weekday: d.toLocaleDateString('en-GB', { weekday: 'short' }).toUpperCase(),
    day: String(d.getDate()),
  }
}

function isToday(dateStr: string): boolean {
  return dateStr === new Date().toISOString().slice(0, 10)
}

export function WeekView({ events }: Props) {
  const days = getWeekDays()
  const byDate = new Map<string, CalendarEvent[]>()
  for (const ev of events) {
    if (days.includes(ev.date)) {
      byDate.set(ev.date, [...(byDate.get(ev.date) ?? []), ev])
    }
  }

  return (
    <div className={styles.grid}>
      {days.map(date => {
        const { weekday, day } = formatDayHeader(date)
        const dayEvents = byDate.get(date) ?? []
        return (
          <div key={date} className={`${styles.col} ${isToday(date) ? styles.today : ''}`}>
            <div className={styles.colHeader}>
              <span className={styles.weekday}>{weekday}</span>
              <span className={`${styles.day} ${isToday(date) ? styles.todayDay : ''}`}>{day}</span>
            </div>
            <div className={styles.events}>
              {dayEvents.length === 0 && (
                <span className={styles.empty}>—</span>
              )}
              {dayEvents.map((ev, i) => (
                <div key={i} className={styles.event}>
                  <span className={styles.time}>
                    {ev.all_day ? 'ALL DAY' : (ev.start_time ?? '')}
                  </span>
                  <span className={styles.title}>{ev.title}</span>
                </div>
              ))}
            </div>
          </div>
        )
      })}
    </div>
  )
}
