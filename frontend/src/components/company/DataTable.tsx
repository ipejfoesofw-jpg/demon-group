'use client'

import { useState, useMemo } from 'react'
import { cn } from '@/lib/utils'
import { ChevronUp, ChevronDown, Search, Filter, ChevronLeft, ChevronRight } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/Select'

export interface Column<T> {
  key: string
  header: string
  render?: (row: T, index: number) => React.ReactNode
  sortable?: boolean
  filterable?: boolean
  filterOptions?: { value: string; label: string }[]
  width?: string
  align?: 'left' | 'center' | 'right'
}

export interface DataTableProps<T> {
  data: T[]
  columns: Column<T>[]
  loading?: boolean
  emptyMessage?: string
  sortable?: boolean
  filterable?: boolean
  pagination?: boolean
  pageSize?: number
  onRowClick?: (row: T) => void
  selection?: boolean
  selectedRows?: Set<string>
  onSelectionChange?: (selected: Set<string>) => void
  rowKey: keyof T | ((row: T) => string)
  className?: string
}

export function DataTable<T extends Record<string, any>>({
  data,
  columns,
  loading = false,
  emptyMessage = 'No data available',
  sortable = true,
  filterable = true,
  pagination = true,
  pageSize = 10,
  onRowClick,
  selection = false,
  selectedRows = new Set(),
  onSelectionChange,
  rowKey,
  className,
}: DataTableProps<T>) {
  const [sortConfig, setSortConfig] = useState<{ key: string; direction: 'asc' | 'desc' } | null>(null)
  const [filters, setFilters] = useState<Record<string, string>>({})
  const [currentPage, setCurrentPage] = useState(1)
  const [localSelectedRows, setLocalSelectedRows] = useState<Set<string>>(selectedRows)

  useEffect(() => {
    setLocalSelectedRows(selectedRows)
  }, [selectedRows])

  const handleSort = (key: string) => {
    if (!sortable) return
    setSortConfig(current => {
      if (current?.key === key && current.direction === 'asc') {
        return { key, direction: 'desc' }
      }
      return { key, direction: 'asc' }
    })
  }

  const handleFilterChange = (key: string, value: string) => {
    setFilters(prev => ({ ...prev, [key]: value }))
    setCurrentPage(1)
  }

  const handleSelectionChange = (rowId: string, checked: boolean) => {
    const newSelected = new Set(localSelectedRows)
    if (checked) {
      newSelected.add(rowId)
    } else {
      newSelected.delete(rowId)
    }
    setLocalSelectedRows(newSelected)
    onSelectionChange?.(newSelected)
  }

  const handleSelectAll = (checked: boolean) => {
    const newSelected = new Set<string>()
    if (checked) {
      processedData.forEach(row => {
        const id = typeof rowKey === 'function' ? rowKey(row) : String(row[rowKey])
        newSelected.add(id)
      })
    }
    setLocalSelectedRows(newSelected)
    onSelectionChange?.(newSelected)
  }

  const processedData = useMemo(() => {
    let result = [...data]

    // Apply filters
    if (filterable) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value) {
          result = result.filter(row => {
            const cellValue = String(row[key] ?? '').toLowerCase()
            return cellValue.includes(value.toLowerCase())
          })
        }
      })
    }

    // Apply sorting
    if (sortConfig) {
      result.sort((a, b) => {
        const aVal = a[sortConfig.key]
        const bVal = b[sortConfig.key]
        if (aVal < bVal) return sortConfig.direction === 'asc' ? -1 : 1
        if (aVal > bVal) return sortConfig.direction === 'asc' ? 1 : -1
        return 0
      })
    }

    return result
  }, [data, filters, sortConfig])

  const totalPages = Math.ceil(processedData.length / pageSize)
  const paginatedData = pagination
    ? processedData.slice((currentPage - 1) * pageSize, currentPage * pageSize)
    : processedData

  const getRowId = (row: T) => typeof rowKey === 'function' ? rowKey(row) : String(row[rowKey])

  const allSelected = paginatedData.length > 0 && paginatedData.every(row => localSelectedRows.has(getRowId(row)))
  const someSelected = paginatedData.some(row => localSelectedRows.has(getRowId(row)))

  if (loading) {
    return (
      <div className={cn('bg-trustguard-surface border border-trustguard-border rounded-2xl overflow-hidden', className)}>
        <div className="animate-pulse space-y-4 p-6">
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="h-12 bg-trustguard-bg rounded-lg border border-trustguard-border" />
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className={cn('bg-trustguard-surface border border-trustguard-border rounded-2xl overflow-hidden', className)}>
      {(filterable || selection) && (
        <div className="p-4 border-b border-trustguard-border flex flex-col sm:flex-row gap-4 items-start sm:items-center justify-between">
          {filterable && (
            <div className="flex flex-wrap gap-2 w-full sm:w-auto">
              {columns.filter(c => c.filterable).map(column => (
                <div key={column.key} className="relative">
                  {column.filterOptions ? (
                    <Select value={filters[column.key] || ''} onValueChange={value => handleFilterChange(column.key, value)}>
                      <SelectTrigger className="w-48">
                        <SelectValue placeholder={column.header} />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="">All</SelectItem>
                        {column.filterOptions.map(opt => (
                          <SelectItem key={opt.value} value={opt.value}>{opt.label}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  ) : (
                    <Input
                      placeholder={`Filter ${column.header}...`}
                      value={filters[column.key] || ''}
                      onChange={e => handleFilterChange(column.key, e.target.value)}
                      className="w-48"
                      leftIcon={<Search className="h-4 w-4 text-gray-400" />}
                    />
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="bg-trustguard-bg border-b border-trustguard-border">
              {selection && (
                <th className="px-4 py-3 text-left w-12">
                  <input
                    type="checkbox"
                    checked={allSelected}
                    indeterminate={someSelected && !allSelected}
                    onChange={e => handleSelectAll(e.target.checked)}
                    className="w-4 h-4 rounded border-trustguard-border bg-trustguard-bg text-trustguard-teal focus:ring-trustguard-teal"
                  />
                </th>
              )}
              {columns.map(column => (
                <th
                  key={column.key}
                  className={cn(
                    'px-4 py-3 text-left text-xs font-semibold text-trustguard-teal-light uppercase tracking-wider',
                    column.align === 'center' && 'text-center',
                    column.align === 'right' && 'text-right',
                    column.sortable && sortable && 'cursor-pointer hover:text-trustguard-teal select-none'
                  )}
                  style={{ width: column.width }}
                  onClick={() => column.sortable && sortable && handleSort(column.key)}
                >
                  <div className="flex items-center gap-1">
                    {column.header}
                    {column.sortable && sortable && sortConfig?.key === column.key && (
                      sortConfig.direction === 'asc' ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />
                    )}
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-trustguard-border">
            {paginatedData.length === 0 ? (
              <tr>
                <td colSpan={columns.length + (selection ? 1 : 0)} className="px-4 py-12 text-center text-gray-400">
                  {emptyMessage}
                </td>
              </tr>
            ) : (
              paginatedData.map((row, index) => (
                <tr
                  key={getRowId(row)}
                  className={cn(
                    'transition-colors',
                    onRowClick && 'cursor-pointer hover:bg-trustguard-teal/5',
                    localSelectedRows.has(getRowId(row)) && 'bg-trustguard-teal/10'
                  )}
                  onClick={() => onRowClick?.(row)}
                >
                  {selection && (
                    <td className="px-4 py-3">
                      <input
                        type="checkbox"
                        checked={localSelectedRows.has(getRowId(row))}
                        onChange={e => handleSelectionChange(getRowId(row), e.target.checked)}
                        className="w-4 h-4 rounded border-trustguard-border bg-trustguard-bg text-trustguard-teal focus:ring-trustguard-teal"
                      />
                    </td>
                  )}
                  {columns.map(column => (
                    <td
                      key={column.key}
                      className={cn(
                        'px-4 py-3 text-sm text-white',
                        column.align === 'center' && 'text-center',
                        column.align === 'right' && 'text-right'
                      )}
                    >
                      {column.render ? column.render(row, index) : String(row[column.key] ?? '')}
                    </td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {pagination && totalPages > 1 && (
        <div className="px-4 py-3 border-t border-trustguard-border flex items-center justify-between">
          <div className="text-sm text-gray-400">
            Showing {(currentPage - 1) * pageSize + 1} to {Math.min(currentPage * pageSize, processedData.length)} of {processedData.length} results
          </div>
          <div className="flex items-center gap-2">
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
              disabled={currentPage === 1}
              aria-label="Previous page"
            >
              <ChevronLeft className="h-4 w-4" />
            </Button>
            {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
              let pageNum: number
              if (totalPages <= 5) {
                pageNum = i + 1
              } else if (currentPage <= 3) {
                pageNum = i + 1
              } else if (currentPage >= totalPages - 2) {
                pageNum = totalPages - 4 + i
              } else {
                pageNum = currentPage - 2 + i
              }
              return (
                <Button
                  key={pageNum}
                  variant={currentPage === pageNum ? 'default' : 'ghost'}
                  size="sm"
                  onClick={() => setCurrentPage(pageNum)}
                  className="h-8 w-8 px-0"
                >
                  {pageNum}
                </Button>
              )
            })}
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
              disabled={currentPage === totalPages}
              aria-label="Next page"
            >
              <ChevronRight className="h-4 w-4" />
            </Button>
          </div>
        </div>
      )}
    </div>
  )
}