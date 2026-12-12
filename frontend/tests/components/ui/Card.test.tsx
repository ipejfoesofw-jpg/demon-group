import { render, screen } from '@testing-library/react'
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from '@/components/ui/Card'

describe('Card', () => {
  describe('Card', () => {
    it('renders card with default props', () => {
      render(<Card>Card content</Card>)
      expect(screen.getByText('Card content')).toBeInTheDocument()
      expect(screen.getByText('Card content').parentElement).toHaveClass('rounded-2xl')
      expect(screen.getByText('Card content').parentElement).toHaveClass('bg-trustguard-surface')
      expect(screen.getByText('Card content').parentElement).toHaveClass('border-trustguard-border')
    })

    it('applies variant classes correctly', () => {
      const { rerender } = render(<Card variant="default">Content</Card>)
      expect(screen.getByText('Content').parentElement).toHaveClass('bg-trustguard-surface', 'border-trustguard-border')

      rerender(<Card variant="elevated">Content</Card>)
      expect(screen.getByText('Content').parentElement).toHaveClass('shadow-2xl', 'shadow-black/50')

      rerender(<Card variant="outlined">Content</Card>)
      expect(screen.getByText('Content').parentElement).toHaveClass('bg-transparent', 'border-2', 'border-trustguard-teal/30')
    })

    it('applies padding classes correctly', () => {
      const { rerender } = render(<Card padding="none">Content</Card>)
      expect(screen.getByText('Content').parentElement).not.toHaveClass('p-4')

      rerender(<Card padding="sm">Content</Card>)
      expect(screen.getByText('Content').parentElement).toHaveClass('p-4')

      rerender(<Card padding="md">Content</Card>)
      expect(screen.getByText('Content').parentElement).toHaveClass('p-6')

      rerender(<Card padding="lg">Content</Card>)
      expect(screen.getByText('Content').parentElement).toHaveClass('p-8')
    })

    it('forwards ref to underlying div element', () => {
      const ref = jest.fn()
      render(<Card ref={ref}>Content</Card>)
      expect(ref).toHaveBeenCalledWith(screen.getByText('Content').parentElement)
    })

    it('applies custom className', () => {
      render(<Card className="custom-card-class">Content</Card>)
      expect(screen.getByText('Content').parentElement).toHaveClass('custom-card-class')
    })

    it('passes additional props to div element', () => {
      render(<Card data-testid="custom-card">Content</Card>)
      expect(screen.getByTestId('custom-card')).toBeInTheDocument()
    })
  })

  describe('CardHeader', () => {
    it('renders card header with children', () => {
      render(
        <Card>
          <CardHeader>Header content</CardHeader>
        </Card>
      )
      expect(screen.getByText('Header content')).toBeInTheDocument()
      expect(screen.getByText('Header content').parentElement).toHaveClass('mb-4')
    })

    it('forwards ref', () => {
      const ref = jest.fn()
      render(
        <Card>
          <CardHeader ref={ref}>Header</CardHeader>
        </Card>
      )
      expect(ref).toHaveBeenCalledWith(screen.getByText('Header').parentElement)
    })
  })

  describe('CardTitle', () => {
    it('renders card title with correct styling', () => {
      render(
        <Card>
          <CardTitle>Card Title</CardTitle>
        </Card>
      )
      const title = screen.getByText('Card Title')
      expect(title).toBeInTheDocument()
      expect(title).toHaveClass('text-xl', 'font-bold', 'text-white')
      expect(title.tagName).toBe('H3')
    })

    it('forwards ref', () => {
      const ref = jest.fn()
      render(
        <Card>
          <CardTitle ref={ref}>Title</CardTitle>
        </Card>
      )
      expect(ref).toHaveBeenCalledWith(screen.getByText('Title'))
    })
  })

  describe('CardDescription', () => {
    it('renders card description with correct styling', () => {
      render(
        <Card>
          <CardDescription>Card description text</CardDescription>
        </Card>
      )
      const desc = screen.getByText('Card description text')
      expect(desc).toBeInTheDocument()
      expect(desc).toHaveClass('text-trustguard-teal-light', 'text-sm', 'mt-1')
      expect(desc.tagName).toBe('P')
    })

    it('forwards ref', () => {
      const ref = jest.fn()
      render(
        <Card>
          <CardDescription ref={ref}>Description</CardDescription>
        </Card>
      )
      expect(ref).toHaveBeenCalledWith(screen.getByText('Description'))
    })
  })

  describe('CardContent', () => {
    it('renders card content', () => {
      render(
        <Card>
          <CardContent>Card content area</CardContent>
        </Card>
      )
      expect(screen.getByText('Card content area')).toBeInTheDocument()
    })

    it('forwards ref', () => {
      const ref = jest.fn()
      render(
        <Card>
          <CardContent ref={ref}>Content</CardContent>
        </Card>
      )
      expect(ref).toHaveBeenCalledWith(screen.getByText('Content'))
    })
  })

  describe('CardFooter', () => {
    it('renders card footer with correct styling', () => {
      render(
        <Card>
          <CardFooter>Footer content</CardFooter>
        </Card>
      )
      const footer = screen.getByText('Footer content').parentElement
      expect(footer).toHaveClass('mt-4', 'pt-4', 'border-t', 'border-trustguard-border', 'flex', 'items-center', 'gap-2')
    })

    it('forwards ref', () => {
      const ref = jest.fn()
      render(
        <Card>
          <CardFooter ref={ref}>Footer</CardFooter>
        </Card>
      )
      expect(ref).toHaveBeenCalledWith(screen.getByText('Footer').parentElement)
    })
  })

  describe('Composition', () => {
    it('renders complete card with all subcomponents', () => {
      render(
        <Card variant="elevated" padding="lg">
          <CardHeader>
            <CardTitle>Session Title</CardTitle>
            <CardDescription>Session description</CardDescription>
          </CardHeader>
          <CardContent>
            <p>Main content</p>
          </CardContent>
          <CardFooter>
            <Button variant="ghost">Action</Button>
          </CardFooter>
        </Card>
      )

      expect(screen.getByText('Session Title')).toBeInTheDocument()
      expect(screen.getByText('Session description')).toBeInTheDocument()
      expect(screen.getByText('Main content')).toBeInTheDocument()
      expect(screen.getByRole('button', { name: /action/i })).toBeInTheDocument()
    })
  })
})

// Need to import Button for the composition test
import { Button } from '@/components/ui/Button'