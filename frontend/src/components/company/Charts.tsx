'use client'

import {
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ComposedChart,
} from 'recharts'
import { cn } from '@/lib/utils'

const COLORS = [
  '#14b8a6', // teal
  '#fae67a', // yellow
  '#8b5cf6', // purple
  '#f97316', // orange
  '#22c55e', // green
  '#ef4444', // red
  '#06b6d4', // cyan
  '#ec4899', // pink
]

interface ChartContainerProps {
  children: React.ReactNode
  className?: string
  height?: number
}

export function ChartContainer({ children, className, height = 300 }: ChartContainerProps) {
  return (
    <div className={cn('w-full bg-trustguard-surface border border-trustguard-border rounded-2xl p-6', className)} style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        {children}
      </ResponsiveContainer>
    </div>
  )
}

interface LineChartProps {
  data: Record<string, any>[]
  xKey: string
  lines: { key: string; name: string; color?: string }[]
  height?: number
  className?: string
  showGrid?: boolean
  showLegend?: boolean
}

export function LineChartComponent({ data, xKey, lines, height = 300, className, showGrid = true, showLegend = true }: LineChartProps) {
  return (
    <ChartContainer height={height} className={className}>
      <LineChart data={data} margin={{ top: 20, right: showLegend ? 120 : 20, left: 60, bottom: 40 }}>
        {showGrid && <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" vertical={false} />}
        <XAxis
          dataKey={xKey}
          stroke="#64748b"
          fontSize={12}
          tick={{ fill: '#64748b' }}
          axisLine={{ stroke: '#1f2937' }}
          tickLine={{ stroke: '#1f2937' }}
        />
        <YAxis
          stroke="#64748b"
          fontSize={12}
          tick={{ fill: '#64748b' }}
          axisLine={{ stroke: '#1f2937' }}
          tickLine={{ stroke: '#1f2937' }}
          tickFormatter={value => value >= 1000 ? `${(value / 1000).toFixed(1)}k` : value}
        />
        <Tooltip
          contentStyle={{
            backgroundColor: '#111827',
            border: '1px solid #1f2937',
            borderRadius: '12px',
            boxShadow: '0 10px 40px rgba(0,0,0,0.5)',
          }}
          labelStyle={{ color: '#f8fafc', fontWeight: 600 }}
          itemStyle={{ padding: '4px 12px' }}
        />
        {showLegend && <Legend wrapperStyle={{ paddingTop: 20 }} />}
        {lines.map((line, index) => (
          <Line
            key={line.key}
            type="monotone"
            dataKey={line.key}
            name={line.name}
            stroke={line.color || COLORS[index % COLORS.length]}
            strokeWidth={2}
            dot={false}
            activeDot={{ r: 6, strokeWidth: 2 }}
          />
        ))}
      </LineChart>
    </ChartContainer>
  )
}

interface AreaChartProps {
  data: Record<string, any>[]
  xKey: string
  areas: { key: string; name: string; color?: string; opacity?: number }[]
  height?: number
  className?: string
  stacked?: boolean
  showLegend?: boolean
}

export function AreaChartComponent({ data, xKey, areas, height = 300, className, stacked = false, showLegend = true }: AreaChartProps) {
  return (
    <ChartContainer height={height} className={className}>
      <AreaChart data={data} margin={{ top: 20, right: showLegend ? 120 : 20, left: 60, bottom: 40 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" vertical={false} />
        <XAxis
          dataKey={xKey}
          stroke="#64748b"
          fontSize={12}
          tick={{ fill: '#64748b' }}
          axisLine={{ stroke: '#1f2937' }}
          tickLine={{ stroke: '#1f2937' }}
        />
        <YAxis
          stroke="#64748b"
          fontSize={12}
          tick={{ fill: '#64748b' }}
          axisLine={{ stroke: '#1f2937' }}
          tickLine={{ stroke: '#1f2937' }}
          tickFormatter={value => value >= 1000 ? `${(value / 1000).toFixed(1)}k` : value}
        />
        <Tooltip
          contentStyle={{
            backgroundColor: '#111827',
            border: '1px solid #1f2937',
            borderRadius: '12px',
            boxShadow: '0 10px 40px rgba(0,0,0,0.5)',
          }}
          labelStyle={{ color: '#f8fafc', fontWeight: 600 }}
        />
        {showLegend && <Legend wrapperStyle={{ paddingTop: 20 }} />}
        {areas.map((area, index) => (
          <Area
            key={area.key}
            type="monotone"
            dataKey={area.key}
            name={area.name}
            stroke={area.color || COLORS[index % COLORS.length]}
            fill={area.color || COLORS[index % COLORS.length]}
            fillOpacity={area.opacity || 0.3}
            strokeWidth={2}
            stackId={stacked ? 'stack' : undefined}
          />
        ))}
      </AreaChart>
    </ChartContainer>
  )
}

interface BarChartProps {
  data: Record<string, any>[]
  xKey: string
  bars: { key: string; name: string; color?: string }[]
  height?: number
  className?: string
  horizontal?: boolean
  stacked?: boolean
  showLegend?: boolean
}

export function BarChartComponent({ data, xKey, bars, height = 300, className, horizontal = false, stacked = false, showLegend = true }: BarChartProps) {
  return (
    <ChartContainer height={height} className={className}>
      <BarChart
        data={data}
        layout={horizontal ? 'vertical' : 'horizontal'}
        margin={{ top: 20, right: showLegend ? 120 : 20, left: horizontal ? 100 : 60, bottom: horizontal ? 60 : 40 }}
      >
        <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" vertical={!horizontal} horizontal={horizontal} />
        {horizontal ? (
          <YAxis
            type="category"
            dataKey={xKey}
            stroke="#64748b"
            fontSize={12}
            tick={{ fill: '#64748b' }}
            axisLine={{ stroke: '#1f2937' }}
            tickLine={{ stroke: '#1f2937' }}
            width={100}
          />
        ) : (
          <XAxis
            dataKey={xKey}
            stroke="#64748b"
            fontSize={12}
            tick={{ fill: '#64748b' }}
            axisLine={{ stroke: '#1f2937' }}
            tickLine={{ stroke: '#1f2937' }}
          />
        )}
        {horizontal ? (
          <XAxis
            stroke="#64748b"
            fontSize={12}
            tick={{ fill: '#64748b' }}
            axisLine={{ stroke: '#1f2937' }}
            tickLine={{ stroke: '#1f2937' }}
            tickFormatter={value => value >= 1000 ? `${(value / 1000).toFixed(1)}k` : value}
          />
        ) : (
          <YAxis
            stroke="#64748b"
            fontSize={12}
            tick={{ fill: '#64748b' }}
            axisLine={{ stroke: '#1f2937' }}
            tickLine={{ stroke: '#1f2937' }}
            tickFormatter={value => value >= 1000 ? `${(value / 1000).toFixed(1)}k` : value}
          />
        )}
        <Tooltip
          contentStyle={{
            backgroundColor: '#111827',
            border: '1px solid #1f2937',
            borderRadius: '12px',
            boxShadow: '0 10px 40px rgba(0,0,0,0.5)',
          }}
          labelStyle={{ color: '#f8fafc', fontWeight: 600 }}
        />
        {showLegend && <Legend wrapperStyle={{ paddingTop: 20 }} />}
        {bars.map((bar, index) => (
          <Bar
            key={bar.key}
            dataKey={bar.key}
            name={bar.name}
            fill={bar.color || COLORS[index % COLORS.length]}
            radius={[4, 4, 0, 0]}
            stackId={stacked ? 'stack' : undefined}
          />
        ))}
      </BarChart>
    </ChartContainer>
  )
}

interface PieChartProps {
  data: Record<string, any>[]
  nameKey: string
  valueKey: string
  height?: number
  className?: string
  showLegend?: boolean
  innerRadius?: number
  outerRadius?: number
}

export function PieChartComponent({ data, nameKey, valueKey, height = 300, className, showLegend = true, innerRadius = 60, outerRadius = 100 }: PieChartProps) {
  return (
    <ChartContainer height={height} className={className}>
      <PieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          innerRadius={innerRadius}
          outerRadius={outerRadius}
          paddingAngle={2}
          dataKey={valueKey}
          nameKey={nameKey}
          label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
          labelLine={{ stroke: '#1f2937' }}
          stroke="#0a0f1a"
          strokeWidth={2}
        >
          {data.map((_, index) => (
            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
          ))}
        </Pie>
        <Tooltip
          contentStyle={{
            backgroundColor: '#111827',
            border: '1px solid #1f2937',
            borderRadius: '12px',
            boxShadow: '0 10px 40px rgba(0,0,0,0.5)',
          }}
          formatter={(value: number) => [new Intl.NumberFormat().format(value), '']}
        />
        {showLegend && <Legend wrapperStyle={{ paddingTop: 20 }} />}
      </PieChart>
    </ChartContainer>
  )
}

interface ComposedChartProps {
  data: Record<string, any>[]
  xKey: string
  bars: { key: string; name: string; color?: string }[]
  lines: { key: string; name: string; color?: string }[]
  height?: number
  className?: string
  showLegend?: boolean
}

export function ComposedChartComponent({ data, xKey, bars, lines, height = 300, className, showLegend = true }: ComposedChartProps) {
  return (
    <ChartContainer height={height} className={className}>
      <ComposedChart data={data} margin={{ top: 20, right: showLegend ? 120 : 20, left: 60, bottom: 40 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" vertical={false} />
        <XAxis
          dataKey={xKey}
          stroke="#64748b"
          fontSize={12}
          tick={{ fill: '#64748b' }}
          axisLine={{ stroke: '#1f2937' }}
          tickLine={{ stroke: '#1f2937' }}
        />
        <YAxis
          yAxisId="left"
          stroke="#64748b"
          fontSize={12}
          tick={{ fill: '#64748b' }}
          axisLine={{ stroke: '#1f2937' }}
          tickLine={{ stroke: '#1f2937' }}
          tickFormatter={value => value >= 1000 ? `${(value / 1000).toFixed(1)}k` : value}
        />
        <YAxis
          yAxisId="right"
          orientation="right"
          stroke="#64748b"
          fontSize={12}
          tick={{ fill: '#64748b' }}
          axisLine={{ stroke: '#1f2937' }}
          tickLine={{ stroke: '#1f2937' }}
          tickFormatter={value => `${value}%`}
          domain={[0, 100]}
        />
        <Tooltip
          contentStyle={{
            backgroundColor: '#111827',
            border: '1px solid #1f2937',
            borderRadius: '12px',
            boxShadow: '0 10px 40px rgba(0,0,0,0.5)',
          }}
          labelStyle={{ color: '#f8fafc', fontWeight: 600 }}
        />
        {showLegend && <Legend wrapperStyle={{ paddingTop: 20 }} />}
        {bars.map((bar, index) => (
          <Bar
            key={bar.key}
            dataKey={bar.key}
            name={bar.name}
            fill={bar.color || COLORS[index % COLORS.length]}
            radius={[4, 4, 0, 0]}
            yAxisId="left"
          />
        ))}
        {lines.map((line, index) => (
          <Line
            key={line.key}
            type="monotone"
            dataKey={line.key}
            name={line.name}
            stroke={line.color || COLORS[(bars.length + index) % COLORS.length]}
            strokeWidth={2}
            dot={false}
            activeDot={{ r: 6, strokeWidth: 2 }}
            yAxisId="right"
          />
        ))}
      </ComposedChart>
    </ChartContainer>
  )
}

// Sparkline component for small inline charts
interface SparklineProps {
  data: number[]
  color?: string
  width?: number
  height?: number
  showArea?: boolean
}

export function Sparkline({ data, color = '#14b8a6', width = 100, height = 30, showArea = true }: SparklineProps) {
  if (data.length === 0) return null

  const points = data.map((value, index) => ({
    x: (index / (data.length - 1)) * width,
    y: height - (value / Math.max(...data)) * height,
  }))

  const path = points.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ')
  const areaPath = `${path} L${width} ${height} L0 ${height} Z`

  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} className="overflow-visible">
      {showArea && (
        <path
          d={areaPath}
          fill={color}
          fillOpacity={0.1}
          stroke="none"
        />
      )}
      <path
        d={path}
        stroke={color}
        strokeWidth={2}
        fill="none"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle
        cx={points[points.length - 1].x}
        cy={points[points.length - 1].y}
        r={3}
        fill={color}
        stroke="#0a0f1a"
        strokeWidth={2}
      />
    </svg>
  )
}