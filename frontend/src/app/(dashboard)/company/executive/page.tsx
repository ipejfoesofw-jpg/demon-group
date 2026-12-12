'use client'

import { useState } from 'react'
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Tabs, TabsList, Tab, TabsContent } from '@/components/ui/Tabs'
import { KPICard, StatCard } from '@/components/company'
import { LineChartComponent, AreaChartComponent, BarChartComponent, PieChartComponent, ComposedChartComponent } from '@/components/company/Charts'
import { useCompanyKPIs, useFinancialSummary, usePortfolioHealth } from '@/hooks/useCompany'
import {
  DollarSign,
  TrendingUp,
  TrendingDown,
  Users,
  Briefcase,
  Target,
  Wallet,
  CreditCard,
  PieChart,
  BarChart3,
  LineChart,
  ArrowUpRight,
  ArrowDownRight,
  Minus,
  RefreshCw,
  Calendar,
  Filter,
} from 'lucide-react'
import { format, subMonths, startOfMonth, endOfMonth } from 'date-fns'
import { cn } from '@/lib/utils'

const mockKPIs = [
  { id: '1', name: 'Total Revenue', value: 2847500, previousValue: 2520000, change: 13.0, changeType: 'increase' as const, unit: '$', format: 'currency' as const, trend: 'up' as const, description: 'Year-to-date revenue' },
  { id: '2', name: 'Active Projects', value: 24, previousValue: 21, change: 14.3, changeType: 'increase' as const, unit: '', format: 'number' as const, trend: 'up' as const, description: 'Currently running projects' },
  { id: '3', name: 'Employee Count', value: 156, previousValue: 142, change: 9.9, changeType: 'increase' as const, unit: '', format: 'number' as const, trend: 'up' as const, description: 'Full-time employees' },
  { id: '4', name: 'Profit Margin', value: 23.4, previousValue: 21.8, change: 7.3, changeType: 'increase' as const, unit: '%', format: 'percentage' as const, trend: 'up' as const, description: 'Net profit margin' },
  { id: '5', name: 'Customer Satisfaction', value: 4.7, previousValue: 4.5, change: 4.4, changeType: 'increase' as const, unit: '/5', format: 'number' as const, trend: 'up' as const, description: 'Average CSAT score' },
  { id: '6', name: 'Burn Rate', value: 185000, previousValue: 195000, change: -5.1, changeType: 'decrease' as const, unit: '$/mo', format: 'currency' as const, trend: 'down' as const, description: 'Monthly cash burn' },
  { id: '7', name: 'Runway', value: 18, previousValue: 16, change: 12.5, changeType: 'increase' as const, unit: 'mo', format: 'number' as const, trend: 'up' as const, description: 'Months of runway remaining' },
  { id: '8', name: 'Verification Rate', value: 94.2, previousValue: 91.8, change: 2.6, changeType: 'increase' as const, unit: '%', format: 'percentage' as const, trend: 'up' as const, description: 'Verification completion rate' },
]

const mockFinancialSummary = {
  revenue: 2847500,
  expenses: 2182000,
  profit: 665500,
  profitMargin: 23.4,
  cashFlow: 425000,
  runway: 18,
  burnRate: 185000,
  mrr: 237291,
  arr: 2847500,
  revenueGrowth: 13.0,
  expenseGrowth: 8.5,
}

const mockPortfolioHealth = {
  totalProjects: 42,
  activeProjects: 24,
  completedProjects: 12,
  atRiskProjects: 3,
  onTrackProjects: 18,
  overdueProjects: 3,
  totalBudget: 5200000,
  spentBudget: 3150000,
  budgetUtilization: 60.6,
  avgProjectHealth: 82,
}

