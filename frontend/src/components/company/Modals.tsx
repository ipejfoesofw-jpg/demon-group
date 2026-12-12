'use client'

import { useEffect, useCallback } from 'react'
import { createPortal } from 'react-dom'
import { X, ChevronLeft, ChevronRight } from 'lucide-react'
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/Button'

interface ModalProps {
  isOpen: boolean
  onClose: () => void
  title: string
  description?: string
  children: React.ReactNode
  size?: 'sm' | 'md' | 'lg' | 'xl' | 'full'
  showCloseButton?: boolean
  closeOnOverlayClick?: boolean
  closeOnEscape?: boolean
  className?: string
  footer?: React.ReactNode
}

const sizeClasses = {
  sm: 'max-w-md',
  md: 'max-w-lg',
  lg: 'max-w-2xl',
  xl: 'max-w-4xl',
  full: 'max-w-[90vw]',
}

export function Modal({
  isOpen,
  onClose,
  title,
  description,
  children,
  size = 'md',
  showCloseButton = true,
  closeOnOverlayClick = true,
  closeOnEscape = true,
  className,
  footer,
}: ModalProps) {
  const handleKeyDown = useCallback((e: KeyboardEvent) => {
    if (e.key === 'Escape' && closeOnEscape) {
      onClose()
    }
  }, [closeOnEscape, onClose])

  useEffect(() => {
    if (isOpen) {
      document.addEventListener('keydown', handleKeyDown)
      document.body.style.overflow = 'hidden'
    }
    return () => {
      document.removeEventListener('keydown', handleKeyDown)
      document.body.style.overflow = 'unset'
    }
  }, [isOpen, handleKeyDown])

  if (!isOpen) return null

  const modalContent = (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      <div className="flex min-h-full items-center justify-center p-4">
        <div
          className="fixed inset-0 bg-black/60 backdrop-blur-sm transition-opacity"
          onClick={closeOnOverlayClick ? onClose : undefined}
          aria-hidden="true"
        />
        <div
          className={cn(
            'relative w-full bg-trustguard-surface border border-trustguard-border rounded-2xl shadow-2xl shadow-black/50 overflow-hidden',
            sizeClasses[size],
            className
          )}
        >
          <div className="flex items-start justify-between p-6 border-b border-trustguard-border">
            <div>
              <h2 className="text-xl font-bold text-white">{title}</h2>
              {description && <p className="text-trustguard-teal-light text-sm mt-1">{description}</p>}
            </div>
            {showCloseButton && (
              <button
                onClick={onClose}
                className="p-2 rounded-xl text-gray-400 hover:text-white hover:bg-trustguard-bg transition-colors flex-shrink-0 ml-4"
                aria-label="Close modal"
              >
                <X className="h-5 w-5" />
              </button>
            )}
          </div>
          <div className="p-6 max-h-[70vh] overflow-y-auto">
            {children}
          </div>
          {footer && (
            <div className="px-6 py-4 border-t border-trustguard-border flex items-center justify-end gap-3">
              {footer}
            </div>
          )}
        </div>
      </div>
    </div>
  )

  if (typeof window === 'undefined') return null

  return createPortal(modalContent, document.body)
}

interface ConfirmDialogProps {
  isOpen: boolean
  onClose: () => void
  onConfirm: () => void
  title: string
  message: string
  confirmText?: string
  cancelText?: string
  variant?: 'danger' | 'primary' | 'warning'
  loading?: boolean
}

export function ConfirmDialog({
  isOpen,
  onClose,
  onConfirm,
  title,
  message,
  confirmText = 'Confirm',
  cancelText = 'Cancel',
  variant = 'primary',
  loading = false,
}: ConfirmDialogProps) {
  const variantStyles = {
    danger: 'bg-trustguard-red hover:bg-trustguard-red/90',
    primary: 'bg-trustguard-teal hover:bg-trustguard-teal/90',
    warning: 'bg-trustguard-yellow hover:bg-trustguard-yellow/90 text-trustguard-bg',
  }

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={title}
      size="sm"
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={loading}>
            {cancelText}
          </Button>
          <Button className={variantStyles[variant]} onClick={onConfirm} loading={loading}>
            {confirmText}
          </Button>
        </>
      }
    >
      <p className="text-gray-300">{message}</p>
    </Modal>
  )
}

interface DrawerProps {
  isOpen: boolean
  onClose: () => void
  title: string
  description?: string
  children: React.ReactNode
  position?: 'left' | 'right'
  size?: 'sm' | 'md' | 'lg' | 'full'
  className?: string
}

const drawerSizeClasses = {
  sm: 'w-64',
  md: 'w-96',
  lg: 'w-[32rem]',
  full: 'w-full max-w-[90vw]',
}

const drawerPositionClasses = {
  left: 'left-0',
  right: 'right-0',
}

