/**
 * DEMON GROUP - OpenAI Codex Platform Entry Point
 *
 * Main entry point for the DEMON GROUP skill when running in OpenAI Codex.
 * Provides compatible API surface for Codex agent integration.
 */

import { loadConfig, getConfig, setLicense } from '../lib/config/loader';
import { createEmployee, getAllEmployees, getEmployee, getOrgChart } from '../lib/employee/registry';
import { getAllDepartments, syncDepartmentMembers, getDepartmentWithMembers } from '../lib/department/manager';
import { createProject, getAllProjects, getProjectWithTeam } from '../lib/project/manager';
import { requestVerification, createMandatoryVerificationChain, getPendingVerifications, getVerificationStats } from '../lib/verification/engine';
import { createMemoryEntry, queryMemory, getRecentMemory, getMemoryStats } from '../lib/memory/store';
import { analyzeWorkforce, discoverCandidates, hireCandidate, autoHireForGaps, getHRStats } from '../lib/hr/recruiter';
import { hasPermission, getEffectivePermissions } from '../lib/permissions/rbac';
import { getAuditEvents, getAuditStats, exportAuditLog } from '../lib/audit/logger';
import { validateLicenseKey, generateDeviceId } from '../lib/config/validator';

// Codex-compatible tool interface
export interface CodexTool {
  name: string;
  description: string;
  parameters: Record<string, unknown>;
  execute: (args: Record<string, unknown>) => Promise<CodexToolResult>;
}

export interface CodexToolResult {
  success: boolean;
  output?: string;
  data?: unknown;
  error?: string;
}

// Tool registry for Codex
const toolRegistry = new Map<string, CodexTool>();

function registerTool(tool: CodexTool): void {
  toolRegistry.set(tool.name, tool);
}

function getTool(name: string): CodexTool | undefined {
  return toolRegistry.get(name);
}

function listTools(): CodexTool[] {
  return Array.from(toolRegistry.values());
}

// ============================================
// Initialization
// ============================================

let initialized = false;

export async function initializeCodex(): Promise<void> {
  if (initialized) return;

  await loadConfig();

  // Auto-seed company if empty
  const employees = await getAllEmployees();
  if (employees.length === 0) {
    await seedCompany();
  }

  await syncDepartmentMembers();
  initialized = true;
}

async function seedCompany(): Promise<void> {
  // Create CEO first
  const ceo = await createEmployee('ceo', { name: 'CEO' });

  // Create other executives
  const coo = await createEmployee('coo', { name: 'COO', managerId: ceo.id });
  const cto = await createEmployee('cto', { name: 'CTO', managerId: ceo.id });
  const cfo = await createEmployee('cfo', { name: 'CFO', managerId: ceo.id });

  // Create VPs
  const vpEng = await createEmployee('vp-engineering', { name: 'VP Engineering', managerId: cto.id });
  const vpProd = await createEmployee('vp-product', { name: 'VP Product', managerId: ceo.id });

  // Create department heads
  const engManager = await createEmployee('engineering-manager', { name: 'Engineering Manager', managerId: vpEng.id });
  const hrDirector = await createEmployee('hr-director', { name: 'HR Director', managerId: coo.id });
  const financeDirector = await createEmployee('finance-director', { name: 'Finance Director', managerId: cfo.id });
  const verificationLead = await createEmployee('verification-lead', { name: 'Verification Lead', managerId: cto.id });
  const projectManager = await createEmployee('project-manager', { name: 'Project Manager', managerId: coo.id });

  // Create individual contributors
  await createEmployee('senior-engineer', { name: 'Senior Engineer', managerId: engManager.id });
  await createEmployee('engineer', { name: 'Engineer', managerId: engManager.id });
  await createEmployee('junior-engineer', { name: 'Junior Engineer', managerId: engManager.id });
  await createEmployee('recruiter', { name: 'Recruiter', managerId: hrDirector.id });
  await createEmployee('verification-engineer', { name: 'Verification Engineer', managerId: verificationLead.id });

  // Create initial project
  await createProject(
    'DEMON GROUP Platform',
    'Core platform development for DEMON GROUP skill',
    'engineering',
    ceo.id,
    { templateId: 'standard', visibility: 'company' }
  );
}

