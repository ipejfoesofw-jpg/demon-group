import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatAddress(address: string, chars = 4): string {
  if (!address) return ''
  return `${address.slice(0, chars + 2)}...${address.slice(-chars)}`
}

export function formatDate(date: string | Date): string {
  return new Date(date).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

export function formatDateTime(date: string | Date): string {
  return new Date(date).toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

export function formatRelativeTime(date: string | Date): string {
  const now = new Date()
  const then = new Date(date)
  const diff = now.getTime() - then.getTime()

  const seconds = Math.floor(diff / 1000)
  const minutes = Math.floor(seconds / 60)
  const hours = Math.floor(minutes / 60)
  const days = Math.floor(hours / 24)

  if (days > 0) return `${days}d ago`
  if (hours > 0) return `${hours}h ago`
  if (minutes > 0) return `${minutes}m ago`
  return `${seconds}s ago`
}

export function formatDuration(ms: number): string {
  if (ms < 1000) return `${ms}ms`
  const seconds = Math.floor(ms / 1000)
  if (seconds < 60) return `${seconds}s`
  const minutes = Math.floor(seconds / 60)
  if (minutes < 60) return `${minutes}m ${seconds % 60}s`
  const hours = Math.floor(minutes / 60)
  return `${hours}h ${minutes % 60}m`
}

export function formatBytes(bytes: number, decimals = 2): string {
  if (bytes === 0) return '0 Bytes'
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return `${parseFloat((bytes / Math.pow(k, i)).toFixed(decimals))} ${sizes[i]}`
}

export function getSeverityColor(severity: string): string {
  const colors: Record<string, string> = {
    critical: 'text-trustguard-red',
    high: 'text-trustguard-orange',
    medium: 'text-trustguard-yellow',
    low: 'text-trustguard-green',
    info: 'text-trustguard-teal',
  }
  return colors[severity.toLowerCase()] || 'text-slate-400'
}

export function getSeverityBg(severity: string): string {
  const colors: Record<string, string> = {
    critical: 'bg-trustguard-red/10 border-trustguard-red/20',
    high: 'bg-trustguard-orange/10 border-trustguard-orange/20',
    medium: 'bg-trustguard-yellow/10 border-trustguard-yellow/20',
    low: 'bg-trustguard-green/10 border-trustguard-green/20',
    info: 'bg-trustguard-teal/10 border-trustguard-teal/20',
  }
  return colors[severity.toLowerCase()] || 'bg-trustguard-surface border-trustguard-border'
}