'use client'

import { useState } from 'react'
import { CompanySidebar } from '@/components/company/CompanySidebar'
import { useAppStore } from '@/store/useAppStore'
import { useEffect } from 'react'
import { cn } from '@/lib/utils'
import { Menu, Bell, User, LogOut, Moon, Sun, ChevronDown } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/Avatar'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/DropdownMenu'

export default function CompanyLayout({
  children,
}: {
  children: React.ReactNode
}) {
  const { theme, toggleTheme, sidebarOpen, setSidebarOpen, notifications, removeNotification } = useAppStore()
  const [companySidebarCollapsed, setCompanySidebarCollapsed] = useState(false)
  const [userMenuOpen, setUserMenuOpen] = useState(false)

  useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark')
    document.documentElement.classList.toggle('light', theme === 'light')
  }, [theme])

  return (
    <div className="relative flex min-h-screen">
      <CompanySidebar
        collapsed={companySidebarCollapsed}
        onToggleCollapse={() => setCompanySidebarCollapsed(!companySidebarCollapsed)}
      />

      <main
        className={cn(
          'flex-1 transition-all duration-300',
          companySidebarCollapsed ? 'lg:ml-20' : 'lg:ml-72',
          'pt-16 md:pt-14'
        )}
      >
        <header className={cn(
          'fixed top-0 left-0 right-0 z-40',
          'bg-trustguard-bg/95 backdrop-blur-xl border-b border-trustguard-border',
          'transition-transform duration-300',
          companySidebarCollapsed ? 'lg:ml-20' : 'lg:ml-72'
        )}>
          <div className="max-w-full mx-auto px-4 md:px-6">
            <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 h-16 md:h-14">
              <div className="flex items-center gap-3">
                <Button
                  variant="ghost"
                  size="icon"
                  onClick={() => setCompanySidebarCollapsed(!companySidebarCollapsed)}
                  className="lg:hidden text-white hover:bg-trustguard-surface"
                  aria-label="Toggle sidebar"
                >
                  <Menu className="h-5 w-5" />
                </Button>
                <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-trustguard-teal to-trustguard-yellow flex items-center justify-center font-bold text-trustguard-bg text-lg">
                  DG
                </div>
                <div className="hidden sm:block">
                  <h1 className="font-bold text-xl tracking-tight text-white">DEMON GROUP</h1>
                  <p className="text-trustguard-teal-light text-xs">Company Operating System</p>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <div className="relative">
                  <Button variant="ghost" size="icon" className="relative text-white hover:bg-trustguard-surface">
                    <Bell className="h-5 w-5" />
                    {notifications.length > 0 && (
                      <span className="absolute -top-1 -right-1 w-5 h-5 bg-trustguard-red text-white text-xs font-bold rounded-full flex items-center justify-center">
                        {notifications.length > 9 ? '9+' : notifications.length}
                      </span>
                    )}
                  </Button>
                  {notifications.length > 0 && (
                    <div className="absolute right-0 top-full mt-2 w-80 bg-trustguard-surface border border-trustguard-border rounded-2xl shadow-2xl shadow-black/50 py-2 z-50">
                      {notifications.slice(0, 5).map(notification => (
                        <div key={notification.id} className="px-4 py-3 hover:bg-trustguard-bg/50 cursor-pointer border-b border-trustguard-border last:border-0" onClick={() => removeNotification(notification.id)}>
                          <p className="font-medium text-white text-sm">{notification.title}</p>
                          {notification.message && <p className="text-gray-400 text-xs mt-0.5">{notification.message}</p>}
                          <p className="text-gray-500 text-xs mt-1">{new Date(notification.timestamp).toLocaleTimeString()}</p>
                        </div>
                      ))}
                      {notifications.length > 5 && (
                        <div className="px-4 py-2 text-center text-trustguard-teal text-sm hover:bg-trustguard-bg/50">
                          View all {notifications.length} notifications
                        </div>
                      )}
                    </div>
                  )}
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

                <DropdownMenu>
                  <DropdownMenuTrigger asChild>
                    <Button variant="ghost" className="flex items-center gap-2 px-3 py-1.5 rounded-xl hover:bg-trustguard-surface">
                      <Avatar className="h-8 w-8">
                        <AvatarImage src="/avatar.png" alt="User" />
                        <AvatarFallback>DG</AvatarFallback>
                      </Avatar>
                      <span className="hidden sm:block text-sm font-medium text-white">Admin User</span>
                      <ChevronDown className="h-4 w-4 text-gray-400" />
                    </Button>
                  </DropdownMenuTrigger>
                  <DropdownMenuContent align="end" className="w-56 bg-trustguard-surface border-trustguard-border">
                    <DropdownMenuLabel className="text-white">Account</DropdownMenuLabel>
                    <DropdownMenuSeparator className="border-trustguard-border" />
                    <DropdownMenuItem className="text-white hover:bg-trustguard-teal/10">
                      <User className="h-4 w-4 mr-2" /> Profile
                    </DropdownMenuItem>
                    <DropdownMenuItem className="text-white hover:bg-trustguard-teal/10">
                      <Moon className="h-4 w-4 mr-2" /> {theme === 'dark' ? 'Light Mode' : 'Dark Mode'}
                    </DropdownMenuItem>
                    <DropdownMenuSeparator className="border-trustguard-border" />
                    <DropdownMenuItem className="text-trustguard-red hover:bg-trustguard-red/10" onClick={() => {}}>
                      <LogOut className="h-4 w-4 mr-2" /> Sign Out
                    </DropdownMenuItem>
                  </DropdownMenuContent>
                </DropdownMenu>
              </div>
            </div>
          </div>
        </header>

        <div className="pt-16 md:pt-14 pb-8 px-4 md:px-6">
          <div className="max-w-full mx-auto">
            {children}
          </div>
        </div>
      </main>
    </div>
  )
}