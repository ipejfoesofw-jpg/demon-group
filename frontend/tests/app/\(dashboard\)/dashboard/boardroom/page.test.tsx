import { render, screen, fireEvent, waitFor, act } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import BoardroomPage from '@/app/(dashboard)/dashboard/boardroom/page'
import { useBoardroom } from '@/hooks/useBoardroom'
import { wsClient } from '@/lib/websocket'

// Mock dependencies
jest.mock('@/hooks/useBoardroom')
jest.mock('@/lib/websocket')
jest.mock('next/navigation', () => ({
  useRouter: () => ({ push: jest.fn(), refresh: jest.fn() }),
}))

const mockUseBoardroom = useBoardroom as jest.MockedFunction<typeof useBoardroom>
const mockWsClient = wsClient as jest.Mocked<typeof wsClient>

describe('BoardroomPage', () => {
  let messageHandler: (message: any) => void
  const mockSession = {
    id: 'session-1',
    topic: 'Strategic Planning',
    status: 'active' as const,
    created_at: new Date().toISOString(),
    participants: [
      { id: 'user-1', name: 'John Doe', role: 'CEO', is_agent: false },
      { id: 'agent-1', name: 'Strategist', role: 'Strategy', is_agent: true, emoji: '🎯' },
    ],
    messages: [
      { id: 'msg-1', session_id: 'session-1', user_id: 'user-1', user_name: 'John', content: 'Welcome to the boardroom', timestamp: new Date().toISOString(), is_self: false },
    ],
  }

  const mockAgents = [
    { id: 'agent-1', name: 'Strategist', role: 'Strategy Lead', department: 'Strategy', status: 'idle' as const, capabilities: ['planning', 'analysis'], color: 'bg-blue-500', emoji: '🎯' },
    { id: 'agent-2', name: 'Analyst', role: 'Data Analyst', department: 'Analytics', status: 'working' as const, capabilities: ['data', 'visualization'], color: 'bg-green-500', emoji: '📊' },
  ]

  beforeEach(() => {
    jest.clearAllMocks()
    localStorage.clear()

    // Setup WebSocket message handler capture
    mockWsClient.onMessage.mockImplementation((handler) => {
      messageHandler = handler
      return jest.fn()
    })

    mockWsClient.onConnectionChange.mockImplementation((handler) => {
      handler(true)
      return jest.fn()
    })

    mockWsClient.onError.mockImplementation((handler) => {
      return jest.fn()
    })

    mockWsClient.connect.mockResolvedValue(undefined)
    mockWsClient.send.mockResolvedValue(undefined)

    // Default mock return for useBoardroom
    mockUseBoardroom.mockReturnValue({
      sessions: [],
      activeSession: null,
      agents: mockAgents,
      loading: false,
      error: null,
      createSession: jest.fn().mockResolvedValue(undefined),
      joinSession: jest.fn().mockResolvedValue(undefined),
      leaveSession: jest.fn().mockResolvedValue(undefined),
      sendMessage: jest.fn().mockResolvedValue(undefined),
      startDeliberation: jest.fn().mockResolvedValue(undefined),
      endDeliberation: jest.fn().mockResolvedValue(undefined),
      vote: jest.fn().mockResolvedValue(undefined),
      getSession: jest.fn().mockResolvedValue(undefined),
    })
  })

  const renderBoardroom = () => {
    return render(<BoardroomPage />)
  }

  describe('Rendering', () => {
    it('renders page title and description', () => {
      renderBoardroom()
      expect(screen.getByText('Boardroom')).toBeInTheDocument()
      expect(screen.getByText('Strategic advisory sessions and agent deliberations')).toBeInTheDocument()
    })

    it('renders new session input and create button', () => {
      renderBoardroom()
      expect(screen.getByPlaceholderText('Enter session topic...')).toBeInTheDocument()
      expect(screen.getByRole('button', { name: /create/i })).toBeInTheDocument()
    })

    it('renders three tabs: Sessions, Agents, Analytics', () => {
      renderBoardroom()
      expect(screen.getByRole('tab', { name: /sessions/i })).toBeInTheDocument()
      expect(screen.getByRole('tab', { name: /agents/i })).toBeInTheDocument()
      expect(screen.getByRole('tab', { name: /analytics/i })).toBeInTheDocument()
    })

    it('shows empty state when no sessions', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        sessions: [],
        agents: mockAgents,
      })
      renderBoardroom()
      expect(screen.getByText('No active sessions')).toBeInTheDocument()
      expect(screen.getByText('Create a new boardroom session to start strategic deliberations')).toBeInTheDocument()
    })
  })

  describe('Session creation', () => {
    it('creates session when topic entered and create clicked', async () => {
      const createSession = jest.fn().mockResolvedValue(undefined)
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        createSession,
        sessions: [],
      })

      renderBoardroom()

      await userEvent.type(screen.getByPlaceholderText('Enter session topic...'), 'Q4 Planning')
      await userEvent.click(screen.getByRole('button', { name: /create/i }))

      expect(createSession).toHaveBeenCalledWith('Q4 Planning')
    })

    it('disables create button when topic is empty', () => {
      renderBoardroom()
      const createButton = screen.getByRole('button', { name: /create/i })
      expect(createButton).toBeDisabled()
    })

    it('disables create button when loading', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        loading: true,
      })
      renderBoardroom()
      expect(screen.getByRole('button', { name: /create/i })).toBeDisabled()
    })

    it('clears input after successful creation', async () => {
      const createSession = jest.fn().mockResolvedValue(undefined)
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        createSession,
        sessions: [],
      })

      renderBoardroom()

      await userEvent.type(screen.getByPlaceholderText('Enter session topic...'), 'Test Topic')
      await userEvent.click(screen.getByRole('button', { name: /create/i }))

      expect(screen.getByPlaceholderText('Enter session topic...')).toHaveValue('')
    })
  })

  describe('Sessions tab', () => {
    it('displays list of sessions', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        sessions: [mockSession],
        agents: mockAgents,
      })
      renderBoardroom()

      expect(screen.getByText('Strategic Planning')).toBeInTheDocument()
      expect(screen.getByText('2 participants')).toBeInTheDocument()
    })

    it('shows active session indicator', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        sessions: [mockSession],
        agents: mockAgents,
      })
      renderBoardroom()

      expect(screen.getByText('Active')).toBeInTheDocument()
    })

    it('shows Join button for active sessions not joined', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        sessions: [mockSession],
        activeSession: null,
        agents: mockAgents,
      })
      renderBoardroom()

      expect(screen.getByRole('button', { name: /join/i })).toBeInTheDocument()
    })

    it('shows Leave button for active session that is joined', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        sessions: [mockSession],
        activeSession: mockSession,
        agents: mockAgents,
      })
      renderBoardroom()

      expect(screen.getByRole('button', { name: /leave/i })).toBeInTheDocument()
    })

    it('shows Ended badge for ended sessions', () => {
      const endedSession = { ...mockSession, status: 'ended' as const }
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        sessions: [endedSession],
        agents: mockAgents,
      })
      renderBoardroom()

      expect(screen.getByText('Ended')).toBeInTheDocument()
    })

    it('calls joinSession when Join clicked', async () => {
      const joinSession = jest.fn().mockResolvedValue(undefined)
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        joinSession,
        sessions: [mockSession],
        activeSession: null,
        agents: mockAgents,
      })
      renderBoardroom()

      await userEvent.click(screen.getByRole('button', { name: /join/i }))
      expect(joinSession).toHaveBeenCalledWith('session-1')
    })

    it('calls leaveSession when Leave clicked', async () => {
      const leaveSession = jest.fn().mockResolvedValue(undefined)
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        leaveSession,
        sessions: [mockSession],
        activeSession: mockSession,
        agents: mockAgents,
      })
      renderBoardroom()

      await userEvent.click(screen.getByRole('button', { name: /leave/i }))
      expect(leaveSession).toHaveBeenCalled()
    })
  })

  describe('Active session chat', () => {
    beforeEach(() => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        sessions: [mockSession],
        activeSession: mockSession,
        agents: mockAgents,
      })
    })

    it('displays active session header with topic', () => {
      renderBoardroom()
      expect(screen.getByText('Strategic Planning')).toBeInTheDocument()
      expect(screen.getByText('Session ID: session-1')).toBeInTheDocument()
    })

    it('displays messages in chat', () => {
      renderBoardroom()
      expect(screen.getByText('Welcome to the boardroom')).toBeInTheDocument()
      expect(screen.getByText('John')).toBeInTheDocument()
    })

    it('shows message input and send button', () => {
      renderBoardroom()
      expect(screen.getByPlaceholderText('Type a message or ask the boardroom...')).toBeInTheDocument()
      expect(screen.getByRole('button', { name: /send/i })).toBeInTheDocument()
    })

    it('sends message when send button clicked', async () => {
      const sendMessage = jest.fn().mockResolvedValue(undefined)
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        sendMessage,
        sessions: [mockSession],
        activeSession: mockSession,
        agents: mockAgents,
      })
      renderBoardroom()

      await userEvent.type(screen.getByPlaceholderText('Type a message or ask the boardroom...'), 'Hello agents')
      await userEvent.click(screen.getByRole('button', { name: /send/i }))

      expect(sendMessage).toHaveBeenCalledWith('session-1', 'Hello agents')
    })

    it('sends message on Enter key press', async () => {
      const sendMessage = jest.fn().mockResolvedValue(undefined)
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        sendMessage,
        sessions: [mockSession],
        activeSession: mockSession,
        agents: mockAgents,
      })
      renderBoardroom()

      await userEvent.type(screen.getByPlaceholderText('Type a message or ask the boardroom...'), 'Hello agents{enter}')

      expect(sendMessage).toHaveBeenCalledWith('session-1', 'Hello agents')
    })

    it('does not send on Shift+Enter', async () => {
      const sendMessage = jest.fn().mockResolvedValue(undefined)
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        sendMessage,
        sessions: [mockSession],
        activeSession: mockSession,
        agents: mockAgents,
      })
      renderBoardroom()

      await userEvent.type(screen.getByPlaceholderText('Type a message or ask the boardroom...'), 'Hello{shift>}{enter}{/shift}')

      expect(sendMessage).not.toHaveBeenCalled()
    })

    it('disables send button when message is empty', () => {
      renderBoardroom()
      expect(screen.getByRole('button', { name: /send/i })).toBeDisabled()
    })

    it('disables send button when loading', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        loading: true,
        sessions: [mockSession],
        activeSession: mockSession,
        agents: mockAgents,
      })
      renderBoardroom()
      expect(screen.getByRole('button', { name: /send/i })).toBeDisabled()
    })

    it('clears input after sending', async () => {
      const sendMessage = jest.fn().mockResolvedValue(undefined)
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        sendMessage,
        sessions: [mockSession],
        activeSession: mockSession,
        agents: mockAgents,
      })
      renderBoardroom()

      await userEvent.type(screen.getByPlaceholderText('Type a message or ask the boardroom...'), 'Test message')
      await userEvent.click(screen.getByRole('button', { name: /send/i }))

      expect(screen.getByPlaceholderText('Type a message or ask the boardroom...')).toHaveValue('')
    })
  })

  describe('Agents tab', () => {
    it('displays all agents in grid', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        agents: mockAgents,
      })
      renderBoardroom()

      // Switch to agents tab
      fireEvent.click(screen.getByRole('tab', { name: /agents/i }))

      expect(screen.getByText('Strategist')).toBeInTheDocument()
      expect(screen.getByText('Strategy Lead')).toBeInTheDocument()
      expect(screen.getByText('Analyst')).toBeInTheDocument()
      expect(screen.getByText('Data Analyst')).toBeInTheDocument()
    })

    it('shows agent department badge', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        agents: mockAgents,
      })
      renderBoardroom()

      fireEvent.click(screen.getByRole('tab', { name: /agents/i }))

      expect(screen.getByText('Strategy')).toBeInTheDocument()
      expect(screen.getByText('Analytics')).toBeInTheDocument()
    })

    it('shows agent status badge', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        agents: mockAgents,
      })
      renderBoardroom()

      fireEvent.click(screen.getByRole('tab', { name: /agents/i }))

      expect(screen.getByText('idle')).toBeInTheDocument()
      expect(screen.getByText('working')).toBeInTheDocument()
    })

    it('shows agent capabilities as badges', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        agents: mockAgents,
      })
      renderBoardroom()

      fireEvent.click(screen.getByRole('tab', { name: /agents/i }))

      expect(screen.getByText('planning')).toBeInTheDocument()
      expect(screen.getByText('analysis')).toBeInTheDocument()
      expect(screen.getByText('data')).toBeInTheDocument()
      expect(screen.getByText('visualization')).toBeInTheDocument()
    })
  })

  describe('Analytics tab', () => {
    it('displays analytics cards', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        sessions: [mockSession, { ...mockSession, id: 'session-2', status: 'ended' }],
        agents: mockAgents,
      })
      renderBoardroom()

      fireEvent.click(screen.getByRole('tab', { name: /analytics/i }))

      expect(screen.getByText('Total Sessions')).toBeInTheDocument()
      expect(screen.getByText('2')).toBeInTheDocument() // total sessions
      expect(screen.getByText('Active Sessions')).toBeInTheDocument()
      expect(screen.getByText('1')).toBeInTheDocument() // active sessions
      expect(screen.getByText('Registered Agents')).toBeInTheDocument()
      expect(screen.getByText('2')).toBeInTheDocument() // agents count
      expect(screen.getByText('Avg. Session Duration')).toBeInTheDocument()
    })

    it('shows recent activity list', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        sessions: [mockSession],
        agents: mockAgents,
      })
      renderBoardroom()

      fireEvent.click(screen.getByRole('tab', { name: /analytics/i }))

      expect(screen.getByText('Recent Activity')).toBeInTheDocument()
      expect(screen.getByText('Strategic Planning')).toBeInTheDocument()
    })
  })

  describe('Tab switching', () => {
    it('switches between tabs correctly', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        sessions: [mockSession],
        agents: mockAgents,
      })
      renderBoardroom()

      // Default should be sessions
      expect(screen.getByText('Strategic Planning')).toBeInTheDocument()

      // Switch to agents
      fireEvent.click(screen.getByRole('tab', { name: /agents/i }))
      expect(screen.getByText('Strategist')).toBeInTheDocument()
      expect(screen.queryByText('Strategic Planning')).not.toBeInTheDocument()

      // Switch to analytics
      fireEvent.click(screen.getByRole('tab', { name: /analytics/i }))
      expect(screen.getByText('Total Sessions')).toBeInTheDocument()
    })
  })

  describe('Loading and error states', () => {
    it('shows loading state', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        loading: true,
      })
      renderBoardroom()

      expect(screen.getByText('Loading sessions...')).toBeInTheDocument()
    })

    it('shows error message', () => {
      mockUseBoardroom.mockReturnValue({
        ...mockUseBoardroom.mock.results[0].value,
        error: 'Failed to load sessions',
      })
      renderBoardroom()

      expect(screen.getByText('Failed to load sessions')).toBeInTheDocument()
    })
  })
})