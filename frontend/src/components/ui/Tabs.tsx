import { createContext, useContext, useState, ReactNode, useEffect, Dispatch, SetStateAction } from 'react'
import { cn } from '@/lib/utils'

interface TabsContextValue {
  activeTab: string
  setActiveTab: (tab: string) => void
  variant: 'line' | 'pills' | 'enclosed'
}

const TabsContext = createContext<TabsContextValue | null>(null)

type OnValueChange = Dispatch<SetStateAction<string>> | ((value: string) => void)

interface TabsProps {
  children: ReactNode
  defaultTab?: string
  variant?: 'line' | 'pills' | 'enclosed'
  onChange?: (tab: string) => void
  className?: string
  // Common API (shadcn/ui compatible)
  value?: string
  onValueChange?: OnValueChange
}

export function Tabs({ children, defaultTab, variant = 'line', onChange, value, onValueChange, className }: TabsProps) {
  const isControlled = value !== undefined
  const [activeTab, setActiveTab] = useState(defaultTab || '')

  // Sync with controlled value
  useEffect(() => {
    if (isControlled) {
      setActiveTab(value || '')
    }
  }, [value, isControlled])

  const handleSetActiveTab = (tab: string) => {
    if (!isControlled) {
      setActiveTab(tab)
    }
    onChange?.(tab)
    if (onValueChange) {
      // Handle both function and Dispatch<SetStateAction<string>> types
      try {
        onValueChange(tab)
      } catch {
        // Ignore if not callable
      }
    }
  }

  return (
    <TabsContext.Provider value={{ activeTab: isControlled ? value || '' : activeTab, setActiveTab: handleSetActiveTab, variant }}>
      <div data-tabs className={className}>{children}</div>
    </TabsContext.Provider>
  )
}

interface TabsListProps {
  children: ReactNode
  className?: string
}

export function TabsList({ children, className }: TabsListProps) {
  const context = useContext(TabsContext)
  if (!context) throw new Error('TabsList must be used within Tabs')

  return (
    <div
      className={cn(
        'flex gap-1 p-1 rounded-xl',
        context.variant === 'pills' && 'bg-trustguard-bg border border-trustguard-border',
        context.variant === 'enclosed' && 'bg-trustguard-bg border border-trustguard-border',
        className
      )}
      role="tablist"
    >
      {children}
    </div>
  )
}

interface TabProps {
  value: string
  children: ReactNode
  disabled?: boolean
  className?: string
}

// Support both Tab (our API) and TabsTrigger (common API)
export function Tab({ value, children, disabled, className }: TabProps) {
  const { activeTab, setActiveTab, variant } = useContext(TabsContext)!
  const isActive = activeTab === value

  const variants = {
    line: isActive
      ? 'text-trustguard-teal border-b-2 border-trustguard-teal'
      : 'text-gray-500 hover:text-white border-b-2 border-transparent',
    pills: isActive
      ? 'bg-trustguard-teal text-trustguard-bg shadow-lg'
      : 'text-gray-400 hover:text-white hover:bg-trustguard-surface',
    enclosed: isActive
      ? 'bg-trustguard-teal/20 text-trustguard-teal border border-trustguard-teal/30'
      : 'text-gray-400 hover:text-white hover:bg-trustguard-surface',
  }

  return (
    <button
      role="tab"
      aria-selected={isActive}
      aria-controls={`panel-${value}`}
      id={`tab-${value}`}
      disabled={disabled}
      onClick={() => !disabled && setActiveTab(value)}
      className={cn(
        'px-4 py-2 rounded-lg font-medium text-sm transition-all duration-200',
        'focus:outline-none focus:ring-2 focus:ring-trustguard-teal focus:ring-offset-2 focus:ring-offset-trustguard-bg',
        'disabled:opacity-50 disabled:cursor-not-allowed',
        variants[variant],
        className
      )}
    >
      {children}
    </button>
  )
}

// Alias for common API compatibility
export const TabsTrigger = Tab

interface TabsContentProps {
  children: ReactNode
  className?: string
  // Common API
  value?: string
}

export function TabsContent({ children, className, value }: TabsContentProps) {
  const context = useContext(TabsContext)
  if (!context) throw new Error('TabsContent must be used within Tabs')

  // If value is provided (common API), only render when active
  if (value !== undefined) {
    if (context.activeTab !== value) return null
    return (
      <div id={`panel-${value}`} role="tabpanel" aria-labelledby={`tab-${value}`} className={cn('animate-fade-in', className)}>
        {children}
      </div>
    )
  }

  // Otherwise render always (our API uses TabPanel)
  return (
    <div className={cn('mt-4', className)} role="tabpanel">
      {children}
    </div>
  )
}

interface TabPanelProps {
  value: string
  children: ReactNode
  className?: string
}

export function TabPanel({ value, children, className }: TabPanelProps) {
  const { activeTab } = useContext(TabsContext)!
  if (activeTab !== value) return null

  return (
    <div
      id={`panel-${value}`}
      role="tabpanel"
      aria-labelledby={`tab-${value}`}
      className={cn('animate-fade-in', className)}
    >
      {children}
    </div>
  )
}