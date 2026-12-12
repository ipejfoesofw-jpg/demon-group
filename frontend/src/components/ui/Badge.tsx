import { forwardRef, HTMLAttributes } from 'react'
import { cn } from '@/lib/utils'

export interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: 'default' | 'success' | 'warning' | 'danger' | 'info' | 'outline'
  size?: 'sm' | 'md' | 'lg'
  dot?: boolean
}

export const Badge = forwardRef<HTMLSpanElement, BadgeProps>(
  ({ className, variant = 'default', size = 'md', dot, children, ...props }, ref) => {
    const variants = {
      default: 'bg-gray-700 text-gray-200',
      success: 'bg-trustguard-green/20 text-trustguard-green border border-trustguard-green/30',
      warning: 'bg-trustguard-yellow/20 text-trustguard-yellow border border-trustguard-yellow/30',
      danger: 'bg-trustguard-red/20 text-trustguard-red border border-trustguard-red/30',
      info: 'bg-trustguard-teal/20 text-trustguard-teal border border-trustguard-teal/30',
      outline: 'bg-transparent text-trustguard-teal border-2 border-trustguard-teal',
    }

    const sizes = {
      sm: 'px-2 py-0.5 text-xs',
      md: 'px-2.5 py-1 text-sm',
      lg: 'px-3 py-1.5 text-base',
    }

    return (
      <span
        ref={ref}
        className={cn(
          'inline-flex items-center gap-1.5 font-medium rounded-full',
          variants[variant],
          sizes[size],
          className
        )}
        {...props}
      >
        {dot && <span className="w-1.5 h-1.5 rounded-full bg-current animate-pulse" />}
        {children}
      </span>
    )
  }
)

Badge.displayName = 'Badge'
