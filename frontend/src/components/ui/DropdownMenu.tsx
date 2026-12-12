'use client'

import { createContext, useContext, useState, useRef, useEffect, ReactNode } from 'react'
import { createPortal } from 'react-dom'
import { cn } from '@/lib/utils'
import { ChevronRight, Check } from 'lucide-react'

interface DropdownMenuContextType {
  open: boolean
  onOpenChange: (open: boolean) => void
  triggerRef: React.RefObject<HTMLButtonElement>
  contentRef: React.RefObject<HTMLDivElement>
}

const DropdownMenuContext = createContext<DropdownMenuContextType | null>(null)

function useDropdownMenuContext() {
  const context = useContext(DropdownMenuContext)
  if (!context) {
    throw new Error('DropdownMenu components must be used within DropdownMenu')
  }
  return context
}

interface DropdownMenuProps {
  children: ReactNode
}

export function DropdownMenu({ children }: DropdownMenuProps) {
  const [open, setOpen] = useState(false)
  const triggerRef = useRef<HTMLButtonElement>(null)
  const contentRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (contentRef.current && !contentRef.current.contains(event.target as Node)) {
        if (triggerRef.current && !triggerRef.current.contains(event.target as Node)) {
          setOpen(false)
        }
      }
    }

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape') {
        setOpen(false)
      }
    }

    if (open) {
      document.addEventListener('mousedown', handleClickOutside)
      document.addEventListener('keydown', handleKeyDown)
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside)
      document.removeEventListener('keydown', handleKeyDown)
    }
  }, [open])

  return (
    <DropdownMenuContext.Provider value={{ open, onOpenChange: setOpen, triggerRef, contentRef }}>
      {children}
    </DropdownMenuContext.Provider>
  )
}

interface DropdownMenuTriggerProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  asChild?: boolean
}

export function DropdownMenuTrigger({ asChild = false, children, className, ...props }: DropdownMenuTriggerProps) {
  const { open, onOpenChange, triggerRef } = useDropdownMenuContext()

  const handleClick = () => {
    onOpenChange(!open)
  }

  const handleKeyDown = (event: React.KeyboardEvent) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault()
      onOpenChange(true)
    }
  }

  if (asChild && typeof children === 'function') {
    return children({ open, onOpenChange, ref: triggerRef })
  }

  return (
    <button
      ref={triggerRef}
      type="button"
      onClick={handleClick}
      onKeyDown={handleKeyDown}
      aria-haspopup="menu"
      aria-expanded={open}
      className={cn('inline-flex items-center gap-2', className)}
      {...props}
    >
      {children}
    </button>
  )
}

interface DropdownMenuContentProps extends React.HTMLAttributes<HTMLDivElement> {
  align?: 'start' | 'end' | 'center'
  sideOffset?: number
}

export function DropdownMenuContent({ className, align = 'start', sideOffset = 4, children, ...props }: DropdownMenuContentProps) {
  const { open, contentRef } = useDropdownMenuContext()

  if (!open) return null

  const portalContent = (
    <div
      ref={contentRef}
      className={cn(
        'fixed z-50 min-w-[8rem] bg-trustguard-surface border border-trustguard-border rounded-xl shadow-2xl shadow-black/50 py-1.5 animate-scale-in',
        className
      )}
      style={{ '--radix-dropdown-menu-content-transform-origin': 'center' }}
      {...props}
    >
      {children}
    </div>
  )

  return createPortal(portalContent, document.body)
}

interface DropdownMenuItemProps extends React.HTMLAttributes<HTMLDivElement> {
  disabled?: boolean
  inset?: boolean
  shortcut?: string
}

export function DropdownMenuItem({ className, disabled, inset, shortcut, children, onClick, ...props }: DropdownMenuItemProps) {
  const { onOpenChange } = useDropdownMenuContext()

  const handleClick = (event: React.MouseEvent) => {
    if (disabled) return
    onClick?.(event)
    onOpenChange(false)
  }

  const handleKeyDown = (event: React.KeyboardEvent) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault()
      if (!disabled) {
        onClick?.(event as any)
        onOpenChange(false)
      }
    }
  }

  return (
    <div
      role="menuitem"
      tabIndex={disabled ? -1 : 0}
      onClick={handleClick}
      onKeyDown={handleKeyDown}
      aria-disabled={disabled}
      className={cn(
        'relative flex cursor-default select-none items-center rounded-sm px-2 py-1.5 text-sm outline-none',
        'data-[state=checked]:bg-trustguard-teal/10 data-[highlighted]:bg-trustguard-bg/50 data-[highlighted]:text-white',
        'focus:bg-trustguard-bg/50 focus:text-white',
        disabled && 'pointer-events-none opacity-50',
        inset && 'pl-8',
        className
      )}
      {...props}
    >
      <span className="flex items-center gap-2">
        {children}
      </span>
      {shortcut && <span className="ml-auto text-xs text-gray-400">{shortcut}</span>}
    </div>
  )
}

