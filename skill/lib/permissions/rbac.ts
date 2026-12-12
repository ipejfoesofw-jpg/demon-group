/**
 * DEMON GROUP - Permissions & RBAC System
 *
 * Role-based access control with hierarchical roles, resource scoping,
 * and audit logging. Enforces permissions at every operation.
 */

import { v4 as uuidv4 } from 'uuid';
import type {
  Permission,
  Role,
  PermissionAction,
  PermissionResource,
  Employee,
  EmployeeRole
} from '../types/index.js';
import { getConfig } from '../config/loader.js';
import { getEmployee } from '../employee/registry.js';
import { logAuditEvent } from '../audit/logger.js';
import { hasCustomRoles, isPermissionDelegationEnabled } from '../licensing/enforcement.js';

const BUILTIN_ROLES: Role[] = [
  {
    id: 'system-admin',
    name: 'System Administrator',
    description: 'Full system access including license and configuration',
    permissions: [
      { resource: 'license', actions: ['read', 'write', 'admin'], scope: 'global' },
      { resource: 'config', actions: ['read', 'configure'], scope: 'global' },
      { resource: 'audit', actions: ['read'], scope: 'global' },
      { resource: 'employee', actions: ['read', 'write', 'hire', 'fire'], scope: 'global' },
      { resource: 'department', actions: ['read', 'write', 'admin'], scope: 'global' },
      { resource: 'project', actions: ['read', 'write', 'admin'], scope: 'global' },
      { resource: 'verification', actions: ['read', 'verify', 'admin'], scope: 'global' },
      { resource: 'billing', actions: ['read', 'budget', 'admin'], scope: 'global' },
      { resource: 'memory', actions: ['read', 'write', 'admin'], scope: 'global' },
      { resource: 'integration', actions: ['read', 'write', 'admin'], scope: 'global' }
    ]
  },
  {
    id: 'ceo',
    name: 'Chief Executive Officer',
    description: 'Company-wide leadership and decision making',
    permissions: [
      { resource: 'employee', actions: ['read', 'write', 'hire', 'fire'], scope: 'global' },
      { resource: 'department', actions: ['read', 'write', 'admin'], scope: 'global' },
      { resource: 'project', actions: ['read', 'write', 'admin'], scope: 'global' },
      { resource: 'verification', actions: ['read', 'verify'], scope: 'global' },
      { resource: 'license', actions: ['read', 'admin'], scope: 'global' },
      { resource: 'billing', actions: ['read', 'budget'], scope: 'global' },
      { resource: 'config', actions: ['read', 'configure'], scope: 'global' },
      { resource: 'audit', actions: ['read'], scope: 'global' },
      { resource: 'memory', actions: ['read', 'write'], scope: 'company' },
      { resource: 'integration', actions: ['read', 'write'], scope: 'company' }
    ]
  },
  {
    id: 'coo',
    name: 'Chief Operating Officer',
    description: 'Operational leadership across all departments',
    permissions: [
      { resource: 'employee', actions: ['read', 'write'], scope: 'company' },
      { resource: 'department', actions: ['read', 'write'], scope: 'company' },
      { resource: 'project', actions: ['read', 'write', 'admin'], scope: 'company' },
      { resource: 'config', actions: ['read', 'configure'], scope: 'company' },
      { resource: 'memory', actions: ['read', 'write'], scope: 'company' },
      { resource: 'integration', actions: ['read', 'write'], scope: 'company' }
    ]
  },
  {
    id: 'cto',
    name: 'Chief Technology Officer',
    description: 'Technical leadership and engineering oversight',
    permissions: [
      { resource: 'employee', actions: ['read', 'write', 'hire'], scope: 'department' },
      { resource: 'project', actions: ['read', 'write', 'admin'], scope: 'department' },
      { resource: 'verification', actions: ['read', 'verify', 'admin'], scope: 'global' },
      { resource: 'config', actions: ['read', 'configure'], scope: 'department' },
      { resource: 'memory', actions: ['read', 'write'], scope: 'department' },
      { resource: 'integration', actions: ['read', 'write'], scope: 'department' }
    ]
  },
  {
    id: 'vp-engineering',
    name: 'VP of Engineering',
    description: 'Engineering department leadership',
    permissions: [
      { resource: 'employee', actions: ['read', 'write', 'hire'], scope: 'department' },
      { resource: 'project', actions: ['read', 'write', 'admin'], scope: 'department' },
      { resource: 'verification', actions: ['read', 'verify'], scope: 'department' },
      { resource: 'memory', actions: ['read', 'write'], scope: 'department' }
    ]
  },
  {
    id: 'hr-director',
    name: 'HR Director',
    description: 'Human resources leadership',
    permissions: [
      { resource: 'employee', actions: ['read', 'write', 'hire', 'fire'], scope: 'global' },
      { resource: 'project', actions: ['read'], scope: 'company' },
      { resource: 'memory', actions: ['read', 'write'], scope: 'company' }
    ]
  },
  {
    id: 'verification-lead',
    name: 'Verification Lead',
    description: 'Quality assurance and verification leadership',
    permissions: [
      { resource: 'verification', actions: ['read', 'write', 'verify', 'admin'], scope: 'global' },
      { resource: 'project', actions: ['read'], scope: 'global' },
      { resource: 'employee', actions: ['read'], scope: 'company' },
      { resource: 'memory', actions: ['read', 'write'], scope: 'company' }
    ]
  },
  {
    id: 'project-manager',
    name: 'Project Manager',
    description: 'Project delivery and coordination',
    permissions: [
      { resource: 'project', actions: ['read', 'write', 'admin'], scope: 'own' },
      { resource: 'employee', actions: ['read'], scope: 'department' },
      { resource: 'memory', actions: ['read', 'write'], scope: 'own' }
    ]
  },
  {
    id: 'department-head',
    name: 'Department Head',
    description: 'Department leadership (generic)',
    permissions: [
      { resource: 'employee', actions: ['read', 'write'], scope: 'department' },
      { resource: 'project', actions: ['read', 'write'], scope: 'department' },
      { resource: 'memory', actions: ['read', 'write'], scope: 'department' }
    ]
  },
  {
    id: 'senior-engineer',
    name: 'Senior Engineer',
    description: 'Senior individual contributor',
    permissions: [
      { resource: 'project', actions: ['read', 'write'], scope: 'own' },
      { resource: 'employee', actions: ['read'], scope: 'own' },
      { resource: 'verification', actions: ['read'], scope: 'own' },
      { resource: 'memory', actions: ['read', 'write'], scope: 'own' }
    ]
  },
  {
    id: 'engineer',
    name: 'Engineer',
    description: 'Individual contributor',
    permissions: [
      { resource: 'project', actions: ['read', 'write'], scope: 'own' },
      { resource: 'employee', actions: ['read'], scope: 'own' },
      { resource: 'memory', actions: ['read', 'write'], scope: 'own' }
    ]
  },
  {
    id: 'viewer',
    name: 'Viewer',
    description: 'Read-only access',
    permissions: [
      { resource: 'project', actions: ['read'], scope: 'own' },
      { resource: 'employee', actions: ['read'], scope: 'own' },
      { resource: 'memory', actions: ['read'], scope: 'own' }
    ]
  }
];