// ============================================
// License Tools
// ============================================

registerTool({
  name: 'license_activate',
  description: 'Activate a DEMON GROUP license key',
  parameters: {
    type: 'object',
    properties: {
      key: { type: 'string', description: 'License key (format: dg_[a-zA-Z0-9]{32})' }
    },
    required: ['key']
  },
  execute: async ({ key }) => {
    if (!validateLicenseKey(key as string)) {
      return { success: false, error: 'Invalid license key format' };
    }

    const deviceId = generateDeviceId();
    const config = getConfig();

    const license = {
      key,
      plan: 'pro' as const,
      deviceId,
      expiresAt: new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString(),
      features: config.planFeatures.pro,
      status: 'active' as const,
      activatedAt: new Date().toISOString()
    };

    await setLicense(license);
    return {
      success: true,
      output: `License activated: ${key}\nPlan: ${license.plan}\nDevice: ${deviceId}\nExpires: ${license.expiresAt}`
    };
  }
});

registerTool({
  name: 'license_status',
  description: 'Show current license status and features',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    const config = getConfig();
    const features = Object.entries(config.license.features)
      .map(([k, v]) => `  ${k}: ${v}`)
      .join('\n');

    return {
      success: true,
      output: `License Status:\n  Key: ${config.license.key || 'Not set'}\n  Plan: ${config.license.plan}\n  Device: ${config.license.deviceId}\n  Expires: ${config.license.expiresAt || 'Never'}\n  Status: ${config.license.status || 'unknown'}\n\nFeatures:\n${features}`
    };
  }
});

// ============================================
// Employee Tools
// ============================================

registerTool({
  name: 'employee_list',
  description: 'List all employees with optional filters',
  parameters: {
    type: 'object',
    properties: {
      department: { type: 'string' },
      role: { type: 'string' }
    }
  },
  execute: async ({ department, role }) => {
    let employees = await getAllEmployees();

    if (department) employees = employees.filter(e => e.department === department);
    if (role) employees = employees.filter(e => e.role === role);

    const output = employees
      .map(e => `  ${e.name} (${e.role}) - ${e.department} - ${e.status} - ${e.id.slice(0,8)}`)
      .join('\n');

    return { success: true, output: `Employees:\n${output}\n\nTotal: ${employees.length}` };
  }
});

registerTool({
  name: 'employee_show',
  description: 'Show detailed employee information',
  parameters: {
    type: 'object',
    properties: { id: { type: 'string' } },
    required: ['id']
  },
  execute: async ({ id }) => {
    const emp = await getEmployee(id as string);
    if (!emp) return { success: false, error: 'Employee not found' };

    const manager = emp.managerId ? await getEmployee(emp.managerId) : null;
    const skills = emp.skills.map(s => `  ${s.name} (${s.category}) - Level ${s.proficiency} ${s.verified ? '✓' : ''}`).join('\n');
    const history = emp.workHistory.map(w => `  ${w.projectName} (${w.role}) - ${w.startDate} to ${w.endDate || 'present'}`).join('\n');

    return {
      success: true,
      output: `Employee: ${emp.name}
  ID: ${emp.id}
  Email: ${emp.email}
  Role: ${emp.role} (${emp.title})
  Department: ${emp.department}
  Status: ${emp.status}
  Hired: ${emp.hiredAt}
  Manager: ${manager?.name || 'None'}
  Reports: ${emp.directReports.length}

Skills:
${skills}

Work History:
${history}`
    };
  }
});

registerTool({
  name: 'employee_create',
  description: 'Create employee from role template',
  parameters: {
    type: 'object',
    properties: {
      role: { type: 'string', description: 'Role template ID' },
      name: { type: 'string' },
      managerId: { type: 'string' }
    },
    required: ['role']
  },
  execute: async ({ role, name, managerId }) => {
    const emp = await createEmployee(role as any, { name: name as string, managerId: managerId as string });
    return { success: true, output: `Created ${emp.role}: ${emp.name} (${emp.id})`, data: emp };
  }
});

