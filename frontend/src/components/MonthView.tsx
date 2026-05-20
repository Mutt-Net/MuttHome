import type { CalendarEvent } from '../types'
import styles from './MonthView.module.css'

interface Props {
  events: CalendarEvent[]
}

function getMonthGrid(): string[] {
  const now = new Date()
  const year = now.getFullYear()
  const month = now.getMonth()
  const firstDay = new Date(year, month, 1)
  const lastDay = new Date(year, month + 1, 0)
  const startOffset = (firstDay.getDay() + 6) % 7
  const grid: string[] = []
  for (let i = 0; i < startOffset; i++) {
    const d = new Date(firstDay)
    d.setDate(firstDay.getDate() - (startOffset - i))
    grid.push(d.toISOString().slice(0, 10))
  }
  for (let d = 1; d <= lastDay.getDate(); d++) {
    grid.push(new Date(year, month, d).toISOString().slice(0, 10))
  }
  while (grid.length % 7 !== 0) {
    const last = new Date(grid[grid.length - 1] + 'T00:00:00')
    last.setDate(last.getDate() + 1)
    grid.push(last.toISOString().slice(0, 10))
  }
  return grid
}

function isCurrentMonth(dateStr: string): boolean {
  const now = new Date()
  return dateStr.startsWith(`${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`)
}

function isToday(dateStr: string): boolean {
  return dateStr === new Date().toISOString().slice(0, 10)
}

const WEEKDAYS = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']

export function MonthView({ events }: Props) {
  const grid = getMonthGrid()
  const byDate = new Map<string, CalendarEvent[]>()
  for (const ev of events) {
    byDate.set(ev.date, [...(byDate.get(ev.date) ?? []), ev])
  }

  return (
    <div className={styles.month}>
      <div className={styles.heading}>
        {new Date().toLocaleDateString('en-GB', { month: 'long', year: 'numeric' }).toUpperCase()}
      </div>
      <div className={styles.grid}>
        {WEEKDAYS.map(d => (
          <div key={d} className={styles.weekdayHeader}>{d}</div>
        ))}
        {grid.map(date => {
          const dayEvents = byDate.get(date) ?? []
          const current = isCurrentMonth(date)
          const today = isToday(date)
          return (
            <div
              key={date}
              className={`${styles.cell} ${!current ? styles.otherMonth : ''} ${today ? styles.today : ''}`}
            >
              <span className={styles.dayNum}>{Number(date.slice(8))}</span>
              <div className={styles.dots}>
                {dayEvents.slice(0, 3).map((ev, i) => (
                  <div key={i} className={styles.dot} title={ev.title} />
                ))}
                {dayEvents.length > 3 && (
                  <span className={styles.more}>+{dayEvents.length - 3}</span>
                )}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