export function Drawer({
  isOpen,
  onClose,
  title,
  description,
  children,
  position = 'right',
  size = 'md',
  className,
}: DrawerProps) {
  const handleKeyDown = useCallback((e: KeyboardEvent) => {
    if (e.key === 'Escape') {
      onClose()
    }
  }, [onClose])

  useEffect(() => {
    if (isOpen) {
      document.addEventListener('keydown', handleKeyDown)
      document.body.style.overflow = 'hidden'
    }
    return () => {
      document.removeEventListener('keydown', handleKeyDown)
      document.body.style.overflow = 'unset'
    }
  }, [isOpen, handleKeyDown])

  if (!isOpen) return null

  const drawerContent = (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      <div className="fixed inset-0 bg-black/60 backdrop-blur-sm" onClick={onClose} aria-hidden="true" />
      <div
        className={cn(
          'fixed top-0 bottom-0 z-50 flex flex-col bg-trustguard-surface border border-trustguard-border shadow-2xl shadow-black/50',
          drawerPositionClasses[position],
          drawerSizeClasses[size],
          className
        )}
      >
        <div className="flex items-start justify-between p-6 border-b border-trustguard-border">
          <div>
            <h2 className="text-xl font-bold text-white">{title}</h2>
            {description && <p className="text-trustguard-teal-light text-sm mt-1">{description}</p>}
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-xl text-gray-400 hover:text-white hover:bg-trustguard-bg transition-colors"
            aria-label="Close drawer"
          >
            <X className="h-5 w-5" />
          </button>
        </div>
        <div className="flex-1 overflow-y-auto p-6">
          {children}
        </div>
      </div>
    </div>
  )

  if (typeof window === 'undefined') return null

  return createPortal(drawerContent, document.body)
}

interface ToastProps {
  id: string
  type: 'info' | 'success' | 'warning' | 'error'
  title: string
  message?: string
  duration?: number
  onClose: (id: string) => void
  action?: { label: string; onClick: () => void }
}

export function Toast({ id, type, title, message, duration = 5000, onClose, action }: ToastProps) {
  useEffect(() => {
    const timer = setTimeout(() => onClose(id), duration)
    return () => clearTimeout(timer)
  }, [id, duration, onClose])

  const typeStyles = {
    info: 'border-trustguard-teal bg-trustguard-teal/10',
    success: 'border-trustguard-green bg-trustguard-green/10',
    warning: 'border-trustguard-yellow bg-trustguard-yellow/10',
    error: 'border-trustguard-red bg-trustguard-red/10',
  }

  const typeIcons = {
    info: (
      <svg className="w-5 h-5 text-trustguard-teal" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
    ),
    success: (
      <svg className="w-5 h-5 text-trustguard-green" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
    ),
    warning: (
      <svg className="w-5 h-5 text-trustguard-yellow" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
      </svg>
    ),
    error: (
      <svg className="w-5 h-5 text-trustguard-red" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
    ),
  }

  return (
    <div className={cn('fixed bottom-6 right-6 z-50 flex items-start gap-3 p-4 rounded-2xl border shadow-2xl shadow-black/50 animate-slide-up', typeStyles[type])} style={{ maxWidth: '400px' }}>
      {typeIcons[type]}
      <div className="flex-1 min-w-0">
        <p className="font-medium text-white">{title}</p>
        {message && <p className="text-sm text-gray-300 mt-0.5">{message}</p>}
        {action && (
          <button
            onClick={() => { action.onClick(); onClose(id); }}
            className="mt-2 text-sm font-medium text-trustguard-teal hover:underline"
          >
            {action.label}
          </button>
        )}
      </div>
      <button onClick={() => onClose(id)} className="text-gray-400 hover:text-white transition-colors flex-shrink-0">
        <X className="h-5 w-5" />
      </button>
    </div>
  )
}

interface ToastContainerProps {
  toasts: Array<{
    id: string
    type: 'info' | 'success' | 'warning' | 'error'
    title: string
    message?: string
    duration?: number
    action?: { label: string; onClick: () => void }
  }>
  onClose: (id: string) => void
}

export function ToastContainer({ toasts, onClose }: ToastContainerProps) {
  return (
    <div className="fixed bottom-6 right-6 z-50 flex flex-col gap-2 pointer-events-none">
      {toasts.map(toast => (
        <Toast key={toast.id} {...toast} onClose={onClose} className="pointer-events-auto" />
      ))}
    </div>
  )
}

// Stepper component for multi-step forms
interface StepperProps {
  steps: { label: string; description?: string; icon?: React.ReactNode }[]
  currentStep: number
  onStepClick?: (step: number) => void
  className?: string
}

export function Stepper({ steps, currentStep, onStepClick, className }: StepperProps) {
  return (
    <div className={cn('flex items-center', className)}>
      {steps.map((step, index) => {
        const isActive = index === currentStep
        const isCompleted = index < currentStep
        const isLast = index === steps.length - 1

        return (
          <div key={index} className="flex flex-col items-center" onClick={() => onStepClick?.(index)} style={onStepClick ? { cursor: 'pointer' } : {}}>
            <div className={cn(
              'relative flex items-center justify-center w-10 h-10 rounded-full border-2 transition-all duration-300 z-10',
              isActive ? 'border-trustguard-teal bg-trustguard-teal text-trustguard-bg' :
              isCompleted ? 'border-trustguard-green bg-trustguard-green text-white' :
              'border-trustguard-border bg-trustguard-bg text-gray-400'
            )}>
              {isCompleted ? (
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
              ) : (
                step.icon || <span className="font-bold text-sm">{index + 1}</span>
              )}
            </div>
            <div className="mt-2 text-center">
              <p className={cn('text-sm font-medium', isActive || isCompleted ? 'text-white' : 'text-gray-400')}>{step.label}</p>
              {step.description && <p className="text-xs text-gray-500 mt-0.5 max-w-xs">{step.description}</p>}
            </div>
            {!isLast && (
              <div className={cn(
                'absolute top-5 left-1/2 w-full h-0.5 -ml-px',
                isCompleted ? 'bg-trustguard-green' : 'bg-trustguard-border'
              )} />
            )}
          </div>
        )
      })}
    </div>
  )
}