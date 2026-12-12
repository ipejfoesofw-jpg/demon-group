'use client'

import { useState, useEffect, useCallback } from 'react'
import { api } from '@/lib/api'
import type {
  CompanyKPI,
  FinancialSummary,
  ProjectPortfolioHealth,
  Department,
  Employee,
  EmployeeFilters,
  RecruitmentPipeline,
  Candidate,
  Skill,
  SkillRegistryItem,
  VerificationQueueItem,
  VerificationStats,
  Project,
  Task,
  Sprint,
  Budget,
  Expense,
  FinancialReport,
} from '@/types'

// Generic hook for fetching data
function useFetch<T>(fetchFn: () => Promise<T>, deps: any[] = []) {
  const [data, setData] = useState<T | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const refetch = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const result = await fetchFn()
      setData(result)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
    } finally {
      setLoading(false)
    }
  }, deps)

  useEffect(() => {
    refetch()
  }, [refetch])

  return { data, loading, error, refetch }
}

// Executive Dashboard Hooks
export function useCompanyKPIs() {
  return useFetch(() => api.getCompanyKPIs())
}

export function useFinancialSummary() {
  return useFetch(() => api.getFinancialSummary())
}

export function usePortfolioHealth() {
  return useFetch(() => api.getPortfolioHealth())
}

// Organization Chart Hooks
export function useDepartments() {
  return useFetch(() => api.getDepartments())
}

export function useDepartment(id: string) {
  return useFetch(() => api.getDepartment(id), [id])
}

// Employee Directory Hooks
export function useEmployees(filters?: EmployeeFilters) {
  const [data, setData] = useState<{ data: Employee[]; total: number } | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const refetch = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.getEmployees(filters)
      setData(result)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
    } finally {
      setLoading(false)
    }
  }, [filters])

  useEffect(() => {
    refetch()
  }, [refetch])

  return { data, loading, error, refetch }
}

export function useEmployee(id: string) {
  return useFetch(() => api.getEmployee(id), [id])
}

// HR Dashboard Hooks
export function useRecruitmentPipelines() {
  return useFetch(() => api.getRecruitmentPipelines())
}

export function useRecruitmentPipeline(id: string) {
  return useFetch(() => api.getRecruitmentPipeline(id), [id])
}

// Skill Registry Hooks
export function useSkills() {
  return useFetch(() => api.getSkills())
}

export function useSkillRegistry() {
  return useFetch(() => api.getSkillRegistry())
}

// Verification Center Hooks
export function useVerificationQueue(filters?: { status?: string; type?: string; department?: string }) {
  return useFetch(() => api.getVerificationQueue(filters), [filters])
}

export function useVerificationStats() {
  return useFetch(() => api.getVerificationStats())
}

// Project Portfolio Hooks
export function useProjects(filters?: { status?: string; departmentId?: string }) {
  return useFetch(() => api.getProjects(filters), [filters])
}

export function useProject(id: string) {
  return useFetch(() => api.getProject(id), [id])
}

// Task Management Hooks
export function useTasks(filters?: { projectId?: string; status?: string; assigneeId?: string; sprintId?: string }) {
  return useFetch(() => api.getTasks(filters), [filters])
}

export function useTask(id: string) {
  return useFetch(() => api.getTask(id), [id])
}

export function useSprints(projectId?: string) {
  return useFetch(() => api.getSprints(projectId), [projectId])
}

// Finance Dashboard Hooks
export function useBudgets(filters?: { departmentId?: string; fiscalYear?: string }) {
  return useFetch(() => api.getBudgets(filters), [filters])
}

export function useBudget(id: string) {
  return useFetch(() => api.getBudget(id), [id])
}

export function useExpenses(filters?: { budgetId?: string; categoryId?: string; status?: string }) {
  return useFetch(() => api.getExpenses(filters), [filters])
}

export function useFinancialReports() {
  return useFetch(() => api.getFinancialReports())
}

// Mutation hooks
export function useCreateDepartment() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (data: Partial<Department>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.createDepartment(data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useUpdateDepartment() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (id: string, data: Partial<Department>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.updateDepartment(id, data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useCreateEmployee() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (data: Partial<Employee>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.createEmployee(data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useUpdateEmployee() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (id: string, data: Partial<Employee>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.updateEmployee(id, data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useCreateRecruitmentPipeline() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (data: Partial<RecruitmentPipeline>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.createRecruitmentPipeline(data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useUpdateRecruitmentPipeline() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (id: string, data: Partial<RecruitmentPipeline>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.updateRecruitmentPipeline(id, data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useAddCandidate() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (pipelineId: string, data: Partial<Candidate>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.addCandidate(pipelineId, data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useMoveCandidateStage() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (pipelineId: string, candidateId: string, stage: string) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.moveCandidateStage(pipelineId, candidateId, stage)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useCreateSkill() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (data: Partial<Skill>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.createSkill(data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useCreateSkillRegistryItem() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (data: Partial<SkillRegistryItem>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.createSkillRegistryItem(data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useUpdateSkillRegistryItem() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (id: string, data: Partial<SkillRegistryItem>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.updateSkillRegistryItem(id, data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useApproveSkillRegistryItem() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (id: string, approvedBy: string) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.approveSkillRegistryItem(id, approvedBy)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useRejectSkillRegistryItem() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (id: string, reason: string) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.rejectSkillRegistryItem(id, reason)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useInstallSkillRegistryItem() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (id: string, installedBy: string, notes?: string) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.installSkillRegistryItem(id, installedBy, notes)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useAssignVerifier() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (itemId: string, verifierId: string) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.assignVerifier(itemId, verifierId)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useUpdateVerificationStatus() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (itemId: string, status: string, notes?: string) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.updateVerificationStatus(itemId, status, notes)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useCompleteVerificationChecklist() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (itemId: string, checklistItemId: string, completed: boolean, notes?: string) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.completeVerificationChecklist(itemId, checklistItemId, completed, notes)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useCreateProject() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (data: Partial<Project>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.createProject(data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useUpdateProject() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (id: string, data: Partial<Project>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.updateProject(id, data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useCreateTask() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (data: Partial<Task>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.createTask(data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useUpdateTask() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (id: string, data: Partial<Task>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.updateTask(id, data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useMoveTaskStatus() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (taskId: string, status: string) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.moveTaskStatus(taskId, status)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useAddTaskComment() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (taskId: string, content: string) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.addTaskComment(taskId, content)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useCreateSprint() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (data: Partial<Sprint>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.createSprint(data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useCreateBudget() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (data: Partial<Budget>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.createBudget(data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useUpdateBudget() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (id: string, data: Partial<Budget>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.updateBudget(id, data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useCreateExpense() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (data: Partial<Expense>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.createExpense(data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useUpdateExpense() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (id: string, data: Partial<Expense>) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.updateExpense(id, data)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useApproveExpense() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (id: string) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.approveExpense(id)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}

export function useGenerateFinancialReport() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const mutate = async (type: string, period: string) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.generateFinancialReport(type, period)
      return result
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred')
      throw err
    } finally {
      setLoading(false)
    }
  }

  return { mutate, loading, error }
}