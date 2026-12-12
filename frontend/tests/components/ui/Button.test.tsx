import { render, screen, fireEvent } from '@testing-library/react'
import { Button } from '@/components/ui/Button'

describe('Button', () => {
  const defaultProps = {
    children: 'Click me',
    onClick: jest.fn(),
  }

  beforeEach(() => {
    jest.clearAllMocks()
  })

  describe('Rendering', () => {
    it('renders button with default props', () => {
      render(<Button {...defaultProps} />)
      const button = screen.getByRole('button', { name: /click me/i })
      expect(button).toBeInTheDocument()
      expect(button).not.toBeDisabled()
    })

    it('renders children correctly', () => {
      render(<Button {...defaultProps}>Custom Text</Button>)
      expect(screen.getByRole('button', { name: /custom text/i })).toBeInTheDocument()
    })

    it('applies variant classes correctly', () => {
      const { rerender } = render(<Button {...defaultProps} variant="primary" />)
      expect(screen.getByRole('button')).toHaveClass('bg-trustguard-teal')

      rerender(<Button {...defaultProps} variant="secondary" />)
      expect(screen.getByRole('button')).toHaveClass('bg-trustguard-yellow')

      rerender(<Button {...defaultProps} variant="outline" />)
      expect(screen.getByRole('button')).toHaveClass('border-2', 'border-trustguard-teal')

      rerender(<Button {...defaultProps} variant="ghost" />)
      expect(screen.getByRole('button')).toHaveClass('text-trustguard-teal')

      rerender(<Button {...defaultProps} variant="danger" />)
      expect(screen.getByRole('button')).toHaveClass('bg-trustguard-red')
    })

    it('applies size classes correctly', () => {
      const { rerender } = render(<Button {...defaultProps} size="sm" />)
      expect(screen.getByRole('button')).toHaveClass('px-3', 'py-1.5', 'text-sm')

      rerender(<Button {...defaultProps} size="md" />)
      expect(screen.getByRole('button')).toHaveClass('px-4', 'py-2', 'text-base')

      rerender(<Button {...defaultProps} size="lg" />)
      expect(screen.getByRole('button')).toHaveClass('px-6', 'py-3', 'text-lg')

      rerender(<Button {...defaultProps} size="icon" />)
      expect(screen.getByRole('button')).toHaveClass('p-2')
    })
  })

  describe('Loading state', () => {
    it('shows loading spinner when loading is true', () => {
      render(<Button {...defaultProps} loading />)
      const button = screen.getByRole('button', { name: /click me/i })
      expect(button).toBeDisabled()
      expect(button).toContainHTML('svg')
      expect(button.querySelector('svg')).toHaveClass('animate-spin')
    })

    it('disables button when loading', () => {
      render(<Button {...defaultProps} loading />)
      expect(screen.getByRole('button')).toBeDisabled()
    })
  })

  describe('Disabled state', () => {
    it('disables button when disabled prop is true', () => {
      render(<Button {...defaultProps} disabled />)
      expect(screen.getByRole('button')).toBeDisabled()
      expect(screen.getByRole('button')).toHaveClass('opacity-50', 'cursor-not-allowed')
    })

    it('does not call onClick when disabled', () => {
      render(<Button {...defaultProps} disabled />)
      fireEvent.click(screen.getByRole('button'))
      expect(defaultProps.onClick).not.toHaveBeenCalled()
    })
  })

  describe('Click handling', () => {
    it('calls onClick when clicked', () => {
      render(<Button {...defaultProps} />)
      fireEvent.click(screen.getByRole('button'))
      expect(defaultProps.onClick).toHaveBeenCalledTimes(1)
    })

    it('does not call onClick when loading', () => {
      render(<Button {...defaultProps} loading />)
      fireEvent.click(screen.getByRole('button'))
      expect(defaultProps.onClick).not.toHaveBeenCalled()
    })
  })

  describe('Forward ref', () => {
    it('forwards ref to underlying button element', () => {
      const ref = jest.fn()
      render(<Button {...defaultProps} ref={ref} />)
      expect(ref).toHaveBeenCalledWith(screen.getByRole('button'))
    })
  })

  describe('Additional props', () => {
    it('applies custom className', () => {
      render(<Button {...defaultProps} className="custom-class" />)
      expect(screen.getByRole('button')).toHaveClass('custom-class')
    })

    it('passes additional props to button element', () => {
      render(<Button {...defaultProps} data-testid="custom-button" />)
      expect(screen.getByTestId('custom-button')).toBeInTheDocument()
    })
  })

  describe('Keyboard accessibility', () => {
    it('handles Enter key press', () => {
      render(<Button {...defaultProps} />)
      const button = screen.getByRole('button')
      fireEvent.keyDown(button, { key: 'Enter', code: 'Enter' })
      expect(defaultProps.onClick).toHaveBeenCalledTimes(1)
    })

    it('handles Space key press', () => {
      render(<Button {...defaultProps} />)
      const button = screen.getByRole('button')
      fireEvent.keyDown(button, { key: ' ', code: 'Space' })
      expect(defaultProps.onClick).toHaveBeenCalledTimes(1)
    })
  })
})