export type UserId = 'uk' | 'm01'
export type Status = 'open' | 'in_progress' | 'resolved'
export type Priority = 'S1' | 'S2' | 'S3'

export interface Incident {
  id: string
  title: string
  outlet_id: string
  priority: Priority
  status: Status
  next_status: 'in_progress' | 'resolved' | null
  created_at: string
  updated_at: string
}

export const statusLabels = {
  open: 'Открыт',
  in_progress: 'В работе',
  resolved: 'Решён',
}
