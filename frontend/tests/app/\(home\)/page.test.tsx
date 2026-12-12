import { render, screen, fireEvent, waitFor, act } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import HomePage from '@/app/(home)/page'
import { useAgents } from '@/hooks/useAgents'
import { useWebSocket } from '@/hooks/useWebSocket'
import { useAppStore } from '@/store/useAppStore'

// Mock dependencies
jest.mock('@/hooks/useAgents')
jest.mock('@/hooks/useWebSocket')
jest.mock('@/store/useAppStore')
jest.mock('next/dynamic', () => ({
  __esModule: true,
  default: (loader: any) => {
    const Component = ({ agents, messages, onAgentClick }: any) => (
      <div data-testid="town-scene" className="h-full w-full">
        <div data-testid="town-scene-agents">
          {agents?.map((agent: any) => (
            <div key={agent.id} data-testid={`agent-${agent.id}`} onClick={() => onAgentClick?.(agent.id)}>
              {agent.name}
            </div>
          ))}
        </div>
      </div>
    )
    return Component
  },
}))

const mockUseAgents = useAgents as jest.MockedFunction<typeof useAgents>
const mockUseWebSocket = useWebSocket as jest.MockedFunction<typeof useWebSocket>
const mockUseAppStore = useAppStore as jest.MockedFunction<typeof useAppStore>

