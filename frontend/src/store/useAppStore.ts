import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface UIState {
  sidebarOpen: boolean
  rightPanelOpen: boolean
  rightPanelContent: string | null
  logPanelOpen: boolean
  logPanelHeight: number
  logPaused: boolean
  theme: 'dark' | 'light'
  notifications: Notification[]
  activeView: 'town' | 'dashboard' | 'agents' | 'pipeline' | 'investigations' | 'redteam' | 'settings'
  setSidebarOpen: (open: boolean) => void
  toggleSidebar: () => void
  setRightPanelOpen: (open: boolean, content?: string) => void
  setLogPanelOpen: (open: boolean) => void
  setLogPanelHeight: (height: number) => void
  setLogPaused: (paused: boolean) => void
  setTheme: (theme: 'dark' | 'light') => void
  toggleTheme: () => void
  setActiveView: (view: UIState['activeView']) => void
  addNotification: (notification: Omit<Notification, 'id' | 'timestamp'>) => void
  removeNotification: (id: string) => void
  clearNotifications: () => void
}

interface Notification {
  id: string
  type: 'info' | 'success' | 'warning' | 'error'
  title: string
  message?: string
  timestamp: number
  duration?: number
}

export const useAppStore = create<UIState>()(
  persist(
    (set, get) => ({
      sidebarOpen: true,
      rightPanelOpen: false,
      rightPanelContent: null,
      logPanelOpen: true,
      logPanelHeight: 200,
      logPaused: false,
      theme: 'dark',
      notifications: [],
      activeView: 'town',

      setSidebarOpen: (open) => set({ sidebarOpen: open }),
      toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),

      setRightPanelOpen: (open, content?: string | null) => set({ rightPanelOpen: open, rightPanelContent: content ?? null }),
      setLogPanelOpen: (open) => set({ logPanelOpen: open }),
      setLogPanelHeight: (height) => set({ logPanelHeight: Math.max(100, Math.min(500, height)) }),
      setLogPaused: (paused) => set({ logPaused: paused }),

      setTheme: (theme) => {
        set({ theme })
        document.documentElement.classList.toggle('dark', theme === 'dark')
      },
      toggleTheme: () => set((state) => {
        const newTheme = state.theme === 'dark' ? 'light' : 'dark'
        document.documentElement.classList.toggle('dark', newTheme === 'dark')
        return { theme: newTheme }
      }),

      setActiveView: (view) => set({ activeView: view }),

      addNotification: (notification) => {
        const id = `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`
        const newNotification = { ...notification, id, timestamp: Date.now() }
        set((state) => ({ notifications: [newNotification, ...state.notifications].slice(0, 50) }))

        if (notification.duration !== 0) {
          setTimeout(() => {
            get().removeNotification(id)
          }, notification.duration || 5000)
        }
      },

      removeNotification: (id) => set((state) => ({
        notifications: state.notifications.filter((n) => n.id !== id)
      })),

      clearNotifications: () => set({ notifications: [] }),
    }),
    {
      name: 'trustguard-ui',
      partialize: (state) => ({
        sidebarOpen: state.sidebarOpen,
        logPanelOpen: state.logPanelOpen,
        logPanelHeight: state.logPanelHeight,
        theme: state.theme,
        activeView: state.activeView,
      }),
    }
  )
)