const ROLE_BY_EMPLOYEE_ROLE: Record<EmployeeRole, string> = {
  'ceo': 'ceo',
  'coo': 'coo',
  'cto': 'cto',
  'cfo': 'ceo',
  'vp-engineering': 'vp-engineering',
  'vp-product': 'vp-engineering',
  'vp-marketing': 'department-head',
  'vp-sales': 'department-head',
  'vp-operations': 'department-head',
  'engineering-manager': 'department-head',
  'product-manager': 'department-head',
  'marketing-manager': 'department-head',
  'sales-manager': 'department-head',
  'operations-manager': 'department-head',
  'senior-engineer': 'senior-engineer',
  'engineer': 'engineer',
  'junior-engineer': 'engineer',
  'senior-designer': 'senior-engineer',
  'designer': 'engineer',
  'junior-designer': 'engineer',
  'senior-marketer': 'department-head',
  'marketer': 'engineer',
  'junior-marketer': 'engineer',
  'senior-sales': 'department-head',
  'sales-rep': 'engineer',
  'junior-sales': 'engineer',
  'hr-director': 'hr-director',
  'hr-manager': 'department-head',
  'recruiter': 'engineer',
  'finance-director': 'department-head',
  'accountant': 'engineer',
  'analyst': 'engineer',
  'legal-counsel': 'department-head',
  'compliance-officer': 'engineer',
  'security-officer': 'department-head',
  'security-analyst': 'engineer',
  'verification-lead': 'verification-lead',
  'verification-engineer': 'senior-engineer',
  'project-manager': 'project-manager',
  'scrum-master': 'project-manager',
  'intern': 'viewer'
};