const revenueData = [
  { month: 'Jan', revenue: 185000, expenses: 142000, profit: 43000 },
  { month: 'Feb', revenue: 210000, expenses: 155000, profit: 55000 },
  { month: 'Mar', revenue: 195000, expenses: 148000, profit: 47000 },
  { month: 'Apr', revenue: 230000, expenses: 165000, profit: 65000 },
  { month: 'May', revenue: 255000, expenses: 178000, profit: 77000 },
  { month: 'Jun', revenue: 280000, expenses: 185000, profit: 95000 },
  { month: 'Jul', revenue: 265000, expenses: 182000, profit: 83000 },
  { month: 'Aug', revenue: 290000, expenses: 190000, profit: 100000 },
  { month: 'Sep', revenue: 310000, expenses: 195000, profit: 115000 },
  { month: 'Oct', revenue: 325000, expenses: 205000, profit: 120000 },
  { month: 'Nov', revenue: 340000, expenses: 210000, profit: 130000 },
  { month: 'Dec', revenue: 350000, expenses: 215000, profit: 135000 },
]

const projectStatusData = [
  { status: 'On Track', count: 18, color: '#22c55e' },
  { status: 'At Risk', count: 3, color: '#f97316' },
  { status: 'Overdue', count: 3, color: '#ef4444' },
  { status: 'Completed', count: 12, color: '#14b8a6' },
  { status: 'Planning', count: 6, color: '#8b5cf6' },
]

