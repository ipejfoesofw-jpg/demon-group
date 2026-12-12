import { render, screen, fireEvent } from '@testing-library/react'
import { Tabs, TabsList, Tab, TabsContent, TabsTrigger, TabPanel } from '@/components/ui/Tabs'

describe('Tabs', () => {
  const defaultTabs = (
    <Tabs defaultTab="tab1">
      <TabsList>
        <Tab value="tab1">Tab 1</Tab>
        <Tab value="tab2">Tab 2</Tab>
        <Tab value="tab3">Tab 3</Tab>
      </TabsList>
      <TabPanel value="tab1">Content 1</TabPanel>
      <TabPanel value="tab2">Content 2</TabPanel>
      <TabPanel value="tab3">Content 3</TabPanel>
    </Tabs>
  )

  beforeEach(() => {
    jest.clearAllMocks()
  })

  describe('Tabs', () => {
    it('renders tabs with default tab active', () => {
      render(defaultTabs)
      expect(screen.getByRole('tab', { name: /tab 1/i })).toHaveAttribute('aria-selected', 'true')
      expect(screen.getByRole('tab', { name: /tab 2/i })).toHaveAttribute('aria-selected', 'false')
      expect(screen.getByRole('tab', { name: /tab 3/i })).toHaveAttribute('aria-selected', 'false')
      expect(screen.getByText('Content 1')).toBeInTheDocument()
      expect(screen.queryByText('Content 2')).not.toBeInTheDocument()
      expect(screen.queryByText('Content 3')).not.toBeInTheDocument()
    })

    it('applies variant classes correctly', () => {
      const { rerender } = render(
        <Tabs defaultTab="tab1" variant="line">
          <TabsList>
            <Tab value="tab1">Tab 1</Tab>
          </TabsList>
          <TabPanel value="tab1">Content</TabPanel>
        </Tabs>
      )
      expect(screen.getByRole('tablist')).toHaveClass('flex', 'gap-1', 'p-1', 'rounded-xl')

      rerender(
        <Tabs defaultTab="tab1" variant="pills">
          <TabsList>
            <Tab value="tab1">Tab 1</Tab>
          </TabsList>
          <TabPanel value="tab1">Content</TabPanel>
        </Tabs>
      )
      expect(screen.getByRole('tablist')).toHaveClass('bg-trustguard-bg', 'border-trustguard-border')

      rerender(
        <Tabs defaultTab="tab1" variant="enclosed">
          <TabsList>
            <Tab value="tab1">Tab 1</Tab>
          </TabsList>
          <TabPanel value="tab1">Content</TabPanel>
        </Tabs>
      )
      expect(screen.getByRole('tablist')).toHaveClass('bg-trustguard-bg', 'border-trustguard-border')
    })

    it('calls onChange when tab changes', () => {
      const onChange = jest.fn()
      render(
        <Tabs defaultTab="tab1" onChange={onChange}>
          <TabsList>
            <Tab value="tab1">Tab 1</Tab>
            <Tab value="tab2">Tab 2</Tab>
          </TabsList>
          <TabPanel value="tab1">Content 1</TabPanel>
          <TabPanel value="tab2">Content 2</TabPanel>
        </Tabs>
      )

      fireEvent.click(screen.getByRole('tab', { name: /tab 2/i }))
      expect(onChange).toHaveBeenCalledWith('tab2')
    })

    it('forwards ref', () => {
      const ref = jest.fn()
      render(
        <Tabs defaultTab="tab1" ref={ref}>
          <TabsList>
            <Tab value="tab1">Tab 1</Tab>
          </TabsList>
          <TabPanel value="tab1">Content</TabPanel>
        </Tabs>
      )
      // The ref is attached to the div wrapper
      expect(ref).toHaveBeenCalled()
    })
  })

  describe('Controlled Tabs', () => {
    it('uses value prop for controlled tabs', () => {
      render(
        <Tabs value="tab2" onValueChange={jest.fn()}>
          <TabsList>
            <TabsTrigger value="tab1">Tab 1</TabsTrigger>
            <TabsTrigger value="tab2">Tab 2</TabsTrigger>
          </TabsList>
          <TabsContent value="tab1">Content 1</TabsContent>
          <TabsContent value="tab2">Content 2</TabsContent>
        </Tabs>
      )

      expect(screen.getByRole('tab', { name: /tab 1/i })).toHaveAttribute('aria-selected', 'false')
      expect(screen.getByRole('tab', { name: /tab 2/i })).toHaveAttribute('aria-selected', 'true')
      expect(screen.getByText('Content 2')).toBeInTheDocument()
      expect(screen.queryByText('Content 1')).not.toBeInTheDocument()
    })

    it('updates when value prop changes', () => {
      const { rerender } = render(
        <Tabs value="tab1" onValueChange={jest.fn()}>
          <TabsList>
            <TabsTrigger value="tab1">Tab 1</TabsTrigger>
            <TabsTrigger value="tab2">Tab 2</TabsTrigger>
          </TabsList>
          <TabsContent value="tab1">Content 1</TabsContent>
          <TabsContent value="tab2">Content 2</TabsContent>
        </Tabs>
      )

      expect(screen.getByText('Content 1')).toBeInTheDocument()

      rerender(
        <Tabs value="tab2" onValueChange={jest.fn()}>
          <TabsList>
            <TabsTrigger value="tab1">Tab 1</TabsTrigger>
            <TabsTrigger value="tab2">Tab 2</TabsTrigger>
          </TabsList>
          <TabsContent value="tab1">Content 1</TabsContent>
          <TabsContent value="tab2">Content 2</TabsContent>
        </Tabs>
      )

      expect(screen.getByText('Content 2')).toBeInTheDocument()
      expect(screen.queryByText('Content 1')).not.toBeInTheDocument()
    })
  })

  describe('TabsList', () => {
    it('renders tab list with correct role', () => {
      render(defaultTabs)
      expect(screen.getByRole('tablist')).toBeInTheDocument()
    })

    it('throws error when used outside Tabs', () => {
      const consoleError = jest.spyOn(console, 'error').mockImplementation(() => {})
      expect(() => {
        render(<TabsList><Tab value="tab1">Tab 1</Tab></TabsList>)
      }).toThrow('TabsList must be used within Tabs')
      consoleError.mockRestore()
    })
  })

  describe('Tab / TabsTrigger', () => {
    it('renders tab with correct attributes', () => {
      render(defaultTabs)
      const tab1 = screen.getByRole('tab', { name: /tab 1/i })
      expect(tab1).toHaveAttribute('role', 'tab')
      expect(tab1).toHaveAttribute('aria-controls', 'panel-tab1')
      expect(tab1).toHaveAttribute('id', 'tab-tab1')
    })

    it('applies active variant styling', () => {
      render(
        <Tabs defaultTab="tab1" variant="line">
          <TabsList>
            <Tab value="tab1">Tab 1</Tab>
            <Tab value="tab2">Tab 2</Tab>
          </TabsList>
          <TabPanel value="tab1">Content 1</TabPanel>
          <TabPanel value="tab2">Content 2</TabPanel>
        </Tabs>
      )

      const activeTab = screen.getByRole('tab', { name: /tab 1/i })
      const inactiveTab = screen.getByRole('tab', { name: /tab 2/i })

      expect(activeTab).toHaveClass('text-trustguard-teal', 'border-trustguard-teal')
      expect(inactiveTab).toHaveClass('text-gray-500', 'border-transparent')
    })

    it('disables tab when disabled prop is true', () => {
      render(
        <Tabs defaultTab="tab1">
          <TabsList>
            <Tab value="tab1">Tab 1</Tab>
            <Tab value="tab2" disabled>Tab 2</Tab>
          </TabsList>
          <TabPanel value="tab1">Content 1</TabPanel>
          <TabPanel value="tab2">Content 2</TabPanel>
        </Tabs>
      )

      const disabledTab = screen.getByRole('tab', { name: /tab 2/i })
      expect(disabledTab).toBeDisabled()
      expect(disabledTab).toHaveClass('opacity-50', 'cursor-not-allowed')

      fireEvent.click(disabledTab)
      expect(screen.getByText('Content 1')).toBeInTheDocument()
    })

    it('TabsTrigger is alias for Tab', () => {
      render(
        <Tabs defaultTab="tab1">
          <TabsList>
            <TabsTrigger value="tab1">Trigger Tab</TabsTrigger>
          </TabsList>
          <TabPanel value="tab1">Content</TabPanel>
        </Tabs>
      )
      expect(screen.getByRole('tab', { name: /trigger tab/i })).toBeInTheDocument()
    })
  })

  describe('TabsContent / TabPanel', () => {
    it('renders active panel content', () => {
      render(defaultTabs)
      expect(screen.getByText('Content 1')).toBeInTheDocument()
      expect(screen.queryByText('Content 2')).not.toBeInTheDocument()
    })

    it('switches content when tab changes', () => {
      render(defaultTabs)
      fireEvent.click(screen.getByRole('tab', { name: /tab 2/i }))
      expect(screen.getByText('Content 2')).toBeInTheDocument()
      expect(screen.queryByText('Content 1')).not.toBeInTheDocument()
    })

    it('TabsContent with value prop only renders when active', () => {
      render(
        <Tabs defaultTab="tab1">
          <TabsList>
            <Tab value="tab1">Tab 1</Tab>
            <Tab value="tab2">Tab 2</Tab>
          </TabsList>
          <TabsContent value="tab1">Content 1</TabsContent>
          <TabsContent value="tab2">Content 2</TabsContent>
        </Tabs>
      )

      expect(screen.getByText('Content 1')).toBeInTheDocument()
      expect(screen.queryByText('Content 2')).not.toBeInTheDocument()

      fireEvent.click(screen.getByRole('tab', { name: /tab 2/i }))
      expect(screen.getByText('Content 2')).toBeInTheDocument()
      expect(screen.queryByText('Content 1')).not.toBeInTheDocument()
    })

    it('TabPanel only renders when active', () => {
      render(defaultTabs)
      expect(screen.getByText('Content 1')).toBeInTheDocument()
      expect(screen.queryByText('Content 2')).not.toBeInTheDocument()
      expect(screen.queryByText('Content 3')).not.toBeInTheDocument()
    })

    it('applies animation class to panel', () => {
      render(defaultTabs)
      const panel = screen.getByText('Content 1').parentElement
      expect(panel).toHaveClass('animate-fade-in')
    })

    it('throws error when used outside Tabs', () => {
      const consoleError = jest.spyOn(console, 'error').mockImplementation(() => {})
      expect(() => {
        render(<TabPanel value="tab1">Content</TabPanel>)
      }).toThrow('TabsContent must be used within Tabs')
      consoleError.mockRestore()
    })
  })

  describe('Keyboard navigation', () => {
    it('navigates with arrow keys', () => {
      render(defaultTabs)
      const tab1 = screen.getByRole('tab', { name: /tab 1/i })
      const tab2 = screen.getByRole('tab', { name: /tab 2/i })

      tab1.focus()
      fireEvent.keyDown(tab1, { key: 'ArrowRight', code: 'ArrowRight' })
      expect(tab2).toHaveAttribute('aria-selected', 'true')
    })

    it('activates tab on Enter/Space', () => {
      render(defaultTabs)
      const tab2 = screen.getByRole('tab', { name: /tab 2/i })
      tab2.focus()
      fireEvent.keyDown(tab2, { key: 'Enter', code: 'Enter' })
      expect(screen.getByText('Content 2')).toBeInTheDocument()
    })
  })

  describe('Custom className', () => {
    it('applies custom className to Tabs', () => {
      render(<Tabs defaultTab="tab1" className="custom-tabs"><TabsList><Tab value="tab1">Tab</Tab></TabsList><TabPanel value="tab1">Content</TabPanel></Tabs>)
      expect(screen.getByTestId('custom-tabs')).not.toBeInTheDocument()
      // The className is applied to the wrapper div
    })

    it('applies custom className to TabsList', () => {
      render(<Tabs defaultTab="tab1"><TabsList className="custom-list"><Tab value="tab1">Tab</Tab></TabsList><TabPanel value="tab1">Content</TabPanel></Tabs>)
      expect(screen.getByRole('tablist')).toHaveClass('custom-list')
    })

    it('applies custom className to Tab', () => {
      render(<Tabs defaultTab="tab1"><TabsList><Tab value="tab1" className="custom-tab">Tab</Tab></TabsList><TabPanel value="tab1">Content</TabPanel></Tabs>)
      expect(screen.getByRole('tab', { name: /tab/i })).toHaveClass('custom-tab')
    })
  })
})