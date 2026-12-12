import React, { ReactElement } from 'react'
import { render, RenderOptions, RenderResult } from '@testing-library/react'
import { useAppStore } from '@/store/useAppStore'
import { useAuthStore } from '@/store'

// Mock providers
const mockAppStore = {
  sidebarOpen: true,
  rightPanelOpen: false,
  rightPanelContent: null,
  logPanelOpen: true,
  logPanelHeight: 200,
  logPaused: false,
  theme: 'dark' as const,
  notifications: [],
  activeView: 'town' as const,
  setSidebarOpen: jest.fn(),
  toggleSidebar: jest.fn(),
  setRightPanelOpen: jest.fn(),
  setLogPanelOpen: jest.fn(),
  setLogPanelHeight: jest.fn(),
  setLogPaused: jest.fn(),
  setTheme: jest.fn(),
  toggleTheme: jest.fn(),
  setActiveView: jest.fn(),
  addNotification: jest.fn(),
  removeNotification: jest.fn(),
  clearNotifications: jest.fn(),
}

const mockAuthStore = {
  user: null,
  token: null,
  isAuthenticated: false,
  login: jest.fn(),
  logout: jest.fn(),
  updateUser: jest.fn(),
}

jest.mock('@/store/useAppStore', () => ({
  useAppStore: () => mockAppStore,
}))

jest.mock('@/store', () => ({
  useAuthStore: () => mockAuthStore,
}))

interface CustomRenderOptions extends Omit<RenderOptions, 'wrapper'> {
  withAuth?: boolean
  user?: { id: string; email: string; name: string; role: 'admin' | 'analyst' | 'viewer'; created_at: string }
  token?: string
}

function customRender(
  ui: ReactElement,
  options: CustomRenderOptions = {}
): RenderResult {
  const { withAuth = false, user, token, ...renderOptions } = options

  if (withAuth) {
    mockAuthStore.user = user || {
      id: '1',
      email: 'test@test.com',
      name: 'Test User',
      role: 'admin',
      created_at: new Date().toISOString(),
    }
    mockAuthStore.token = token || 'mock-token'
    mockAuthStore.isAuthenticated = true
  } else {
    mockAuthStore.user = null
    mockAuthStore.token = null
    mockAuthStore.isAuthenticated = false
  }

  // Reset app store
  mockAppStore.sidebarOpen = true
  mockAppStore.rightPanelOpen = false
  mockAppStore.rightPanelContent = null
  mockAppStore.logPanelOpen = true
  mockAppStore.logPanelHeight = 200
  mockAppStore.logPaused = false
  mockAppStore.theme = 'dark'
  mockAppStore.notifications = []
  mockAppStore.activeView = 'town'

  return render(ui, renderOptions)
}

// Re-export everything from testing-library
export * from '@testing-library/react'
export { customRender as render }

// Helper to create mock WebSocket messages
export function createMockWSMessage(type: string, payload: any, topic = 'test'): any {
  return {
    type,
    topic,
    payload,
    timestamp: new Date().toISOString(),
  }
}

// Helper to wait for async operations
export function waitFor(ms: number): Promise<void> {
  return new Promise(resolve => setTimeout(resolve, ms))
}

// Helper to flush promises
export function flushPromises(): Promise<void> {
  return new Promise(resolve => setImmediate(resolve))
}

// Mock localStorage helpers
export const mockLocalStorage = {
  setToken: (token: string) => {
    localStorage.setItem('auth_token', token)
  },
  getToken: () => localStorage.getItem('auth_token'),
  clearToken: () => localStorage.removeItem('auth_token'),
  clear: () => localStorage.clear(),
}

// Mock router helpers
export const mockRouter = {
  push: jest.fn(),
  replace: jest.fn(),
  back: jest.fn(),
  refresh: jest.fn(),
  prefetch: jest.fn(),
}

// Test data factories
export const createMockAgent = (overrides: Partial<any> = {}) => ({
  id: 'agent-1',
  name: 'Test Agent',
  role: 'Test Role',
  department: 'Test Department',
  status: 'idle' as const,
  color: 'bg-blue-500',
  emoji: '🤖',
  capabilities: ['test'],
  metrics: {},
  last_seen: new Date().toISOString(),
  ...overrides,
})

export const createMockSession = (overrides: Partial<any> = {}) => ({
  id: 'session-1',
  topic: 'Test Session',
  status: 'active' as const,
  created_at: new Date().toISOString(),
  participants: [],
  messages: [],
  ...overrides,
})

export const createMockMessage = (overrides: Partial<any> = {}) => ({
  id: 'msg-1',
  session_id: 'session-1',
  user_id: 'user-1',
  user_name: 'Test User',
  content: 'Test message',
  timestamp: new Date().toISOString(),
  is_self: false,
  ...overrides,
})

export const createMockBoardroomAgent = (overrides: Partial<any> = {}) => ({
  id: 'agent-1',
  name: 'Test Agent',
  role: 'Test Role',
  department: 'Test Department',
  status: 'idle' as const,
  capabilities: ['test'],
  color: 'bg-blue-500',
  emoji: '🤖',
  ...overrides,
})