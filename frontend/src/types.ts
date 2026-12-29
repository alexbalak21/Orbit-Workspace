export const statuses = ['To Do', 'In Progress', 'On Hold', 'Completed'] as const
export const priorities = ['Low', 'Medium', 'High', 'Urgent'] as const
export type Status = typeof statuses[number]
export type Priority = typeof priorities[number]
export type Role = 'Admin' | 'Manager' | 'Member'
export interface Member { id: number; name: string; email: string; role: Role }
export interface Group { id: number; name: string; user_ids: number[] }
export interface Task { id: number; project_id: number; title: string; description: string; status: Status; priority: Priority; due: string | null; assignee_id: number | null }
export type Draft = Omit<Task, 'id'> & { id?: number }
export interface Workspace { me: { id: number; role: Role }; workspace: string; members: Member[]; projects: Group[]; teams: Group[]; tasks: Task[] }
export interface Comment { id: number; user_id: number; text: string }
export interface Feed { unread: number; activity: { id: number; text: string; at: string }[]; notifications: { id: number; text: string; read: boolean }[] }
