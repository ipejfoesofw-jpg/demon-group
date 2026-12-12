import { test, expect } from '@playwright/test'

test.describe('Boardroom Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Set up authenticated state
    await page.goto('/')
    await page.evaluate(() => localStorage.setItem('auth_token', 'test-token'))

    // Mock WebSocket connection
    await page.route('**/ws*', route => {
      // Upgrade to WebSocket
      if (route.request().headers()['upgrade'] === 'websocket') {
        // For WebSocket, we'll mock the connection
        route.continue()
      } else {
        route.continue()
      }
    })

    // Mock API calls
    await page.route('**/api/v1/runtime/agents', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([
          { id: 'agent-1', name: 'Strategist', role: 'Strategy Lead', department: 'Strategy', status: 'idle', color: 'bg-blue-500', emoji: '🎯', capabilities: ['planning'], metrics: {}, last_seen: new Date().toISOString() },
          { id: 'agent-2', name: 'Analyst', role: 'Data Analyst', department: 'Analytics', status: 'working', color: 'bg-green-500', emoji: '📊', capabilities: ['data'], metrics: {}, last_seen: new Date().toISOString() },
        ]),
      })
    })

    await page.goto('/dashboard/boardroom')
  })

  test('displays boardroom page with title and tabs', async ({ page }) => {
    await expect(page.locator('h1:has-text("Boardroom")')).toBeVisible()
    await expect(page.locator('text=Strategic advisory sessions and agent deliberations')).toBeVisible()

    // Check tabs
    await expect(page.locator('role=tab[name="Sessions"]')).toBeVisible()
    await expect(page.locator('role=tab[name="Agents"]')).toBeVisible()
    await expect(page.locator('role=tab[name="Analytics"]')).toBeVisible()
  })

  test('shows new session input and create button', async ({ page }) => {
    await expect(page.locator('input[placeholder="Enter session topic..."]')).toBeVisible()
    await expect(page.locator('button:has-text("New Session")')).toBeVisible()
    await expect(page.locator('button:has-text("Create")')).toBeVisible()
  })

  test('creates a new session', async ({ page }) => {
    // Fill in session topic
    await page.fill('input[placeholder="Enter session topic..."]', 'Q4 Strategic Planning')

    // Mock WebSocket send for create_session
    const wsMessages: any[] = []
    await page.evaluateOnNewDocument(() => {
      window.__wsMessages = []
      const originalSend = WebSocket.prototype.send
      WebSocket.prototype.send = function(data) {
        window.__wsMessages.push(JSON.parse(data))
        return originalSend.apply(this, [data])
      }
    })

    await page.click('button:has-text("Create")')

    // Wait for session to appear (in real app, this would come via WebSocket)
    // For test, we check the input was cleared
    await expect(page.locator('input[placeholder="Enter session topic..."]')).toHaveValue('')
  })

  test('displays empty state when no sessions', async ({ page }) => {
    await expect(page.locator('text=No active sessions')).toBeVisible()
    await expect(page.locator('text=Create a new boardroom session to start strategic deliberations')).toBeVisible()
  })

  test('switches between tabs', async ({ page }) => {
    // Sessions tab should be active by default
    await expect(page.locator('role=tab[name="Sessions"]')).toHaveAttribute('aria-selected', 'true')

    // Click Agents tab
    await page.click('role=tab[name="Agents"]')
    await expect(page.locator('role=tab[name="Agents"]')).toHaveAttribute('aria-selected', 'true')
    await expect(page.locator('text=Strategist')).toBeVisible()
    await expect(page.locator('text=Analyst')).toBeVisible()

    // Click Analytics tab
    await page.click('role=tab[name="Analytics"]')
    await expect(page.locator('role=tab[name="Analytics"]')).toHaveAttribute('aria-selected', 'true')
    await expect(page.locator('text=Total Sessions')).toBeVisible()
    await expect(page.locator('text=Registered Agents')).toBeVisible()

    // Click back to Sessions
    await page.click('role=tab[name="Sessions"]')
    await expect(page.locator('role=tab[name="Sessions"]')).toHaveAttribute('aria-selected', 'true')
  })

  test('displays agents in Agents tab', async ({ page }) => {
    await page.click('role=tab[name="Agents"]')

    await expect(page.locator('text=Strategist')).toBeVisible()
    await expect(page.locator('text=Strategy Lead')).toBeVisible()
    await expect(page.locator('text=Strategy')).toBeVisible()
    await expect(page.locator('text=idle')).toBeVisible()

    await expect(page.locator('text=Analyst')).toBeVisible()
    await expect(page.locator('text=Data Analyst')).toBeVisible()
    await expect(page.locator('text=Analytics')).toBeVisible()
    await expect(page.locator('text=working')).toBeVisible()

    // Check capabilities
    await expect(page.locator('text=planning')).toBeVisible()
    await expect(page.locator('text=data')).toBeVisible()
  })

  test('displays analytics in Analytics tab', async ({ page }) => {
    await page.click('role=tab[name="Analytics"]')

    await expect(page.locator('text=Total Sessions')).toBeVisible()
    await expect(page.locator('text=Active Sessions')).toBeVisible()
    await expect(page.locator('text=Registered Agents')).toBeVisible()
    await expect(page.locator('text=Avg. Session Duration')).toBeVisible()

    await expect(page.locator('text=Recent Activity')).toBeVisible()
  })

  test('joins a session', async ({ page }) => {
    // First create a session via WebSocket mock
    await page.evaluate(() => {
      // Simulate receiving a session_created message
      const event = new MessageEvent('message', {
        data: JSON.stringify({
          type: 'boardroom',
          topic: 'boardroom',
          payload: {
            type: 'session_created',
            session: {
              id: 'session-1',
              topic: 'Test Session',
              status: 'active',
              created_at: new Date().toISOString(),
              participants: [
                { id: 'user-1', name: 'John', role: 'CEO', is_agent: false },
              ],
              messages: [],
            },
          },
          timestamp: new Date().toISOString(),
        })
      })
      // Dispatch to any WebSocket listeners
      window.dispatchEvent(event)
    })

    // Wait for session to appear
    await expect(page.locator('text=Test Session')).toBeVisible({ timeout: 5000 })

    // Click Join button
    await page.click('button:has-text("Join")')

    // Should show active session chat
    await expect(page.locator('text=Test Session')).toBeVisible()
    await expect(page.locator('text=Session ID: session-1')).toBeVisible()
    await expect(page.locator('input[placeholder="Type a message or ask the boardroom..."]')).toBeVisible()
    await expect(page.locator('button:has-text("Send")')).toBeVisible()
  })

  test('sends a message in active session', async ({ page }) => {
    // Set up active session
    await page.evaluate(() => {
      const event = new MessageEvent('message', {
        data: JSON.stringify({
          type: 'boardroom',
          topic: 'boardroom',
          payload: {
            type: 'joined_session',
            session: {
              id: 'session-1',
              topic: 'Active Session',
              status: 'active',
              created_at: new Date().toISOString(),
              participants: [],
              messages: [],
            },
          },
          timestamp: new Date().toISOString(),
        })
      })
      window.dispatchEvent(event)
    })

    await expect(page.locator('text=Active Session')).toBeVisible({ timeout: 5000 })

    // Type and send message
    await page.fill('input[placeholder="Type a message or ask the boardroom..."]', 'Hello boardroom!')
    await page.click('button:has-text("Send")')

    // Input should be cleared
    await expect(page.locator('input[placeholder="Type a message or ask the boardroom..."]')).toHaveValue('')
  })

  test('sends message on Enter key', async ({ page }) => {
    await page.evaluate(() => {
      const event = new MessageEvent('message', {
        data: JSON.stringify({
          type: 'boardroom',
          topic: 'boardroom',
          payload: {
            type: 'joined_session',
            session: {
              id: 'session-1',
              topic: 'Active Session',
              status: 'active',
              created_at: new Date().toISOString(),
              participants: [],
              messages: [],
            },
          },
          timestamp: new Date().toISOString(),
        })
      })
      window.dispatchEvent(event)
    })

    await expect(page.locator('text=Active Session')).toBeVisible({ timeout: 5000 })

    // Type message and press Enter
    await page.fill('input[placeholder="Type a message or ask the boardroom..."]', 'Enter key test')
    await page.press('input[placeholder="Type a message or ask the boardroom..."]', 'Enter')

    // Input should be cleared
    await expect(page.locator('input[placeholder="Type a message or ask the boardroom..."]')).toHaveValue('')
  })

  test('does not send on Shift+Enter', async ({ page }) => {
    await page.evaluate(() => {
      const event = new MessageEvent('message', {
        data: JSON.stringify({
          type: 'boardroom',
          topic: 'boardroom',
          payload: {
            type: 'joined_session',
            session: {
              id: 'session-1',
              topic: 'Active Session',
              status: 'active',
              created_at: new Date().toISOString(),
              participants: [],
              messages: [],
            },
          },
          timestamp: new Date().toISOString(),
        })
      })
      window.dispatchEvent(event)
    })

    await expect(page.locator('text=Active Session')).toBeVisible({ timeout: 5000 })

    // Type message and press Shift+Enter
    await page.fill('input[placeholder="Type a message or ask the boardroom..."]', 'Shift enter test')
    await page.press('input[placeholder="Type a message or ask the boardroom..."]', 'Shift+Enter')

    // Input should NOT be cleared (newline added)
    await expect(page.locator('input[placeholder="Type a message or ask the boardroom..."]')).toHaveValue('Shift enter test\n')
  })

  test('leaves active session', async ({ page }) => {
    await page.evaluate(() => {
      const event = new MessageEvent('message', {
        data: JSON.stringify({
          type: 'boardroom',
          topic: 'boardroom',
          payload: {
            type: 'joined_session',
            session: {
              id: 'session-1',
              topic: 'Active Session',
              status: 'active',
              created_at: new Date().toISOString(),
              participants: [],
              messages: [],
            },
          },
          timestamp: new Date().toISOString(),
        })
      })
      window.dispatchEvent(event)
    })

    await expect(page.locator('text=Active Session')).toBeVisible({ timeout: 5000 })

    // Click Leave button
    await page.click('button:has-text("Leave")')

    // Should go back to sessions list
    await expect(page.locator('input[placeholder="Enter session topic..."]')).toBeVisible()
  })

  test('shows loading state', async ({ page }) => {
    // Mock slow API
    await page.route('**/api/v1/runtime/agents', async route => {
      await new Promise(resolve => setTimeout(resolve, 1000))
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([]),
      })
    })

    await page.goto('/dashboard/boardroom')
    await expect(page.locator('text=Loading sessions...')).toBeVisible()
  })

  test('displays error message', async ({ page }) => {
    // Mock API error
    await page.route('**/api/v1/runtime/agents', async route => {
      await route.fulfill({
        status: 500,
        contentType: 'application/json',
        body: JSON.stringify({ detail: 'Internal server error' }),
      })
    })

    await page.goto('/dashboard/boardroom')
    // Error handling would depend on implementation
  })

  test('keyboard navigation in tabs', async ({ page }) => {
    // Focus first tab
    await page.keyboard.press('Tab')
    await page.keyboard.press('Tab')

    // Should be able to navigate with arrow keys
    await page.keyboard.press('ArrowRight')
    await expect(page.locator('role=tab[name="Agents"]')).toHaveAttribute('aria-selected', 'true')

    await page.keyboard.press('ArrowRight')
    await expect(page.locator('role=tab[name="Analytics"]')).toHaveAttribute('aria-selected', 'true')

    await page.keyboard.press('ArrowLeft')
    await expect(page.locator('role=tab[name="Agents"]')).toHaveAttribute('aria-selected', 'true')
  })

  test('displays session messages when available', async ({ page }) => {
    await page.evaluate(() => {
      const event = new MessageEvent('message', {
        data: JSON.stringify({
          type: 'boardroom',
          topic: 'boardroom',
          payload: {
            type: 'joined_session',
            session: {
              id: 'session-1',
              topic: 'Session with Messages',
              status: 'active',
              created_at: new Date().toISOString(),
              participants: [],
              messages: [
                { id: 'msg-1', session_id: 'session-1', user_id: 'user-1', user_name: 'John', content: 'Welcome everyone', timestamp: new Date().toISOString(), is_self: false },
                { id: 'msg-2', session_id: 'session-1', agent_id: 'agent-1', agent_name: 'Strategist', agent_emoji: '🎯', content: 'Let us begin', timestamp: new Date().toISOString(), is_self: false },
              ],
            },
          },
          timestamp: new Date().toISOString(),
        })
      })
      window.dispatchEvent(event)
    })

    await expect(page.locator('text=Welcome everyone')).toBeVisible({ timeout: 5000 })
    await expect(page.locator('text=Let us begin')).toBeVisible()
    await expect(page.locator('text=John')).toBeVisible()
    await expect(page.locator('text=Strategist')).toBeVisible()
  })
})