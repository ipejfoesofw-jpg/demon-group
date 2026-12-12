import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { Audit, Vulnerability, User } from '@/types'

export { useAppStore } from './useAppStore'

interface AuditState {
  audits: Audit[]
  currentAudit: Audit | null
  vulnerabilities: Vulnerability[]
  loading: boolean
  error: string | null
  setAudits: (audits: Audit[]) => void
  addAudit: (audit: Audit) => void
  updateAudit: (audit: Audit) => void
  removeAudit: (id: string) => void
  setCurrentAudit: (audit: Audit | null) => void
  setVulnerabilities: (vulns: Vulnerability[]) => void
  addVulnerability: (vuln: Vulnerability) => void
  updateVulnerability: (vuln: Vulnerability) => void
  setLoading: (loading: boolean) => void
  setError: (error: string | null) => void
}

export const useAuditStore = create<AuditState>()(
  persist(
    (set) => ({
      audits: [],
      currentAudit: null,
      vulnerabilities: [],
      loading: false,
      error: null,
      setAudits: (audits) => set({ audits }),
      addAudit: (audit) => set((state) => ({ audits: [audit, ...state.audits] })),
      updateAudit: (audit) =>
        set((state) => ({
          audits: state.audits.map((a) => (a.id === audit.id ? audit : a)),
          currentAudit: state.currentAudit?.id === audit.id ? audit : state.currentAudit,
        })),
      removeAudit: (id) =>
        set((state) => ({
          audits: state.audits.filter((a) => a.id !== id),
          currentAudit: state.currentAudit?.id === id ? null : state.currentAudit,
        })),
      setCurrentAudit: (audit) => set({ currentAudit: audit }),
      setVulnerabilities: (vulnerabilities) => set({ vulnerabilities }),
      addVulnerability: (vuln) =>
        set((state) => ({ vulnerabilities: [...state.vulnerabilities, vuln] })),
      updateVulnerability: (vuln) =>
        set((state) => ({
          vulnerabilities: state.vulnerabilities.map((v) => (v.id === vuln.id ? vuln : v)),
        })),
      setLoading: (loading) => set({ loading }),
      setError: (error) => set({ error }),
    }),
    {
      name: 'audit-store',
      partialize: (state) => ({
        audits: state.audits,
        currentAudit: state.currentAudit,
      }),
    }
  )
)

interface UIState {
  sidebarOpen: boolean
  theme: 'dark' | 'light'
  notifications: Array<{
    id: string
    type: 'success' | 'error' | 'warning' | 'info'
    message: string
  }>
  toggleSidebar: () => void
  setSidebarOpen: (open: boolean) => void
  setTheme: (theme: 'dark' | 'light') => void
  addNotification: (notification: Omit<UIState['notifications'][0], 'id'>) => void
  removeNotification: (id: string) => void
}

export const useUIStore = create<UIState>()(
  persist(
    (set) => ({
      sidebarOpen: true,
      theme: 'dark',
      notifications: [],
      toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
      setSidebarOpen: (open) => set({ sidebarOpen: open }),
      setTheme: (theme) => set({ theme }),
      addNotification: (notification) =>
        set((state) => ({
          notifications: [
            ...state.notifications,
            { ...notification, id: Date.now().toString() },
          ],
        })),
      removeNotification: (id) =>
        set((state) => ({
          notifications: state.notifications.filter((n) => n.id !== id),
        })),
    }),
    {
      name: 'ui-store',
    }
  )
)

interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  login: (user: User, token: string) => void
  logout: () => void
  updateUser: (user: Partial<User>) => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      login: (user, token) => set({ user, token, isAuthenticated: true }),
      logout: () => set({ user: null, token: null, isAuthenticated: false }),
      updateUser: (userData) =>
        set((state) => ({
          user: state.user ? { ...state.user, ...userData } : null,
        })),
    }),
    {
      name: 'auth-store',
    }
  )
)