'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { useAppStore } from '@/store/useAppStore'
import { cn } from '@/lib/utils'
import {
  LayoutDashboard,
  Users,
  GitBranch,
  Search,
  FileText,
  AlertTriangle,
  Settings,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react'

const navigation = [
  { href: '/', label: 'Town', icon: LayoutDashboard, view: 'town' as const },
  { href: '/dashboard', label: 'Dashboard', icon: LayoutDashboard, view: 'dashboard' as const },
  { href: '/agents', label: 'Agents', icon: Users, view: 'agents' as const },
  { href: '/pipeline', label: 'Pipeline', icon: GitBranch, view: 'pipeline' as const },
  { href: '/investigations', label: 'Investigations', icon: FileText, view: 'investigations' as const },
  { href: '/redteam', label: 'Red Team', icon: AlertTriangle, view: 'redteam' as const },
  { href: '/settings', label: 'Settings', icon: Settings, view: 'settings' as const },
]

export function Sidebar() {
  const pathname = usePathname()
  const { sidebarOpen, setSidebarOpen, theme } = useAppStore()

  return (
    <>
      <aside
        className={cn(
          'fixed top-0 left-0 z-50 h-full transition-all duration-300 ease-in-out',
          'bg-trustguard-bg/95 backdrop-blur-xl border-r border-trustguard-border',
          sidebarOpen ? 'w-64' : 'w-20',
          'lg:translate-x-0'
        )}
        aria-label="Main navigation"
      >
        <div className="flex flex-col h-full">
          <div className="flex items-center justify-between h-16 px-4 border-b border-trustguard-border">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-trustguard-teal to-trustguard-yellow flex items-center justify-center font-bold text-trustguard-bg text-lg flex-shrink-0">
                TG
              </div>
              {sidebarOpen && (
                <span className="font-bold text-xl text-white truncate">TrustGuard AI</span>
              )}
            </div>
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="p-1.5 rounded-lg text-gray-400 hover:text-white hover:bg-trustguard-surface transition-colors flex-shrink-0"
              aria-label={sidebarOpen ? 'Collapse sidebar' : 'Expand sidebar'}
            >
              {sidebarOpen ? <ChevronLeft className="h-5 w-5" /> : <ChevronRight className="h-5 w-5" />}
            </button>
          </div>

          <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1" aria-label="Navigation">
            {navigation.map((item) => {
              const isActive = pathname === item.href || (item.href !== '/' && pathname.startsWith(item.href))
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    'flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-200',
                    'focus:outline-none focus:ring-2 focus:ring-trustguard-teal focus:ring-offset-2 focus:ring-offset-trustguard-bg',
                    isActive
                      ? 'bg-trustguard-teal/20 text-trustguard-teal border border-trustguard-teal/30 shadow-lg shadow-trustguard-teal/10'
                      : 'text-gray-400 hover:text-white hover:bg-trustguard-surface/50',
                    !sidebarOpen && 'justify-center px-0'
                  )}
                  title={sidebarOpen ? undefined : item.label}
                  aria-current={isActive ? 'page' : undefined}
                >
                  <item.icon className="h-5 w-5 flex-shrink-0" aria-hidden="true" />
                  {sidebarOpen && <span className="truncate">{item.label}</span>}
                </Link>
              )
            })}
          </nav>

          <div className="p-3 border-t border-trustguard-border">
            {sidebarOpen ? (
              <div className="space-y-2">
                <p className="px-3 text-xs font-medium text-gray-500 uppercase tracking-wider">Quick Stats</p>
                <div className="grid grid-cols-2 gap-2 px-3">
                  <div className="p-3 rounded-xl bg-trustguard-surface border border-trustguard-border">
                    <p className="text-xs text-gray-400">Active Agents</p>
                    <p className="font-mono text-lg font-bold text-trustguard-teal">6</p>
                  </div>
                  <div className="p-3 rounded-xl bg-trustguard-surface border border-trustguard-border">
                    <p className="text-xs text-gray-400">Pipeline</p>
                    <p className="font-mono text-lg font-bold text-trustguard-yellow">Running</p>
                  </div>
                </div>
              </div>
            ) : (
              <div className="text-center text-gray-500 text-xs">Collapsed</div>
            )}
          </div>
        </div>
      </aside>

      <div
        className={cn(
          'fixed inset-0 z-40 bg-black/50 backdrop-blur-sm lg:hidden transition-opacity duration-300',
          sidebarOpen ? 'opacity-100 pointer-events-auto' : 'opacity-0 pointer-events-none'
        )}
        onClick={() => setSidebarOpen(false)}
        aria-hidden="true"
      />
    </>
  )
}