registerTool({
  name: 'employee_org_chart',
  description: 'Show organizational chart',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    const chart = await getOrgChart();
    const lines: string[] = ['Organizational Chart:'];

    for (const [id, { employee, reports }] of Object.entries(chart)) {
      const indent = employee.managerId ? '  ' : '';
      lines.push(`${indent}${employee.name} (${employee.role})`);
      for (const report of reports) {
        lines.push(`${indent}  └─ ${report.name} (${report.role})`);
      }
    }

    return { success: true, output: lines.join('\n') };
  }
});

// ============================================
// Department Tools
// ============================================

registerTool({
  name: 'department_list',
  description: 'List all departments with KPIs',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    const depts = await getAllDepartments();
    const lines: string[] = [];

    for (const d of depts) {
      lines.push(`${d.displayName} (${d.name}) - ${d.members.length} members`);
      for (const kpi of d.kpis) {
        lines.push(`  ${kpi.name}: ${kpi.current}/${kpi.target} ${kpi.unit} (${kpi.frequency})`);
      }
    }

    return { success: true, output: lines.join('\n') };
  }
});

registerTool({
  name: 'department_show',
  description: 'Show department with members',
  parameters: {
    type: 'object',
    properties: { name: { type: 'string' } },
    required: ['name']
  },
  execute: async ({ name }) => {
    const { department, members } = await getDepartmentWithMembers(name as any);
    const memberLines = members.map(m => `  ${m.name} (${m.role}) - ${m.title}`).join('\n');
    const kpiLines = department.kpis.map(kpi => `  ${kpi.name}: ${kpi.current}/${kpi.target} ${kpi.unit}`).join('\n');

    return {
      success: true,
      output: `Department: ${department.displayName}
  Members: ${members.length}
${memberLines}

KPIs:
${kpiLines}`
    };
  }
});

// ============================================
// Project Tools
// ============================================

registerTool({
  name: 'project_list',
  description: 'List projects with optional filters',
  parameters: {
    type: 'object',
    properties: {
      status: { type: 'string' },
      department: { type: 'string' }
    }
  },
  execute: async ({ status, department }) => {
    const projects = await getAllProjects({ status, department } as any);
    const output = projects
      .map(p => `  ${p.name} [${p.status}] - ${p.departmentId} - ${p.teamMembers.length} members - ${p.id.slice(0,8)}`)
      .join('\n');

    return { success: true, output: `Projects:\n${output}` };
  }
});

registerTool({
  name: 'project_create',
  description: 'Create a new project',
  parameters: {
    type: 'object',
    properties: {
      name: { type: 'string' },
      description: { type: 'string' },
      department: { type: 'string' },
      ownerId: { type: 'string' },
      templateId: { type: 'string' },
      visibility: { type: 'string', enum: ['private', 'department', 'company', 'public'] }
    },
    required: ['name', 'description', 'department', 'ownerId']
  },
  execute: async ({ name, description, department, ownerId, templateId, visibility }) => {
    const project = await createProject(name as string, description as string, department as any, ownerId as string, {
      templateId: templateId as string,
      visibility: visibility as any
    });
    return { success: true, output: `Created project: ${project.name} (${project.id})`, data: project };
  }
});

registerTool({
  name: 'project_show',
  description: 'Show project with team members',
  parameters: {
    type: 'object',
    properties: { id: { type: 'string' } },
    required: ['id']
  },
  execute: async ({ id }) => {
    const { project, team } = await getProjectWithTeam(id as string);
    const teamLines = team
      .filter(m => m.employee)
      .map(m => `  ${m.employee!.name} (${m.role}) - ${m.allocationPercent}%`)
      .join('\n');

    return {
      success: true,
      output: `Project: ${project.name}
  Status: ${project.status}
  Department: ${project.departmentId}
  Owner: ${(await getEmployee(project.ownerId))?.name}
  Team (${team.length}):
${teamLines}`
    };
  }
});

