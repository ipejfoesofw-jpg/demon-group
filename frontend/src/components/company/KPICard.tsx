'use client'

import { cn } from '@/lib/utils'
import { TrendingUp, TrendingDown, Minus } from 'lucide-react'
import type { CompanyKPI } from '@/types'

interface KPICardProps {
  kpi: CompanyKPI
  className?: string
}

export function KPICard({ kpi, className }: KPICardProps) {
  const formatValue = (value: number | string, format: CompanyKPI['format']) => {
    const num = typeof value === 'string' ? parseFloat(value) : value
    switch (format) {
      case 'currency':
        return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', minimumFractionDigits: 0, maximumFractionDigits: 0 }).format(num)
      case 'percentage':
        return `${num.toFixed(1)}%`
      case 'number':
        return new Intl.NumberFormat('en-US').format(num)
      default:
        return String(value)
    }
  }

  const getChangeIcon = () => {
    if (kpi.changeType === 'increase') return <TrendingUp className="h-4 w-4 text-trustguard-green" />
    if (kpi.changeType === 'decrease') return <TrendingDown className="h-4 w-4 text-trustguard-red" />
    return <Minus className="h-4 w-4 text-gray-400" />
  }

  const getChangeColor = () => {
    if (kpi.changeType === 'increase') return 'text-trustguard-green'
    if (kpi.changeType === 'decrease') return 'text-trustguard-red'
    return 'text-gray-400'
  }

  return (
    <div className={cn(
      'bg-trustguard-surface border border-trustguard-border rounded-2xl p-6 transition-all duration-300 hover:border-trustguard-teal/30 hover:shadow-lg hover:shadow-trustguard-teal/10',
      className
    )}>
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className="text-trustguard-teal-light text-sm font-medium mb-2">{kpi.name}</p>
          <p className="text-3xl font-bold text-white font-mono">{formatValue(kpi.value, kpi.format)}</p>
          <p className="text-trustguard-teal-light text-xs mt-1">{kpi.description}</p>
        </div>
        <div className="flex items-center gap-2 ml-4">
          {getChangeIcon()}
          <span className={cn('text-sm font-medium', getChangeColor())}>
            {kpi.change >= 0 ? '+' : ''}{kpi.change.toFixed(1)}%
          </span>
        </div>
      </div>
      <div className="mt-4 pt-4 border-t border-trustguard-border">
        <div className="flex items-center justify-between text-xs">
          <span className="text-gray-400">Previous: {formatValue(kpi.previousValue, kpi.format)}</span>
          <span className={cn('font-medium', getChangeColor())}>
            {kpi.trend === 'up' && '↑ Trending up'}
            {kpi.trend === 'down' && '↓ Trending down'}
            {kpi.trend === 'stable' && '→ Stable'}
          </span>
        </div>
      </div>
    </div>
  )
}