import { act, renderHook } from '@testing-library/react'
import { useAuthStore } from '@/store'
import { useRouter } from 'next/navigation'

// Mock next/navigation
jest.mock('next/navigation', () => ({
  useRouter: () => ({
    push: jest.fn(),
    replace: jest.fn(),
    refresh: jest.fn(),
  }),
}))

describe('useAuth', () => {
  beforeEach(() => {
    jest.clearAllMocks()
    localStorage.clear()
    // Reset store state
    useAuthStore.setState({ user: null, token: null, isAuthenticated: false })
  })

  describe('Initial state', () => {
    it('returns unauthenticated state by default', () => {
      const { result } = renderHook(() => useAuthStore())
      expect(result.current.user).toBeNull()
      expect(result.current.token).toBeNull()
      expect(result.current.isAuthenticated).toBe(false)
    })
  })

  describe('login', () => {
    it('sets user, token and authenticated state on login', () => {
      const { result } = renderHook(() => useAuthStore())
      const mockUser = { id: '1', email: 'test@test.com', name: 'Test User', role: 'admin' as const, created_at: new Date().toISOString() }
      const mockToken = 'mock-jwt-token'

      act(() => {
        result.current.login(mockUser, mockToken)
      })

      expect(result.current.user).toEqual(mockUser)
      expect(result.current.token).toBe(mockToken)
      expect(result.current.isAuthenticated).toBe(true)
    })

    it('persists auth state to localStorage', () => {
      const { result } = renderHook(() => useAuthStore())
      const mockUser = { id: '1', email: 'test@test.com', name: 'Test User', role: 'admin' as const, created_at: new Date().toISOString() }
      const mockToken = 'mock-jwt-token'

      act(() => {
        result.current.login(mockUser, mockToken)
      })

      expect(localStorage.setItem).toHaveBeenCalledWith(
        'auth-store',
        expect.stringContaining('"isAuthenticated":true')
      )
    })
  })

  describe('logout', () => {
    it('clears user, token and authenticated state on logout', () => {
      const { result } = renderHook(() => useAuthStore())
      const mockUser = { id: '1', email: 'test@test.com', name: 'Test User', role: 'admin' as const, created_at: new Date().toISOString() }
      const mockToken = 'mock-jwt-token'

      // First login
      act(() => {
        result.current.login(mockUser, mockToken)
      })

      // Then logout
      act(() => {
        result.current.logout()
      })

      expect(result.current.user).toBeNull()
      expect(result.current.token).toBeNull()
      expect(result.current.isAuthenticated).toBe(false)
    })

    it('clears localStorage on logout', () => {
      const { result } = renderHook(() => useAuthStore())
      const mockUser = { id: '1', email: 'test@test.com', name: 'Test User', role: 'admin' as const, created_at: new Date().toISOString() }
      const mockToken = 'mock-jwt-token'

      act(() => {
        result.current.login(mockUser, mockToken)
      })

      act(() => {
        result.current.logout()
      })

      expect(localStorage.removeItem).toHaveBeenCalledWith('auth_token')
    })
  })

  describe('updateUser', () => {
    it('updates user properties', () => {
      const { result } = renderHook(() => useAuthStore())
      const mockUser = { id: '1', email: 'test@test.com', name: 'Test User', role: 'admin' as const, created_at: new Date().toISOString() }
      const mockToken = 'mock-jwt-token'

      act(() => {
        result.current.login(mockUser, mockToken)
      })

      act(() => {
        result.current.updateUser({ name: 'Updated Name', email: 'updated@test.com' })
      })

      expect(result.current.user).toEqual({
        ...mockUser,
        name: 'Updated Name',
        email: 'updated@test.com',
      })
    })

    it('does nothing when user is null', () => {
      const { result } = renderHook(() => useAuthStore())

      act(() => {
        result.current.updateUser({ name: 'New Name' })
      })

      expect(result.current.user).toBeNull()
    })
  })

  describe('Persistence', () => {
    it('restores state from localStorage on init', () => {
      const storedState = {
        state: {
          user: { id: '1', email: 'persisted@test.com', name: 'Persisted User', role: 'analyst' as const, created_at: new Date().toISOString() },
          token: 'persisted-token',
          isAuthenticated: true,
        },
      }
      localStorage.setItem('auth-store', JSON.stringify(storedState))

      const { result } = renderHook(() => useAuthStore())

      expect(result.current.user).toEqual(storedState.state.user)
      expect(result.current.token).toBe(storedState.state.token)
      expect(result.current.isAuthenticated).toBe(true)
    })
  })

  describe('Token refresh scenario', () => {
    it('handles token refresh by updating token', () => {
      const { result } = renderHook(() => useAuthStore())
      const mockUser = { id: '1', email: 'test@test.com', name: 'Test User', role: 'admin' as const, created_at: new Date().toISOString() }
      const oldToken = 'old-token'
      const newToken = 'new-refreshed-token'

      act(() => {
        result.current.login(mockUser, oldToken)
      })

      expect(result.current.token).toBe(oldToken)

      // Simulate token refresh - login again with new token
      act(() => {
        result.current.login(mockUser, newToken)
      })

      expect(result.current.token).toBe(newToken)
      expect(result.current.isAuthenticated).toBe(true)
    })
  })
})