let customRoles: Map<string, Role> = new Map();
let initialized = false;

function getBuiltinRole(roleId: string): Role | undefined {
  return BUILTIN_ROLES.find(r => r.id === roleId);
}

function getRoleForEmployeeRole(employeeRole: EmployeeRole): Role {
  const roleId = ROLE_BY_EMPLOYEE_ROLE[employeeRole] || 'viewer';
  return getBuiltinRole(roleId) || BUILTIN_ROLES.find(r => r.id === 'viewer')!;
}

function getAllPermissionsForEmployee(employee: Employee): Permission[] {
  const permissions: Permission[] = [];

  // Employee's explicit permissions (highest priority)
  permissions.push(...employee.permissions);

  // Role-based permissions
  const role = getRoleForEmployeeRole(employee.role);
  permissions.push(...role.permissions);

  // Department head bonus if employee is department head
  if (employee.directReports.length > 0) {
    const deptHeadRole = getBuiltinRole('department-head');
    if (deptHeadRole) {
      permissions.push(...deptHeadRole.permissions);
    }
  }

  return permissions;
}

function permissionMatches(
  required: { resource: PermissionResource; action: PermissionAction; scope: string },
  granted: Permission
): boolean {
  if (granted.resource !== required.resource) return false;
  if (!granted.actions.includes(required.action)) return false;

  // Check scope hierarchy: global > company > department > own
  const scopeHierarchy = { global: 4, company: 3, department: 2, own: 1 };
  const grantedLevel = scopeHierarchy[granted.scope as keyof typeof scopeHierarchy] || 0;
  const requiredLevel = scopeHierarchy[required.scope as keyof typeof scopeHierarchy] || 0;

  return grantedLevel >= requiredLevel;
}

function checkConditions(conditions: Record<string, unknown> | undefined, context: Record<string, unknown>): boolean {
  if (!conditions) return true;

  for (const [key, value] of Object.entries(conditions)) {
    if (context[key] !== value) return false;
  }
  return true;
}

export function hasPermission(
  employee: Employee,
  resource: PermissionResource,
  action: PermissionAction,
  scope: 'own' | 'department' | 'company' | 'global' = 'own',
  context: Record<string, unknown> = {}
): boolean {
  const config = getConfig();

  if (!config.permissions.enforceRbac) return true;

  const permissions = getAllPermissionsForEmployee(employee);

  return permissions.some(p =>
    permissionMatches({ resource, action, scope }, p) &&
    checkConditions(p.conditions, context)
  );
}

export async function checkPermission(
  employeeId: string,
  resource: PermissionResource,
  action: PermissionAction,
  scope: 'own' | 'department' | 'company' | 'global' = 'own',
  context: Record<string, unknown> = {}
): Promise<boolean> {
  const employee = await getEmployee(employeeId);
  if (!employee) return false;

  return hasPermission(employee, resource, action, scope, context);
}

export function requirePermission(
  employee: Employee,
  resource: PermissionResource,
  action: PermissionAction,
  scope: 'own' | 'department' | 'company' | 'global' = 'own',
  context: Record<string, unknown> = {}
): void {
  if (!hasPermission(employee, resource, action, scope, context)) {
    throw new Error(
      `Permission denied: ${employee.name} (${employee.role}) ` +
      `cannot ${action} ${resource} with scope ${scope}`
    );
  }
}

export async function requirePermissionAsync(
  employeeId: string,
  resource: PermissionResource,
  action: PermissionAction,
  scope: 'own' | 'department' | 'company' | 'global' = 'own',
  context: Record<string, unknown> = {}
): Promise<void> {
  const employee = await getEmployee(employeeId);
  if (!employee) {
    throw new Error(`Employee not found: ${employeeId}`);
  }
  requirePermission(employee, resource, action, scope, context);
}

export function getEffectivePermissions(employee: Employee): Permission[] {
  return getAllPermissionsForEmployee(employee);
}

export function getEmployeeRoleId(employeeRole: EmployeeRole): string {
  return ROLE_BY_EMPLOYEE_ROLE[employeeRole] || 'viewer';
}