registerTool({
  name: 'project_templates',
  description: 'List available project templates',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    const { getProjectTemplates } = await import('../lib/project/manager');
    const templates = await getProjectTemplates();
    const output = templates.map(t => `${t.id}: ${t.name} - ${t.description} (${t.estimatedDurationDays} days)`).join('\n');
    return { success: true, output: `Project Templates:\n${output}` };
  }
});

// ============================================
// Verification Tools
// ============================================

registerTool({
  name: 'verify_request',
  description: 'Request a verification',
  parameters: {
    type: 'object',
    properties: {
      projectId: { type: 'string' },
      type: { type: 'string', enum: ['code-review', 'security-audit', 'adversarial-review', 'architecture-review', 'performance-review', 'compliance-review'] },
      requesterId: { type: 'string' },
      taskId: { type: 'string' }
    },
    required: ['projectId', 'type', 'requesterId']
  },
  execute: async ({ projectId, type, requesterId, taskId }) => {
    const verification = await requestVerification(projectId as string, type as any, requesterId as string, taskId as string);
    return {
      success: true,
      output: `Verification requested: ${verification.id}\nType: ${verification.type}\nAssigned to: ${verification.assignedTo.join(', ')}\nDeadline: ${verification.deadline}`,
      data: verification
    };
  }
});

registerTool({
  name: 'verify_chain',
  description: 'Create mandatory verification chain (code-review + security-audit + adversarial-review)',
  parameters: {
    type: 'object',
    properties: {
      projectId: { type: 'string' },
      requesterId: { type: 'string' }
    },
    required: ['projectId', 'requesterId']
  },
  execute: async ({ projectId, requesterId }) => {
    const verifications = await createMandatoryVerificationChain(projectId as string, requesterId as string);
    const output = verifications.map(v => `  ${v.type}: ${v.id} (deadline: ${v.deadline})`).join('\n');
    return { success: true, output: `Created ${verifications.length} verifications:\n${output}`, data: verifications };
  }
});

registerTool({
  name: 'verify_pending',
  description: 'Show pending verifications',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    const pending = await getPendingVerifications();
    const output = pending.map(v => `  ${v.id} [${v.type}] - ${v.status} - assigned: ${v.assignedTo.length} - deadline: ${v.deadline}`).join('\n');
    return { success: true, output: `Pending verifications: ${pending.length}\n${output}` };
  }
});

registerTool({
  name: 'verify_stats',
  description: 'Show verification statistics',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    const stats = await getVerificationStats();
    const byStatus = Object.entries(stats.byStatus).map(([k, v]) => `  ${k}: ${v}`).join('\n');
    const byType = Object.entries(stats.byType).map(([k, v]) => `  ${k}: ${v}`).join('\n');

    return {
      success: true,
      output: `Verification Statistics:
  Total: ${stats.total}
  Overdue: ${stats.overdue}
  Avg Turnaround: ${stats.avgTurnaroundHours.toFixed(1)} hours

By Status:
${byStatus}

By Type:
${byType}`
    };
  }
});

// ============================================
// Memory Tools
// ============================================

registerTool({
  name: 'memory_create',
  description: 'Create a memory entry',
  parameters: {
    type: 'object',
    properties: {
      type: { type: 'string', enum: ['decision', 'meeting', 'incident', 'learning', 'reference', 'artifact', 'policy'] },
      title: { type: 'string' },
      content: { type: 'string' },
      authorId: { type: 'string' },
      tags: { type: 'array', items: { type: 'string' } },
      departmentId: { type: 'string' },
      projectId: { type: 'string' },
      accessLevel: { type: 'string', enum: ['private', 'department', 'company', 'public'] }
    },
    required: ['type', 'title', 'content', 'authorId']
  },
  execute: async ({ type, title, content, authorId, tags, departmentId, projectId, accessLevel }) => {
    const entry = await createMemoryEntry(type as any, title as string, content as string, authorId as string, {
      tags,
      departmentId: departmentId as any,
      projectId: projectId as string,
      accessLevel: accessLevel as any
    });
    return { success: true, output: `Created memory entry: ${entry.id}`, data: entry };
  }
});

