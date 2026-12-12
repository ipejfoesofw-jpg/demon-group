'use client'

import { cn } from '@/lib/utils'
import { ForwardRefExoticComponent, RefAttributes } from 'react'

interface StatCardProps {
  label: string
  value: string | number
  icon?: React.ReactNode
  trend?: 'up' | 'down' | 'neutral'
  trendValue?: string
  color?: 'teal' | 'yellow' | 'green' | 'red' | 'purple' | 'orange'
  variant?: 'default' | 'elevated' | 'outlined'
  className?: string
}

const colorMap = {
  teal: 'text-trustguard-teal',
  yellow: 'text-trustguard-yellow',
  green: 'text-trustguard-green',
  red: 'text-trustguard-red',
  purple: 'text-trustguard-purple',
  orange: 'text-trustguard-orange',
}

const trendIcons = {
  up: '↑',
  down: '↓',
  neutral: '→',
}

const trendColors = {
  up: 'text-trustguard-green',
  down: 'text-trustguard-red',
  neutral: 'text-gray-400',
}

export const StatCard = forwardRef<HTMLDivElement, StatCardProps>(
  ({ label, value, icon, trend, trendValue, color = 'teal', variant = 'default', className }, ref) => {
    const variants = {
      default: 'bg-trustguard-surface border border-trustguard-border',
      elevated: 'bg-trustguard-surface border border-trustguard-border shadow-2xl shadow-black/50',
      outlined: 'bg-transparent border-2 border-trustguard-teal/30',
    }

    return (
      <div
        ref={ref}
        className={cn(
          'rounded-2xl p-6 transition-all duration-300 hover:border-trustguard-teal/30',
          variants[variant],
          className
        )}
      >
        <div className="flex items-start justify-between">
          <div>
            <p className="text-trustguard-teal-light text-sm font-medium mb-1">{label}</p>
            <p className="text-2xl font-bold text-white font-mono">{value}</p>
            {trend && trendValue && (
              <p className={cn('text-xs font-medium mt-1 flex items-center gap-1', trendColors[trend])}>
                {trendIcons[trend]} {trendValue}
              </p>
            )}
          </div>
          {icon && (
            <div className={cn('p-3 rounded-xl', `${colorMap[color]}/20`)}>
              <div className={cn('h-6 w-6', colorMap[color])}>{icon}</div>
            </div>
          )}
        </div>
      </div>
    )
  }
)

StatCard.displayName = 'StatCard'