export async function createCustomRole(role: Omit<Role, 'id'>): Promise<Role> {
  if (!hasCustomRoles()) {
    throw new Error('Custom roles require Pro plan or higher');
  }
  const newRole: Role = {
    ...role,
    id: uuidv4()
  };
  customRoles.set(newRole.id, newRole);
  return newRole;
}

export function getCustomRole(id: string): Role | undefined {
  return customRoles.get(id);
}

export function getAllRoles(): Role[] {
  return [...BUILTIN_ROLES, ...customRoles.values()];
}

export function getRole(id: string): Role | undefined {
  return getBuiltinRole(id) || customRoles.get(id);
}

export async function assignRoleToEmployee(employeeId: string, roleId: string): Promise<void> {
  const employee = await getEmployee(employeeId);
  if (!employee) throw new Error(`Employee not found: ${employeeId}`);

  const role = getRole(roleId);
  if (!role) throw new Error(`Role not found: ${roleId}`);

  // Add role permissions to employee's explicit permissions
  const existingPerms = employee.permissions.map(p => `${p.resource}:${p.actions.join(',')}:${p.scope}`);
  for (const perm of role.permissions) {
    const key = `${perm.resource}:${perm.actions.join(',')}:${perm.scope}`;
    if (!existingPerms.includes(key)) {
      employee.permissions.push(perm);
    }
  }

  await (await import('../employee/registry.js')).updateEmployee(employeeId, { permissions: employee.permissions });

  await logAuditEvent({
    actorId: 'system',
    actorType: 'system',
    action: 'permission.role.assigned',
    resourceType: 'employee',
    resourceId: employeeId,
    details: { roleId, roleName: role.name },
    result: 'success'
  });
}

export async function revokeRoleFromEmployee(employeeId: string, roleId: string): Promise<void> {
  const employee = await getEmployee(employeeId);
  if (!employee) throw new Error(`Employee not found: ${employeeId}`);

  const role = getRole(roleId);
  if (!role) throw new Error(`Role not found: ${roleId}`);

  // Remove role permissions from employee's explicit permissions
  employee.permissions = employee.permissions.filter(p => {
    const rolePerm = role.permissions.find(rp =>
      rp.resource === p.resource &&
      rp.scope === p.scope &&
      rp.actions.every(a => p.actions.includes(a))
    );
    return !rolePerm;
  });

  await (await import('../employee/registry.js')).updateEmployee(employeeId, { permissions: employee.permissions });

  await logAuditEvent({
    actorId: 'system',
    actorType: 'system',
    action: 'permission.role.revoked',
    resourceType: 'employee',
    resourceId: employeeId,
    details: { roleId, roleName: role.name },
    result: 'success'
  });
}

export async function grantPermission(
  employeeId: string,
  permission: Permission
): Promise<void> {
  const employee = await getEmployee(employeeId);
  if (!employee) throw new Error(`Employee not found: ${employeeId}`);

  // Check if already has this permission
  const exists = employee.permissions.some(p =>
    p.resource === permission.resource &&
    p.scope === permission.scope &&
    permission.actions.every(a => p.actions.includes(a))
  );

  if (!exists) {
    employee.permissions.push(permission);
    await (await import('../employee/registry.js')).updateEmployee(employeeId, { permissions: employee.permissions });
  }

  await logAuditEvent({
    actorId: 'system',
    actorType: 'system',
    action: 'permission.granted',
    resourceType: 'employee',
    resourceId: employeeId,
    details: { resource: permission.resource, actions: permission.actions, scope: permission.scope },
    result: 'success'
  });
}

export async function revokePermission(
  employeeId: string,
  resource: PermissionResource,
  action: PermissionAction,
  scope: 'own' | 'department' | 'company' | 'global'
): Promise<void> {
  const employee = await getEmployee(employeeId);
  if (!employee) throw new Error(`Employee not found: ${employeeId}`);

  employee.permissions = employee.permissions.filter(p =>
    !(p.resource === resource && p.scope === scope && p.actions.includes(action))
  );

  await (await import('../employee/registry.js')).updateEmployee(employeeId, { permissions: employee.permissions });

  await logAuditEvent({
    actorId: 'system',
    actorType: 'system',
    action: 'permission.revoked',
    resourceType: 'employee',
    resourceId: employeeId,
    details: { resource, action, scope },
    result: 'success'
  });
}