registerTool({
  name: 'memory_search',
  description: 'Search company memory',
  parameters: {
    type: 'object',
    properties: {
      query: { type: 'string' },
      type: { type: 'string' },
      department: { type: 'string' },
      project: { type: 'string' },
      limit: { type: 'number', default: 20 }
    }
  },
  execute: async ({ query, type, department, project, limit = 20 }) => {
    const { entries, total } = await queryMemory({
      query: query as string || '',
      filters: {
        types: type ? [type as any] : undefined,
        departments: department ? [department as any] : undefined,
        projects: project ? [project as string] : undefined
      },
      limit,
      offset: 0,
      semanticSearch: false
    });

    const output = entries.map(e => `  [${e.type}] ${e.title} - ${e.authorId.slice(0,8)} - ${e.createdAt}\n    ${e.content.slice(0,100)}...`).join('\n');
    return { success: true, output: `Found ${total} entries:\n${output}` };
  }
});

registerTool({
  name: 'memory_recent',
  description: 'Show recent memory entries',
  parameters: {
    type: 'object',
    properties: { limit: { type: 'number', default: 20 } }
  },
  execute: async ({ limit = 20 }) => {
    const entries = await getRecentMemory(limit);
    const output = entries.map(e => `  [${e.type}] ${e.title} - ${e.authorId.slice(0,8)} - ${e.createdAt}`).join('\n');
    return { success: true, output: output || 'No recent entries' };
  }
});

registerTool({
  name: 'memory_stats',
  description: 'Show memory statistics',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    const stats = await getMemoryStats();
    const byType = Object.entries(stats.byType).map(([k, v]) => `  ${k}: ${v}`).join('\n');
    const byAccess = Object.entries(stats.byAccessLevel).map(([k, v]) => `  ${k}: ${v}`).join('\n');

    return {
      success: true,
      output: `Memory Statistics:
  Total entries: ${stats.total}
  Total size: ${stats.totalSizeKb} KB

By Type:
${byType}

By Access:
${byAccess}`
    };
  }
});

// ============================================
// HR Tools
// ============================================

registerTool({
  name: 'hr_analyze',
  description: 'Analyze workforce for skill gaps and hiring needs',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    const { skillGaps, trainingRecommendations, hiringRecommendations } = await analyzeWorkforce();

    const gaps = skillGaps.map(g => `  ${g.skill} (${g.category}) - Need ${g.requiredProficiency}, have ${g.currentMaxProficiency} - ${g.priority}`).join('\n');
    const training = trainingRecommendations.map(t => `  ${t.skill} for ${t.employeeId.slice(0,8)} - ${t.currentProficiency}→${t.targetProficiency} (${t.priority})`).join('\n');
    const hiring = hiringRecommendations.map(h => `  ${h.role} - ${h.priority}: ${h.reason}`).join('\n');

    return {
      success: true,
      output: `Workforce Analysis:

Skill Gaps (${skillGaps.length}):
${gaps || '  None'}

Training Recommendations (${trainingRecommendations.length}):
${training || '  None'}

Hiring Recommendations (${hiringRecommendations.length}):
${hiring || '  None'}`
    };
  }
});

registerTool({
  name: 'hr_discover',
  description: 'Discover candidates for a role',
  parameters: {
    type: 'object',
    properties: {
      role: { type: 'string' },
      limit: { type: 'number', default: 5 }
    },
    required: ['role']
  },
  execute: async ({ role, limit = 5 }) => {
    const candidates = await discoverCandidates(role as any, { limit });
    const output = candidates.map(c => `  ${c.name} - Score: ${c.matchScore} - ${c.email}`).join('\n');
    return { success: true, output: `Found ${candidates.length} candidates for ${role}:\n${output}` };
  }
});

registerTool({
  name: 'hr_hire',
  description: 'Hire a candidate',
  parameters: {
    type: 'object',
    properties: {
      candidateId: { type: 'string' },
      managerId: { type: 'string' }
    },
    required: ['candidateId', 'managerId']
  },
  execute: async ({ candidateId, managerId }) => {
    const result = await hireCandidate(candidateId as string, managerId as string);
    if (result) {
      return { success: true, output: `Hired: ${result.employee.name} (${result.employee.id}) as ${result.employee.title}`, data: result };
    }
    return { success: false, error: 'Hire failed' };
  }
});