interface DropdownMenuLabelProps extends React.HTMLAttributes<HTMLDivElement> {
  inset?: boolean
}

export function DropdownMenuLabel({ className, inset, ...props }: DropdownMenuLabelProps) {
  return (
    <div
      className={cn(
        'px-2 py-1.5 text-sm font-semibold text-trustguard-teal-light',
        inset && 'pl-8',
        className
      )}
      {...props}
    />
  )
}

interface DropdownMenuSeparatorProps extends React.HTMLAttributes<HTMLDivElement> {}

export function DropdownMenuSeparator({ className, ...props }: DropdownMenuSeparatorProps) {
  return (
    <div
      className={cn('-mx-1 my-1 h-px bg-trustguard-border', className)}
      {...props}
    />
  )
}

interface DropdownMenuShortcutProps {
  children: ReactNode
}

export function DropdownMenuShortcut({ children }: DropdownMenuShortcutProps) {
  return <span className="ml-auto text-xs text-gray-400">{children}</span>
}

interface DropdownMenuGroupProps {
  children: ReactNode
}

export function DropdownMenuGroup({ children }: DropdownMenuGroupProps) {
  return <div>{children}</div>
}

interface DropdownMenuSubContentProps extends React.HTMLAttributes<HTMLDivElement> {}

export function DropdownMenuSubContent({ className, children, ...props }: DropdownMenuSubContentProps) {
  const { open } = useDropdownMenuContext()

  if (!open) return null

  return (
    <div
      className={cn(
        'fixed z-50 min-w-[8rem] bg-trustguard-surface border border-trustguard-border rounded-xl shadow-2xl shadow-black/50 py-1.5 animate-scale-in',
        className
      )}
      {...props}
    >
      {children}
    </div>
  )
}

interface DropdownMenuSubTriggerProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  inset?: boolean
  children: ReactNode
}

export function DropdownMenuSubTrigger({ className, inset, children, ...props }: DropdownMenuSubTriggerProps) {
  const { open } = useDropdownMenuContext()

  return (
    <button
      type="button"
      aria-haspopup="menu"
      aria-expanded={open}
      className={cn(
        'flex cursor-default select-none items-center rounded-sm px-2 py-1.5 text-sm outline-none w-full',
        'focus:bg-trustguard-bg/50 focus:text-white',
        'data-[state=open]:bg-trustguard-bg/50 data-[state=open]:text-white',
        inset && 'pl-8',
        className
      )}
      {...props}
    >
      <span className="flex items-center gap-2">{children}</span>
      <ChevronRight className="ml-auto h-4 w-4 text-gray-400" />
    </button>
  )
}

interface DropdownMenuRadioGroupProps {
  children: ReactNode
  value: string
  onValueChange: (value: string) => void
}

export function DropdownMenuRadioGroup({ children, value, onValueChange }: DropdownMenuRadioGroupProps) {
  return (
    <div role="group" aria-label="Radio group">
      {children}
    </div>
  )
}

interface DropdownMenuRadioItemProps extends React.HTMLAttributes<HTMLDivElement> {
  value: string
  disabled?: boolean
}

export function DropdownMenuRadioItem({ className, disabled, value, children, ...props }: DropdownMenuRadioItemProps) {
  const { onOpenChange } = useDropdownMenuContext()

  const isSelected = value === useContext(RadioGroupContext)

  const handleClick = () => {
    if (disabled) return
    onValueChange(value)
    onOpenChange(false)
  }

  return (
    <div
      role="menuitemradio"
      aria-checked={isSelected}
      aria-disabled={disabled}
      tabIndex={disabled ? -1 : 0}
      onClick={handleClick}
      className={cn(
        'relative flex cursor-default select-none items-center rounded-sm px-2 py-1.5 text-sm outline-none',
        'focus:bg-trustguard-bg/50 focus:text-white',
        disabled && 'pointer-events-none opacity-50',
        className
      )}
      {...props}
    >
      <span className="flex items-center gap-2">
        {isSelected && <Check className="h-4 w-4 text-trustguard-teal" />}
        <span className={cn(isSelected ? 'font-medium' : '')}>{children}</span>
      </span>
    </div>
  )
}

const RadioGroupContext = createContext<string>('')