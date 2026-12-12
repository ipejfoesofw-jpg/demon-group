'use client'

import { cn } from '@/lib/utils'
import { X } from 'lucide-react'
import { useState } from 'react'

// This component will be called by the login page at /home/x/trustguard-ai/frontend/src/app/(home)/login/page.tsx
// No existing Alert component exists in the codebase
// It reads variant and children props, writes nothing to external state
// User verbatim instruction: "the whole thing is the UI and the accual 3d town isn't on neithe localhost:3000 or /dashboard and the bottons don't work"
interface AlertProps {
  variant?: 'default' | 'destructive' | 'success' | 'warning' | 'info'
  className?: string
  children: React.ReactNode
  onClose?: () => void
}

const variants = {
  default: 'bg-trustguard-surface border-trustguard-border text-white',
  destructive: 'bg-trustguard-red/10 border-trustguard-red/30 text-trustguard-red-light',
  success: 'bg-trustguard-green/10 border-trustguard-green/30 text-trustguard-green-light',
  warning: 'bg-trustguard-yellow/10 border-trustguard-yellow/30 text-trustguard-yellow-light',
  info: 'bg-trustguard-blue/10 border-trustguard-blue/30 text-trustguard-blue-light',
}

export function Alert({ variant = 'default', className, children, onClose }: AlertProps) {
  const [isOpen, setIsOpen] = useState(true)

  if (!isOpen) return null

  return (
    <div
      className={cn(
        'relative flex items-start gap-3 p-4 rounded-xl border',
        variants[variant],
        className
      )}
      role="alert"
    >
      <div className="flex-1">{children}</div>
      {onClose && (
        <button
          onClick={() => setIsOpen(false)}
          className="text-current opacity-50 hover:opacity-100 transition-opacity"
          aria-label="Dismiss"
        >
          <X className="h-4 w-4" />
        </button>
      )}
    </div>
  )
}