registerTool({
  name: 'hr_auto_hire',
  description: 'Auto-hire for critical gaps',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    const { hired, failed } = await autoHireForGaps();
    const hiredLines = hired.map(e => `  ${e.name} (${e.role})`).join('\n');
    const failedLines = failed.map(f => `  ${f}`).join('\n');

    return {
      success: true,
      output: `Hired: ${hired.length}
${hiredLines || '  None'}

Failed: ${failed.length}
${failedLines || '  None'}`
    };
  }
});

registerTool({
  name: 'hr_stats',
  description: 'Show HR statistics',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    const stats = await getHRStats();
    const byDept = Object.entries(stats.byDepartment).filter(([,v]) => v > 0).map(([k, v]) => `  ${k}: ${v}`).join('\n');
    const byRole = Object.entries(stats.byRole).map(([k, v]) => `  ${k}: ${v}`).join('\n');

    return {
      success: true,
      output: `HR Statistics:
  Total Employees: ${stats.totalEmployees}
  Open Positions: ${stats.openPositions}
  Candidates in Pipeline: ${stats.candidatesInPipeline}
  Skill Gaps: ${stats.skillGaps}
  Training Recommendations: ${stats.trainingRecommendations}

By Department:
${byDept || '  None'}

By Role:
${byRole}`
    };
  }
});

// ============================================
// Permission Tools
// ============================================

registerTool({
  name: 'permission_check',
  description: 'Check if an employee has a permission',
  parameters: {
    type: 'object',
    properties: {
      employeeId: { type: 'string' },
      resource: { type: 'string' },
      action: { type: 'string' },
      scope: { type: 'string', enum: ['own', 'department', 'company', 'global'], default: 'own' }
    },
    required: ['employeeId', 'resource', 'action']
  },
  execute: async ({ employeeId, resource, action, scope = 'own' }) => {
    const allowed = await hasPermission(employeeId as string, resource as any, action as any, scope as any);
    return { success: true, output: `Permission: ${allowed ? 'GRANTED' : 'DENIED'}`, data: { allowed } };
  }
});

registerTool({
  name: 'permission_effective',
  description: 'Show effective permissions for an employee',
  parameters: {
    type: 'object',
    properties: { employeeId: { type: 'string' } },
    required: ['employeeId']
  },
  execute: async ({ employeeId }) => {
    const emp = await getEmployee(employeeId as string);
    if (!emp) return { success: false, error: 'Employee not found' };

    const perms = getEffectivePermissions(emp);
    const output = perms.map(p => `  ${p.resource}: ${p.actions.join(', ')} [${p.scope}]`).join('\n');

    return {
      success: true,
      output: `Effective permissions for ${emp.name} (${emp.role}):\n${output}`
    };
  }
});

// ============================================
// Audit Tools
// ============================================

registerTool({
  name: 'audit_list',
  description: 'List audit events with filters',
  parameters: {
    type: 'object',
    properties: {
      actorId: { type: 'string' },
      action: { type: 'string' },
      resourceType: { type: 'string' },
      result: { type: 'string', enum: ['success', 'failure', 'partial'] },
      limit: { type: 'number', default: 50 }
    }
  },
  execute: async ({ actorId, action, resourceType, result, limit = 50 }) => {
    const { events, total } = await getAuditEvents({
      actorId,
      action,
      resourceType,
      result: result as any,
      limit
    });

    const output = events.map(e => `  [${e.timestamp}] ${e.actorId} (${e.actorType}) - ${e.action} - ${e.resourceType}:${e.resourceId} - ${e.result}`).join('\n');
    return { success: true, output: `Audit Events (${total} total):\n${output}` };
  }
});

