'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { cn } from '@/lib/utils'
import {
  LayoutDashboard,
  GitBranch,
  Users,
  Briefcase,
  Target,
  CheckSquare,
  FileText,
  BarChart3,
  DollarSign,
  ChevronLeft,
  ChevronRight,
  Building2,
  GraduationCap,
  ShieldCheck,
  Kanban,
} from 'lucide-react'

const companyNavigation = [
  {
    href: '/company/executive',
    label: 'Executive Dashboard',
    icon: LayoutDashboard,
    description: 'Company overview, KPIs, financial summary',
  },
  {
    href: '/company/organization',
    label: 'Organization Chart',
    icon: GitBranch,
    description: 'Interactive org chart with departments',
  },
  {
    href: '/company/employees',
    label: 'Employee Directory',
    icon: Users,
    description: 'Searchable, filterable employee list',
  },
  {
    href: '/company/hr',
    label: 'HR Dashboard',
    icon: Briefcase,
    description: 'Recruitment pipeline, onboarding tracking',
  },
  {
    href: '/company/skills',
    label: 'Skill Registry',
    icon: GraduationCap,
    description: 'HR Skill Academy with skill discovery',
  },
  {
    href: '/company/verification',
    label: 'Verification Center',
    icon: ShieldCheck,
    description: 'Verification queue, statistics, evidence review',
  },
  {
    href: '/company/projects',
    label: 'Project Portfolio',
    icon: Target,
    description: 'All projects with status, budget, timeline',
  },
  {
    href: '/company/tasks',
    label: 'Task Management',
    icon: Kanban,
    description: 'Kanban board, task details, verification',
  },
  {
    href: '/company/finance',
    label: 'Finance Dashboard',
    icon: DollarSign,
    description: 'Budget tracking, spending analysis, reports',
  },
]

export function CompanySidebar({ collapsed = false, onToggleCollapse }: { collapsed?: boolean; onToggleCollapse?: () => void }) {
  const pathname = usePathname()

  return (
    <aside
      className={cn(
        'fixed top-0 left-0 z-50 h-full transition-all duration-300 ease-in-out',
        'bg-trustguard-bg/95 backdrop-blur-xl border-r border-trustguard-border',
        collapsed ? 'w-20' : 'w-72',
        'lg:translate-x-0'
      )}
      aria-label="Company navigation"
    >
      <div className="flex flex-col h-full">
        <div className="flex items-center justify-between h-16 px-4 border-b border-trustguard-border">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-trustguard-teal to-trustguard-yellow flex items-center justify-center font-bold text-trustguard-bg text-lg flex-shrink-0">
              DG
            </div>
            {!collapsed && (
              <span className="font-bold text-xl text-white truncate">DEMON GROUP</span>
            )}
          </div>
          {onToggleCollapse && (
            <button
              onClick={onToggleCollapse}
              className="p-1.5 rounded-lg text-gray-400 hover:text-white hover:bg-trustguard-surface transition-colors flex-shrink-0"
              aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            >
              {collapsed ? <ChevronRight className="h-5 w-5" /> : <ChevronLeft className="h-5 w-5" />}
            </button>
          )}
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1" aria-label="Company navigation">
          {companyNavigation.map((item) => {
            const isActive = pathname === item.href || pathname.startsWith(item.href + '/')
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  'flex items-start gap-3 px-3 py-3 rounded-xl text-sm font-medium transition-all duration-200',
                  'focus:outline-none focus:ring-2 focus:ring-trustguard-teal focus:ring-offset-2 focus:ring-offset-trustguard-bg',
                  isActive
                    ? 'bg-trustguard-teal/20 text-trustguard-teal border border-trustguard-teal/30 shadow-lg shadow-trustguard-teal/10'
                    : 'text-gray-400 hover:text-white hover:bg-trustguard-surface/50',
                  !collapsed && 'items-center',
                  collapsed && 'justify-center px-0'
                )}
                title={collapsed ? item.label : undefined}
                aria-current={isActive ? 'page' : undefined}
              >
                <item.icon className="h-5 w-5 flex-shrink-0 mt-0.5" aria-hidden="true" />
                {!collapsed && (
                  <div className="flex-1 min-w-0">
                    <span className="block truncate">{item.label}</span>
                    <span className="block text-xs text-gray-500 truncate mt-0.5">{item.description}</span>
                  </div>
                )}
              </Link>
            )
          })}
        </nav>

        <div className="p-3 border-t border-trustguard-border">
          {!collapsed ? (
            <div className="space-y-2">
              <p className="px-3 text-xs font-medium text-gray-500 uppercase tracking-wider">Quick Actions</p>
              <div className="grid grid-cols-2 gap-2 px-3">
                <button className="p-3 rounded-xl bg-trustguard-surface border border-trustguard-border text-left hover:border-trustguard-teal/30 transition-colors">
                  <p className="text-xs text-gray-400">+ Employee</p>
                  <p className="font-mono text-sm font-bold text-trustguard-teal">Add</p>
                </button>
                <button className="p-3 rounded-xl bg-trustguard-surface border border-trustguard-border text-left hover:border-trustguard-teal/30 transition-colors">
                  <p className="text-xs text-gray-400">+ Project</p>
                  <p className="font-mono text-sm font-bold text-trustguard-yellow">Create</p>
                </button>
                <button className="p-3 rounded-xl bg-trustguard-surface border border-trustguard-border text-left hover:border-trustguard-teal/30 transition-colors">
                  <p className="text-xs text-gray-400">+ Skill</p>
                  <p className="font-mono text-sm font-bold text-trustguard-purple">Request</p>
                </button>
                <button className="p-3 rounded-xl bg-trustguard-surface border border-trustguard-border text-left hover:border-trustguard-teal/30 transition-colors">
                  <p className="text-xs text-gray-400">Report</p>
                  <p className="font-mono text-sm font-bold text-trustguard-green">Generate</p>
                </button>
              </div>
            </div>
          ) : (
            <div className="text-center text-gray-500 text-xs">Collapsed</div>
          )}
        </div>
      </div>

      <div
        className={cn(
          'fixed inset-0 z-40 bg-black/50 backdrop-blur-sm lg:hidden transition-opacity duration-300',
          !collapsed ? 'opacity-100 pointer-events-auto' : 'opacity-0 pointer-events-none'
        )}
        onClick={onToggleCollapse}
        aria-hidden="true"
      />
    </aside>
  )
}