describe('HomePage', () => {
  const mockAgents = [
    { id: 'agent-1', name: 'Strategist', role: 'Strategy Lead', department: 'Strategy', status: 'idle' as const, color: 'bg-blue-500', emoji: '🎯', capabilities: ['planning'], metrics: {}, last_seen: new Date().toISOString() },
    { id: 'agent-2', name: 'Analyst', role: 'Data Analyst', department: 'Analytics', status: 'working' as const, color: 'bg-green-500', emoji: '📊', capabilities: ['data'], metrics: {}, last_seen: new Date().toISOString() },
  ]

  const mockMessages = [
    { id: 'msg-1', type: 'agent_status', topic: 'agents', payload: { status: 'working' }, timestamp: new Date().toISOString() },
  ]

  beforeEach(() => {
    jest.clearAllMocks()
    localStorage.clear()

    mockUseAgents.mockReturnValue({
      agents: mockAgents,
      agentsMap: new Map(mockAgents.map(a => [a.id, a])),
      loading: false,
      error: null,
      getAgent: jest.fn((id: string) => mockAgents.find(a => a.id === id)),
      getAgentsByDepartment: jest.fn(),
      getAllAgents: jest.fn(() => mockAgents),
      sendCommand: jest.fn().mockResolvedValue(undefined),
      refresh: jest.fn().mockResolvedValue(undefined),
    })

    mockUseWebSocket.mockReturnValue({
      status: { connected: true, connecting: false, error: null },
      messages: mockMessages,
      lastMessage: mockMessages[0],
      send: jest.fn(),
      subscribe: jest.fn(),
      unsubscribe: jest.fn(),
      subscribeAgent: jest.fn(),
      unsubscribeAgent: jest.fn(),
      requestHistory: jest.fn(),
      sendAgentCommand: jest.fn(),
      clearHistory: jest.fn(),
      connect: jest.fn().mockResolvedValue(undefined),
      disconnect: jest.fn(),
    })

    mockUseAppStore.mockReturnValue({
      rightPanelOpen: false,
      rightPanelContent: null,
      setRightPanelOpen: jest.fn(),
      sidebarOpen: true,
      logPanelOpen: true,
      logPanelHeight: 200,
      logPaused: false,
      theme: 'dark',
      notifications: [],
      activeView: 'town',
      setSidebarOpen: jest.fn(),
      toggleSidebar: jest.fn(),
      setLogPanelOpen: jest.fn(),
      setLogPanelHeight: jest.fn(),
      setLogPaused: jest.fn(),
      setTheme: jest.fn(),
      toggleTheme: jest.fn(),
      setActiveView: jest.fn(),
      addNotification: jest.fn(),
      removeNotification: jest.fn(),
      clearNotifications: jest.fn(),
    })
  })

  const renderHomePage = () => {
    return render(<HomePage />)
  }

  describe('Login prompt', () => {
    it('shows login prompt when no auth token', () => {
      localStorage.removeItem('auth_token')
      renderHomePage()

      expect(screen.getByText('TrustGuard AI')).toBeInTheDocument()
      expect(screen.getByText('Live Graphical Forensic Detection Company')).toBeInTheDocument()
      expect(screen.getByRole('link', { name: /sign in to continue/i })).toBeInTheDocument()
      expect(screen.getByRole('link', { name: /sign in to continue/i })).toHaveAttribute('href', '/login?callbackUrl=/')
    })
  })

  describe('Authenticated view', () => {
    beforeEach(() => {
      localStorage.setItem('auth_token', 'test-token')
    })

    it('renders TownScene with agents', () => {
      renderHomePage()

      expect(screen.getByTestId('town-scene')).toBeInTheDocument()
      expect(screen.getByTestId('agent-agent-1')).toBeInTheDocument()
      expect(screen.getByTestId('agent-agent-2')).toBeInTheDocument()
    })

    it('passes agents and messages to TownScene', () => {
      renderHomePage()

      const townScene = screen.getByTestId('town-scene')
      expect(townScene).toBeInTheDocument()
    })

    it('shows loading state initially', () => {
      mockUseAgents.mockReturnValue({
        ...mockUseAgents.mock.results[0].value,
        loading: true,
      })
      renderHomePage()

      expect(screen.getByText('Starting agent workforce...')).toBeInTheDocument()
    })

    it('shows error state when agents fail to load', () => {
      mockUseAgents.mockReturnValue({
        ...mockUseAgents.mock.results[0].value,
        loading: false,
        error: 'Failed to connect',
      })
      renderHomePage()

      expect(screen.getByText('Failed to load agents: Failed to connect')).toBeInTheDocument()
      expect(screen.getByRole('button', { name: /retry/i })).toBeInTheDocument()
    })

    it('shows empty state when no agents', () => {
      mockUseAgents.mockReturnValue({
        ...mockUseAgents.mock.results[0].value,
        loading: false,
        error: null,
        agents: [],
        getAllAgents: jest.fn(() => []),
        getAgent: jest.fn(() => undefined),
      })
      renderHomePage()

      expect(screen.getByText('No agents connected. Starting workforce...')).toBeInTheDocument()
    })

    it('opens right panel when agent clicked', () => {
      renderHomePage()

      const agentElement = screen.getByTestId('agent-agent-1')
      fireEvent.click(agentElement)

      expect(mockUseAppStore.mock.results[0].value.setRightPanelOpen).toHaveBeenCalledWith(true, 'Strategist')
    })

    it('displays kinetic words in background', () => {
      renderHomePage()

      expect(screen.getByText('detect')).toBeInTheDocument()
      expect(screen.getByText('verify')).toBeInTheDocument()
      expect(screen.getByText('attest')).toBeInTheDocument()
    })

    it('retry button reloads page on error', () => {
      mockUseAgents.mockReturnValue({
        ...mockUseAgents.mock.results[0].value,
        loading: false,
        error: 'Connection failed',
      })
      const reloadSpy = jest.spyOn(window.location, 'reload').mockImplementation(() => {})
      renderHomePage()

      fireEvent.click(screen.getByRole('button', { name: /retry/i }))
      expect(reloadSpy).toHaveBeenCalled()
      reloadSpy.mockRestore()
    })
  })

  describe('Agent interaction', () => {
    beforeEach(() => {
      localStorage.setItem('auth_token', 'test-token')
    })

    it('gets agent details via getAgent', () => {
      const getAgent = jest.fn((id: string) => mockAgents.find(a => a.id === id))
      mockUseAgents.mockReturnValue({
        ...mockUseAgents.mock.results[0].value,
        getAgent,
      })
      renderHomePage()

      const agentElement = screen.getByTestId('agent-agent-1')
      fireEvent.click(agentElement)

      expect(getAgent).toHaveBeenCalledWith('agent-1')
    })
  })
})