const departmentSpendingData = [
  { department: 'Engineering', budget: 1800000, spent: 1150000 },
  { department: 'Sales & Marketing', budget: 1200000, spent: 780000 },
  { department: 'Operations', budget: 800000, spent: 520000 },
  { { department: 'HR & Admin', budget: 400000, spent: 280000 },
  { department: 'R&D', budget: 600000, spent: 420000 },
]

const verificationData = [
  { month: 'Jan', completed: 45, pending: 12, failed: 3 },
  { month: 'Feb', completed: 52, pending: 8, failed: 2 },
  { month: 'Mar', completed: 48, pending: 15, failed: 4 },
  { month: 'Apr', completed: 61, pending: 10, failed: 2 },
  { month: 'May', completed: 58, pending: 12, failed: 3 },
  { month: 'Jun', completed: 65, pending: 9, failed: 1 },
]

export default function ExecutiveDashboard() {
  const [timeRange, setTimeRange] = useState<'30d' | '90d' | '1y' | 'all'>('90d')
  const [activeTab, setActiveTab] = useState<'overview' | 'financial' | 'projects' | 'verification'>('overview')

  const { data: kpis, loading: kpisLoading } = useCompanyKPIs()
  const { data: financial, loading: financialLoading } = useFinancialSummary()
  const { data: portfolio, loading: portfolioLoading } = usePortfolioHealth()

  const displayKPIs = kpis || mockKPIs
  const displayFinancial = financial || mockFinancialSummary
  const displayPortfolio = portfolio || mockPortfolioHealth

  const formatCurrency = (value: number) => new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', minimumFractionDigits: 0, maximumFractionDigits: 0 }).format(value)
  const formatNumber = (value: number) => new Intl.NumberFormat('en-US').format(value)

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white">Executive Dashboard</h1>
          <p className="text-trustguard-teal-light mt-1">Company overview, KPIs, financial summary, project portfolio health</p>
        </div>
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2">
            <Calendar className="h-4 w-4 text-gray-400" />
            <select
              value={timeRange}
              onChange={e => setTimeRange(e.target.value as any)}
              className="bg-trustguard-bg border border-trustguard-border rounded-xl px-3 py-2 text-white text-sm focus:outline-none focus:ring-2 focus:ring-trustguard-teal"
            >
              <option value="30d">Last 30 days</option>
              <option value="90d">Last 90 days</option>
              <option value="1y">Last year</option>
              <option value="all">All time</option>
            </select>
          </div>
          <Button variant="ghost" size="icon" className="text-gray-400 hover:text-white hover:bg-trustguard-surface">
            <RefreshCw className="h-5 w-5" />
          </Button>
        </div>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
        <TabsList className="grid w-full grid-cols-4 bg-trustguard-surface border border-trustguard-border rounded-xl p-1">
          <Tab value="overview" className="text-sm">Overview</Tab>
          <Tab value="financial" className="text-sm">Financial</Tab>
          <Tab value="projects" className="text-sm">Projects</Tab>
          <Tab value="verification" className="text-sm">Verification</Tab>
        </TabsList>

        <TabsContent value="overview" className="space-y-6 animate-fade-in">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {displayKPIs.map(kpi => (
              <KPICard key={kpi.id} kpi={kpi} />
            ))}
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card className="h-full">
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  Revenue vs Expenses
                  <Badge variant="outline" className="text-trustguard-green">+13% YoY</Badge>
                </CardTitle>
                <CardDescription>Monthly revenue, expenses, and profit trend</CardDescription>
              </CardHeader>
              <CardContent>
                <ComposedChartComponent
                  data={revenueData}
                  xKey="month"
                  bars={[
                    { key: 'revenue', name: 'Revenue', color: '#14b8a6' },
                    { key: 'expenses', name: 'Expenses', color: '#ef4444' },
                  ]}
                  lines={[
                    { key: 'profit', name: 'Profit', color: '#fae67a' },
                  ]}
                  height={300}
                />
              </CardContent>
            </Card>

            <Card className="h-full">
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  Project Portfolio Health
                  <Badge variant="outline" className="text-trustguard-teal">{displayPortfolio.avgProjectHealth}% avg</Badge>
                </CardTitle>
                <CardDescription>Distribution of projects by status</CardDescription>
              </CardHeader>
              <CardContent>
                <PieChartComponent
                  data={projectStatusData}
                  nameKey="status"
                  valueKey="count"
                  height={300}
                  showLegend={true}
                />
              </CardContent>
            </Card>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card className="h-full">
              <CardHeader>
                <CardTitle>Department Budget Utilization</CardTitle>
                <CardDescription>Budget vs actual spending by department</CardDescription>
              </CardHeader>
              <CardContent>
                <BarChartComponent
                  data={departmentSpendingData}
                  xKey="department"
                  bars={[
                    { key: 'budget', name: 'Budget', color: '#1f2937' },
                    { key: 'spent', name: 'Spent', color: '#14b8a6' },
                  ]}
                  height={300}
                />
              </CardContent>
            </Card>

            <Card className="h-full">
              <CardHeader>
                <CardTitle>Financial Summary</CardTitle>
                <CardDescription>Key financial metrics at a glance</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <StatCard
                    label="Total Revenue"
                    value={formatCurrency(displayFinancial.revenue)}
                    trend="up"
                    trendValue="+13.0%"
                    color="teal"
                    icon={<DollarSign className="h-5 w-5" />}
                  />
                  <StatCard
                    label="Total Expenses"
                    value={formatCurrency(displayFinancial.expenses)}
                    trend="up"
                    trendValue="+8.5%"
                    color="red"
                    icon={<CreditCard className="h-5 w-5" />}
                  />
                  <StatCard
                    label="Net Profit"
                    value={formatCurrency(displayFinancial.profit)}
                    trend="up"
                    trendValue="+24.2%"
                    color="green"
                    icon={<Wallet className="h-5 w-5" />}
                  />
                  <StatCard
                    label="Profit Margin"
                    value={`${displayFinancial.profitMargin.toFixed(1)}%`}
                    trend="up"
                    trendValue="+1.6pp"
                    color="yellow"
                    icon={<PieChart className="h-5 w-5" />}
                  />
                </div>
                <div className="grid grid-cols-2 gap-4 pt-4 border-t border-trustguard-border">
                  <StatCard
                    label="Monthly Burn Rate"
                    value={formatCurrency(displayFinancial.burnRate)}
                    trend="down"
                    trendValue="-5.1%"
                    color="red"
                    icon={<TrendingDown className="h-5 w-5" />}
                  />
                  <StatCard
                    label="Runway"
                    value={`${displayFinancial.runway} months`}
                    trend="up"
                    trendValue="+2 mo"
                    color="green"
                    icon={<TrendingUp className="h-5 w-5" />}
                  />
                  <StatCard
                    label="MRR"
                    value={formatCurrency(displayFinancial.mrr)}
                    trend="up"
                    trendValue="+11.2%"
                    color="teal"
                    icon={<LineChart className="h-5 w-5" />}
                  />
                  <StatCard
                    label="Cash Flow"
                    value={formatCurrency(displayFinancial.cashFlow)}
                    trend="up"
                    trendValue="+18.5%"
                    color="purple"
                    icon={<ArrowUpRight className="h-5 w-5" />}
                  />
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="financial" className="space-y-6 animate-fade-in">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card className="h-full">
              <CardHeader>
                <CardTitle>Revenue Breakdown</CardTitle>
                <CardDescription>Revenue by source and category</CardDescription>
              </CardHeader>
              <CardContent>
                <AreaChartComponent
                  data={revenueData}
                  xKey="month"
                  areas={[
                    { key: 'revenue', name: 'Revenue', color: '#14b8a6', opacity: 0.3 },
                    { key: 'expenses', name: 'Expenses', color: '#ef4444', opacity: 0.3 },
                  ]}
                  height={350}
                  stacked={false}
                />
              </CardContent>
            </Card>

            <Card className="h-full">
              <CardHeader>
                <CardTitle>Cash Flow Trend</CardTitle>
                <CardDescription>Monthly net cash flow</CardDescription>
              </CardHeader>
              <CardContent>
                <LineChartComponent
                  data={revenueData.map(d => ({ month: d.month, cashFlow: d.profit }))}
                  xKey="month"
                  lines={[
                    { key: 'cashFlow', name: 'Net Cash Flow', color: '#fae67a' },
                  ]}
                  height={350}
                />
              </CardContent>
            </Card>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Revenue Metrics</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex justify-between items-center p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
                  <span className="text-gray-400">ARR</span>
                  <span className="font-bold font-mono text-white">{formatCurrency(displayFinancial.arr)}</span>
                </div>
                <div className="flex justify-between items-center p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
                  <span className="text-gray-400">MRR</span>
                  <span className="font-bold font-mono text-white">{formatCurrency(displayFinancial.mrr)}</span>
                </div>
                <div className="flex justify-between items-center p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
                  <span className="text-gray-400">Revenue Growth (YoY)</span>
                  <span className="font-bold font-mono text-trustguard-green">+{displayFinancial.revenueGrowth.toFixed(1)}%</span>
                </div>
                <div className="flex justify-between items-center p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
                  <span className="text-gray-400">Expense Growth (YoY)</span>
                  <span className="font-bold font-mono text-trustguard-red">+{displayFinancial.expenseGrowth.toFixed(1)}%</span>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Cash Position</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex justify-between items-center p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
                  <span className="text-gray-400">Current Cash</span>
                  <span className="font-bold font-mono text-white">{formatCurrency(displayFinancial.cashFlow + displayFinancial.burnRate * displayFinancial.runway)}</span>
                </div>
                <div className="flex justify-between items-center p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
                  <span className="text-gray-400">Monthly Burn</span>
                  <span className="font-bold font-mono text-trustguard-red">{formatCurrency(displayFinancial.burnRate)}</span>
                </div>
                <div className="flex justify-between items-center p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
                  <span className="text-gray-400">Runway</span>
                  <span className="font-bold font-mono text-trustguard-green">{displayFinancial.runway} months</span>
                </div>
                <div className="flex justify-between items-center p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
                  <span className="text-gray-400">Cash Flow (Month)</span>
                  <span className="font-bold font-mono text-trustguard-teal">{formatCurrency(displayFinancial.cashFlow)}</span>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Profitability</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex justify-between items-center p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
                  <span className="text-gray-400">Gross Profit</span>
                  <span className="font-bold font-mono text-white">{formatCurrency(displayFinancial.revenue - displayFinancial.expenses)}</span>
                </div>
                <div className="flex justify-between items-center p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
                  <span className="text-gray-400">Profit Margin</span>
                  <span className="font-bold font-mono text-trustguard-yellow">{displayFinancial.profitMargin.toFixed(1)}%</span>
                </div>
                <div className="flex justify-between items-center p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
                  <span className="text-gray-400">EBITDA Estimate</span>
                  <span className="font-bold font-mono text-white">{formatCurrency(displayFinancial.profit * 1.3)}</span>
                </div>
                <div className="flex justify-between items-center p-3 bg-trustguard-bg rounded-xl border border-trustguard-border">
                  <span className="text-gray-400">ROI</span>
                  <span className="font-bold font-mono text-trustguard-green">{(displayFinancial.profit / displayFinancial.expenses * 100).toFixed(1)}%</span>
                </div>
              </CardContent>
            </Card>
          </div>
        </TabsContent>

        <TabsContent value="projects" className="space-y-6 animate-fade-in">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <StatCard
              label="Total Projects"
              value={formatNumber(displayPortfolio.totalProjects)}
              trend="up"
              trendValue="+5 this quarter"
              color="teal"
              icon={<Target className="h-5 w-5" />}
            />
            <StatCard
              label="Active Projects"
              value={formatNumber(displayPortfolio.activeProjects)}
              trend="up"
              trendValue="+3"
              color="green"
              icon={<Briefcase className="h-5 w-5" />}
            />
            <StatCard
              label="At Risk"
              value={formatNumber(displayPortfolio.atRiskProjects)}
              trend="down"
              trendValue="-2"
              color="red"
              icon={<Target className="h-5 w-5" />}
            />
            <StatCard
              label="Completed"
              value={formatNumber(displayPortfolio.completedProjects)}
              trend="up"
              trendValue="+8 this quarter"
              color="purple"
              icon={<CheckSquare className="h-5 w-5" />}
            />
            <StatCard
              label="Total Budget"
              value={formatCurrency(displayPortfolio.totalBudget)}
              color="yellow"
              icon={<DollarSign className="h-5 w-5" />}
            />
            <StatCard
              label="Budget Utilization"
              value={`${displayPortfolio.budgetUtilization.toFixed(1)}%`}
              trend="up"
              trendValue="+5.2pp"
              color="teal"
              icon={<BarChart3 className="h-5 w-5" />}
            />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card className="h-full">
              <CardHeader>
                <CardTitle>Project Status Distribution</CardTitle>
                <CardDescription>All projects by current status</CardDescription>
              </CardHeader>
              <CardContent>
                <PieChartComponent
                  data={projectStatusData}
                  nameKey="status"
                  valueKey="count"
                  height={350}
                />
              </CardContent>
            </Card>

            <Card className="h-full">
              <CardHeader>
                <CardTitle>Department Project Allocation</CardTitle>
                <CardDescription>Number of projects per department</CardDescription>
              </CardHeader>
              <CardContent>
                <BarChartComponent
                  data={[
                    { department: 'Engineering', projects: 14 },
                    { department: 'Product', projects: 8 },
                    { department: 'Marketing', projects: 6 },
                    { department: 'Sales', projects: 5 },
                    { department: 'Operations', projects: 4 },
                    { department: 'R&D', projects: 5 },
                  ]}
                  xKey="department"
                  bars={[
                    { key: 'projects', name: 'Projects', color: '#14b8a6' },
                  ]}
                  height={350}
                  horizontal={true}
                />
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Project Portfolio Overview</CardTitle>
              <CardDescription>Detailed view of all projects with health indicators</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-trustguard-border">
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Project</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Department</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Status</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Health</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Budget</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Spent</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Progress</th>
                      <th className="text-left p-3 text-xs font-semibold text-trustguard-teal-light uppercase">Timeline</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-trustguard-border">
                    {[
                      { name: 'AI Detection Engine v3', dept: 'Engineering', status: 'Active', health: 'Green', budget: 850000, spent: 520000, progress: 65, timeline: 'Jan - Jun 2025' },
                      { name: 'Mobile SDK Release', dept: 'Engineering', status: 'Active', health: 'Yellow', budget: 320000, spent: 280000, progress: 85, timeline: 'Mar - May 2025' },
                      { name: 'Enterprise Sales Enablement', dept: 'Sales', status: 'Active', health: 'Green', budget: 450000, spent: 180000, progress: 40, timeline: 'Feb - Aug 2025' },
                      { name: 'Compliance Audit 2025', dept: 'Operations', status: 'At Risk', health: 'Red', budget: 180000, spent: 165000, progress: 90, timeline: 'Jan - Mar 2025' },
                      { name: 'Brand Refresh Campaign', dept: 'Marketing', status: 'Planning', health: 'Green', budget: 280000, spent: 45000, progress: 15, timeline: 'Apr - Sep 2025' },
                      { name: 'API Documentation Overhaul', dept: 'Engineering', status: 'Completed', health: 'Green', budget: 120000, spent: 118000, progress: 100, timeline: 'Oct 2024 - Jan 2025' },
                    ].map((project, i) => (
                      <tr key={i} className="hover:bg-trustguard-bg/50">
                        <td className="p-3 font-medium text-white">{project.name}</td>
                        <td className="p-3 text-gray-300">{project.dept}</td>
                        <td className="p-3">
                          <Badge variant={project.status === 'Active' ? 'default' : project.status === 'At Risk' ? 'destructive' : 'outline'}>
                            {project.status}
                          </Badge>
                        </td>
                        <td className="p-3">
                          <Badge variant={project.health === 'Green' ? 'default' : project.health === 'Yellow' ? 'secondary' : 'destructive'} className="bg-transparent border">
                            {project.health}
                          </Badge>
                        </td>
                        <td className="p-3 font-mono text-white">{formatCurrency(project.budget)}</td>
                        <td className="p-3 font-mono text-white">{formatCurrency(project.spent)}</td>
                        <td className="p-3">
                          <div className="w-32 h-2 bg-trustguard-border rounded-full overflow-hidden">
                            <div className="h-full bg-trustguard-teal rounded-full transition-all" style={{ width: `${project.progress}%` }} />
                          </div>
                        </td>
                        <td className="p-3 text-gray-400">{project.timeline}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="verification" className="space-y-6 animate-fade-in">
          <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
            <StatCard
              label="Total Verifications"
              value={formatNumber(verificationData.reduce((a, b) => a + b.completed, 0))}
              trend="up"
              trendValue="+23% this quarter"
              color="teal"
              icon={<ShieldCheck className="h-5 w-5" />}
            />
            <StatCard
              label="Completion Rate"
              value="94.2%"
              trend="up"
              trendValue="+2.4pp"
              color="green"
              icon={<CheckSquare className="h-5 w-5" />}
            />
            <StatCard
              label="Avg Processing Time"
              value="2.3 days"
              trend="down"
              trendValue="-0.5 days"
              color="yellow"
              icon={<Calendar className="h-5 w-5" />}
            />
            <StatCard
              label="Pending Queue"
              value={formatNumber(verificationData.reduce((a, b) => a + b.pending, 0))}
              trend="down"
              trendValue="-12%"
              color="red"
              icon={<Filter className="h-5 w-5" />}
            />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card className="h-full">
              <CardHeader>
                <CardTitle>Verification Volume Trend</CardTitle>
                <CardDescription>Monthly completed, pending, and failed verifications</CardDescription>
              </CardHeader>
              <CardContent>
                <BarChartComponent
                  data={verificationData}
                  xKey="month"
                  bars={[
                    { key: 'completed', name: 'Completed', color: '#22c55e' },
                    { key: 'pending', name: 'Pending', color: '#fae67a' },
                    { key: 'failed', name: 'Failed', color: '#ef4444' },
                  ]}
                  height={350}
                  stacked={true}
                />
              </CardContent>
            </Card>

            <Card className="h-full">
              <CardHeader>
                <CardTitle>Verification by Type</CardTitle>
                <CardDescription>Distribution of verification types</CardDescription>
              </CardHeader>
              <CardContent>
                <PieChartComponent
                  data={[
                    { type: 'Employee Background', count: 145 },
                    { type: 'Document Verification', count: 89 },
                    { type: 'Skill Certification', count: 67 },
                    { type: 'Reference Check', count: 45 },
                    { type: 'Vendor Compliance', count: 23 },
                  ]}
                  nameKey="type"
                  valueKey="count"
                  height={350}
                />
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  )
}