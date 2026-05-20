export interface CalendarEvent {
  title: string
  date: string
  start_time: string | null
  end_time: string | null
  all_day: boolean
}

export interface ScriptList {
  scripts: string[]
  workflows: string[]
}

export interface ScriptResult {
  stdout: string
  stderr: string
  exit_code: number
}

export interface WorkflowResult {
  id: number
  status: string
  quest_id: number | null
  error_message: string | null
  prompt_tokens: number | null
  completion_tokens: number | null
}

export interface AuthStatus {
  valid: boolean
  expiry: string | null
}