registerTool({
  name: 'audit_stats',
  description: 'Show audit statistics',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    const stats = await getAuditStats();
    const byActor = Object.entries(stats.byActorType).map(([k, v]) => `  ${k}: ${v}`).join('\n');
    const byResult = Object.entries(stats.byResult).map(([k, v]) => `  ${k}: ${v}`).join('\n');
    const byResource = Object.entries(stats.byResourceType)
      .sort((a,b) => b[1]-a[1])
      .slice(0,20)
      .map(([k, v]) => `  ${k}: ${v}`)
      .join('\n');

    return {
      success: true,
      output: `Audit Statistics:
  Total Events: ${stats.totalEvents}
  Recent Failures (24h): ${stats.recentFailures}

By Actor Type:
${byActor}

By Result:
${byResult}

By Resource (top 20):
${byResource}`
    };
  }
});

registerTool({
  name: 'audit_export',
  description: 'Export audit log',
  parameters: {
    type: 'object',
    properties: {
      format: { type: 'string', enum: ['json', 'csv'], default: 'json' },
      output: { type: 'string' }
    }
  },
  execute: async ({ format = 'json', output }) => {
    const data = await exportAuditLog(format as any);
    if (output) {
      await (await import('fs/promises')).writeFile(output, data);
      return { success: true, output: `Exported to ${output}` };
    }
    return { success: true, output: data };
  }
});

// ============================================
// Config Tools
// ============================================

registerTool({
  name: 'config_show',
  description: 'Show current configuration',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    const config = getConfig();
    return { success: true, output: JSON.stringify(config, null, 2) };
  }
});

registerTool({
  name: 'config_validate',
  description: 'Validate configuration',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    const { validateConfig } = await import('../lib/config/validator');
    const config = getConfig();
    const result = await validateConfig(config);
    if (result.valid) {
      return { success: true, output: 'Configuration valid ✓' };
    }
    return { success: false, error: `Configuration invalid:\n${result.errors.join('\n')}` };
  }
});

// ============================================
// System Tools
// ============================================

registerTool({
  name: 'system_init',
  description: 'Initialize DEMON GROUP',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    await initializeCodex();
    const config = getConfig();
    const employees = await getAllEmployees();
    return {
      success: true,
      output: `DEMON GROUP initialized!\nCompany: ${config.company.name}\nPlan: ${config.license.plan}\nEmployees: ${employees.length}`
    };
  }
});

registerTool({
  name: 'system_status',
  description: 'Show system status',
  parameters: { type: 'object', properties: {} },
  execute: async () => {
    const config = getConfig();
    const employees = await getAllEmployees();
    const projects = await getAllProjects();
    const { total: memTotal } = await getMemoryStats();
    const { totalEvents } = await getAuditStats();

    return {
      success: true,
      output: `DEMON GROUP Status:
  Company: ${config.company.name} (${config.company.size})
  Plan: ${config.license.plan}
  Platform: ${config.platform.name} v${config.platform.version}

Employees: ${employees.length} (${config.license.features.maxEmployees} max)
Projects: ${projects.filter(p => p.status !== 'archived').length} (${config.license.features.maxProjects} max)
Memory Entries: ${memTotal}
Audit Events: ${totalEvents}`
    };
  }
});

// ============================================
// Codex Agent Interface
// ============================================

/**
 * Get all available tools for Codex agent registration
 */
export function getCodexTools(): CodexTool[] {
  return listTools();
}

/**
 * Execute a tool by name with arguments
 */
export async function executeCodexTool(name: string, args: Record<string, unknown>): Promise<CodexToolResult> {
  await initializeCodex();

  const tool = getTool(name);
  if (!tool) {
    return { success: false, error: `Tool not found: ${name}` };
  }

  try {
    return await tool.execute(args);
  } catch (error) {
    return { success: false, error: error instanceof Error ? error.message : 'Unknown error' };
  }
}

/**
 * Get tool schemas for Codex function calling
 */
export function getCodexToolSchemas(): Record<string, unknown>[] {
  return listTools().map(tool => ({
    name: tool.name,
    description: tool.description,
    parameters: tool.parameters
  }));
}

// Export for direct usage
export { toolRegistry, registerTool, getTool, listTools, initializeCodex };