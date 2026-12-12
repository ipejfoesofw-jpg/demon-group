import { test, expect } from '@playwright/test'

test.describe('Login Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Clear localStorage before each test
    await page.goto('/login')
    await page.evaluate(() => localStorage.clear())
  })

  test('displays login form with correct elements', async ({ page }) => {
    await page.goto('/login')

    // Check page title and branding
    await expect(page.locator('text=Welcome to TrustGuard AI')).toBeVisible()
    await expect(page.locator('text=Sign in to access the 3D Agent Town and Control Center')).toBeVisible()

    // Check form elements
    await expect(page.locator('label:has-text("Email")')).toBeVisible()
    await expect(page.locator('input[type="email"]')).toBeVisible()
    await expect(page.locator('label:has-text("Password")')).toBeVisible()
    await expect(page.locator('input[type="password"]')).toBeVisible()
    await expect(page.locator('button[type="submit"]:has-text("Sign In")')).toBeVisible()

    // Check demo credentials
    await expect(page.locator('text=Demo credentials: admin@trustguard.ai / password123456')).toBeVisible()
  })

  test('shows validation errors for empty fields', async ({ page }) => {
    await page.goto('/login')
    await page.click('button[type="submit"]')

    // Should show browser validation for required fields
    await expect(page.locator('input[type="email"]:invalid')).toBeTruthy()
    await expect(page.locator('input[type="password"]:invalid')).toBeTruthy()
  })

  test('successful login redirects to homepage', async ({ page }) => {
    // Mock the API response
    await page.route('**/api/v1/auth/login', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          access_token: 'mock-jwt-token',
          token_type: 'bearer',
        }),
      })
    })

    await page.goto('/login')

    // Fill in credentials
    await page.fill('input[type="email"]', 'admin@trustguard.ai')
    await page.fill('input[type="password"]', 'password123456')

    // Submit form
    await page.click('button[type="submit"]')

    // Should redirect to homepage (or callbackUrl)
    await expect(page).toHaveURL('/')

    // Should have token in localStorage
    const token = await page.evaluate(() => localStorage.getItem('auth_token'))
    expect(token).toBe('mock-jwt-token')
  })

  test('shows error message on failed login', async ({ page }) => {
    // Mock failed API response
    await page.route('**/api/v1/auth/login', async (route) => {
      await route.fulfill({
        status: 401,
        contentType: 'application/json',
        body: JSON.stringify({ detail: 'Invalid credentials' }),
      })
    })

    await page.goto('/login')

    // Fill in wrong credentials
    await page.fill('input[type="email"]', 'wrong@test.com')
    await page.fill('input[type="password"]', 'wrongpassword')

    // Submit form
    await page.click('button[type="submit"]')

    // Should show error
    await expect(page.locator('text=Invalid credentials')).toBeVisible()

    // Should not redirect
    await expect(page).toHaveURL('/login')
  })

  test('shows loading state during login', async ({ page }) => {
    // Mock delayed API response
    await page.route('**/api/v1/auth/login', async (route) => {
      await new Promise(resolve => setTimeout(resolve, 500))
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ access_token: 'mock-jwt-token', token_type: 'bearer' }),
      })
    })

    await page.goto('/login')

    await page.fill('input[type="email"]', 'admin@trustguard.ai')
    await page.fill('input[type="password"]', 'password123456')

    // Click and check loading state
    await page.click('button[type="submit"]')
    await expect(page.locator('button[type="submit"]:has-text("Signing in...")')).toBeVisible()
    await expect(page.locator('.animate-spin')).toBeVisible()
  })

  test('redirects to callbackUrl after login', async ({ page }) => {
    await page.route('**/api/v1/auth/login', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ access_token: 'mock-jwt-token', token_type: 'bearer' }),
      })
    })

    await page.goto('/login?callbackUrl=/dashboard')

    await page.fill('input[type="email"]', 'admin@trustguard.ai')
    await page.fill('input[type="password"]', 'password123456')
    await page.click('button[type="submit"]')

    await expect(page).toHaveURL('/dashboard')
  })

  test('disables form inputs during loading', async ({ page }) => {
    await page.route('**/api/v1/auth/login', async (route) => {
      await new Promise(resolve => setTimeout(resolve, 500))
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ access_token: 'mock-jwt-token', token_type: 'bearer' }),
      })
    })

    await page.goto('/login')

    await page.fill('input[type="email"]', 'admin@trustguard.ai')
    await page.fill('input[type="password"]', 'password123456')

    await page.click('button[type="submit"]')

    // Inputs should be disabled during loading
    await expect(page.locator('input[type="email"]')).toBeDisabled()
    await expect(page.locator('input[type="password"]')).toBeDisabled()
  })
})

test.describe('Homepage with Auth', () => {
  test('redirects to login when not authenticated', async ({ page }) => {
    await page.goto('/')
    await page.evaluate(() => localStorage.clear())

    // Should show login prompt
    await expect(page.locator('text=TrustGuard AI')).toBeVisible()
    await expect(page.locator('text=Live Graphical Forensic Detection Company')).toBeVisible()
    await expect(page.locator('a:has-text("Sign In to Continue")')).toHaveAttribute('href', '/login?callbackUrl=/')
  })

  test('shows 3D town when authenticated', async ({ page }) => {
    // Set auth token
    await page.goto('/')
    await page.evaluate(() => localStorage.setItem('auth_token', 'test-token'))
    await page.reload()

    // Should render the town scene (wait for it to load)
    await expect(page.locator('[data-testid="town-scene"]')).toBeVisible({ timeout: 10000 })
  })
})