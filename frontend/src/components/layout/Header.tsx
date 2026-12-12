'use client'

import { useAppStore } from '@/store/useAppStore'
import { cn, formatDuration } from '@/lib/utils'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Wifi, WifiOff, Zap, Brain, Shield, TrendingUp, Menu, Sun, Moon } from 'lucide-react'
import { useWebSocket } from '@/hooks/useWebSocket'

export function Header() {
  const { status } = useWebSocket()
  const { theme, toggleTheme, toggleSidebar, sidebarOpen } = useAppStore()

  const stats = [
    { icon: Brain, label: 'Jobs', value: '1,234', color: 'text-trustguard-yellow' },
    { icon: Shield, label: 'Detections', value: '567', color: 'text-trustguard-green' },
    { icon: TrendingUp, label: 'Attestations', value: '89', color: 'text-trustguard-teal' },
    { icon: Zap, label: 'Flip Rate', value: '2.3%', color: 'text-trustguard-red' },
  ]

  return (
    <header className={cn(
      'fixed top-0 left-0 right-0 z-40',
      'bg-trustguard-bg/95 backdrop-blur-xl border-b border-trustguard-border',
      'transition-transform duration-300',
      sidebarOpen ? 'lg:ml-64' : 'lg:ml-0'
    )}>
      <div className="max-w-full mx-auto px-4 md:px-6">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 h-16 md:h-14">
          <div className="flex items-center gap-3">
            <Button
              variant="ghost"
              size="icon"
              onClick={toggleSidebar}
              className="lg:hidden text-white hover:bg-trustguard-surface"
              aria-label="Toggle sidebar"
            >
              <Menu className="h-5 w-5" />
            </Button>
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-trustguard-teal to-trustguard-yellow flex items-center justify-center font-bold text-trustguard-bg text-lg">
              TG
            </div>
            <div className="hidden sm:block">
              <h1 className="font-bold text-xl tracking-tight text-white">TrustGuard AI</h1>
              <p className="text-trustguard-teal-light text-xs">Live Graphical Forensic Detection Company</p>
            </div>
          </div>

          <div className="flex flex-col sm:flex-row items-center gap-3 w-full sm:w-auto">
            <div className="flex items-center gap-4 hidden md:flex">
              {stats.map((stat, i) => (
                <div key={i} className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-trustguard-surface/50 border border-trustguard-border/50">
                  <stat.icon className={`h-4 w-4 ${stat.color}`} />
                  <div>
                    <p className="text-xs text-gray-400">{stat.label}</p>
                    <p className="font-mono text-sm font-bold {stat.color}">{stat.value}</p>
                  </div>
                </div>
              ))}
            </div>

            <div className="flex items-center gap-2">
              <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-trustguard-surface border border-trustguard-border">
                <span
                  className={cn(
                    'w-2 h-2 rounded-full',
                    status.connected ? 'bg-trustguard-green' : 'bg-trustguard-red'
                  )}
                />
                <span className="text-sm font-medium text-white">
                  {status.connected ? 'LIVE' : status.connecting ? 'CONNECTING...' : 'OFFLINE'}
                </span>
              </div>

              <Button
                variant="ghost"
                size="icon"
                onClick={toggleTheme}
                className="text-white hover:bg-trustguard-surface"
                aria-label={theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}
              >
                {theme === 'dark' ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
              </Button>
            </div>
          </div>
        </div>
      </div>
    </header>
  )
}
