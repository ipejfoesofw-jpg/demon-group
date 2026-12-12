'use client'

import { Header } from '@/components/layout/Header'
import { Sidebar } from '@/components/layout/Sidebar'
import { RightPanel } from '@/components/layout/RightPanel'
import { LogPanel } from '@/components/layout/LogPanel'
import { useAppStore } from '@/store/useAppStore'
import { useEffect } from 'react'

// This layout will be used by all dashboard pages: /dashboard, /agents, /pipeline, /investigations, /redteam, /boardroom, /settings
export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode
}) {
  const { theme } = useAppStore()

  useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark')
    document.documentElement.classList.toggle('light', theme === 'light')
  }, [theme])

  return (
    <div className="relative flex min-h-screen">
      <Header />
      <Sidebar />
      <main
        className={`
          flex-1 transition-all duration-300
          lg:ml-64
          pt-16 md:pt-14
        `}
      >
        {children}
      </main>
      <RightPanel />
      <LogPanel />
    </div>
  )
}