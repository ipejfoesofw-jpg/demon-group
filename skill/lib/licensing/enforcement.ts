/**
 * DEMON GROUP - Feature Enforcement
 *
 * Centralized enforcement of plan limits and feature availability
 * across all subsystems (employees, projects, departments, etc.).
 */

import { getConfig, getEffectiveFeatures, getPlanLimit } from '../config/loader.js';
import type { PlanTier, LicenseFeatures, EmployeeRole, DepartmentName, ProjectStatus, VerificationType, AdvancedFeature } from '../types/index.js';
import { PLAN_ENTITLEMENTS, type Entitlements } from './types.js';

// Re-export for convenience
export type { PlanTier, LicenseFeatures, VerificationType, AdvancedFeature } from '../types/index.js';
export type { Entitlements } from './types.js';
export { PLAN_ENTITLEMENTS } from './types.js';

/**
 * Check if current plan has a specific advanced feature
 */
export function hasAdvancedFeature(feature: AdvancedFeature): boolean {
  const config = getConfig();
  const entitlements = PLAN_ENTITLEMENTS[config.license.plan];
  return entitlements?.advancedFeatures.includes(feature) ?? false;
}

/**
 * Check if current plan supports a verification type
 */
export function hasVerificationType(type: VerificationType): boolean {
  const config = getConfig();
  const entitlements = PLAN_ENTITLEMENTS[config.license.plan];
  return entitlements?.verificationTypes.includes(type) ?? false;
}

/**
 * Check if current plan has API access
 */
export function hasApiAccess(): boolean {
  const config = getConfig();
  const entitlements = PLAN_ENTITLEMENTS[config.license.plan];
  return entitlements?.apiAccess ?? false;
}

/**
 * Check if current plan has webhook access
 */
export function hasWebhookAccess(): boolean {
  const config = getConfig();
  const entitlements = PLAN_ENTITLEMENTS[config.license.plan];
  return entitlements?.webhookAccess ?? false;
}

/**
 * Check if current plan supports custom roles
 */
export function hasCustomRoles(): boolean {
  const config = getConfig();
  const entitlements = PLAN_ENTITLEMENTS[config.license.plan];
  return entitlements?.customRoles ?? false;
}

/**
 * Check if current plan supports SSO
 */
export function hasSso(): boolean {
  const config = getConfig();
  const entitlements = PLAN_ENTITLEMENTS[config.license.plan];
  return entitlements?.ssoEnabled ?? false;
}

/**
 * Check if current plan supports white label
 */
export function hasWhiteLabel(): boolean {
  const config = getConfig();
  const entitlements = PLAN_ENTITLEMENTS[config.license.plan];
  return entitlements?.whiteLabel ?? false;
}

/**
 * Check if current plan supports on-premise deployment
 */
export function hasOnPremise(): boolean {
  const config = getConfig();
  const entitlements = PLAN_ENTITLEMENTS[config.license.plan];
  return entitlements?.onPremiseDeployment ?? false;
}

/**
 * Check if current plan has priority support
 */
export function hasPrioritySupport(): boolean {
  const config = getConfig();
  const entitlements = PLAN_ENTITLEMENTS[config.license.plan];
  return entitlements?.prioritySupport ?? false;
}

/**
 * Check if current plan has dedicated support
 */
export function hasDedicatedSupport(): boolean {
  const config = getConfig();
  const entitlements = PLAN_ENTITLEMENTS[config.license.plan];
  return entitlements?.dedicatedSupport ?? false;
}

/**
 * Check if current plan supports custom integrations
 */
export function hasCustomIntegrations(): boolean {
  const config = getConfig();
  const entitlements = PLAN_ENTITLEMENTS[config.license.plan];
  return entitlements?.customIntegrations ?? false;
}

/**
 * Get maximum employees for current plan
 */
export function getMaxEmployees(): number {
  return getPlanLimit(getConfig(), 'maxEmployees');
}

/**
 * Get maximum projects for current plan
 */
export function getMaxProjects(): number {
  return getPlanLimit(getConfig(), 'maxProjects');
}

/**
 * Get maximum departments for current plan
 */
export function getMaxDepartments(): number {
  return getPlanLimit(getConfig(), 'maxDepartments');
}

/**
 * Get maximum memory entries for current plan
 */
export function getMaxMemoryEntries(): number {
  const config = getConfig();
  const entitlements = PLAN_ENTITLEMENTS[config.license.plan];
  return entitlements?.maxMemoryEntries ?? 0;
}

/**
 * Get maximum audit retention days for current plan
 */
export function getMaxAuditRetentionDays(): number {
  const config = getConfig();
  const entitlements = PLAN_ENTITLEMENTS[config.license.plan];
  return entitlements?.maxAuditRetentionDays ?? 0;
}

/**
 * Get current plan tier
 */
export function getCurrentPlan(): PlanTier {
  return getConfig().license.plan;
}

/**
 * Get full entitlements for current plan
 */
export function getCurrentEntitlements(): Entitlements {
  const config = getConfig();
  const entitlements = PLAN_ENTITLEMENTS[config.license.plan];
  if (!entitlements) {
    throw new Error(`No entitlements found for plan: ${config.license.plan}`);
  }
  return entitlements;
}

/**
 * Check if current plan is free tier
 */
export function isFreePlan(): boolean {
  return getCurrentPlan() === 'free';
}

/**
 * Check if current plan is at least a certain tier
 */
export function isAtLeastPlan(minPlan: PlanTier): boolean {
  const planOrder: PlanTier[] = ['free', 'starter', 'pro', 'ultra', 'max'];
  const currentIndex = planOrder.indexOf(getCurrentPlan());
  const minIndex = planOrder.indexOf(minPlan);
  return currentIndex >= minIndex;
}

/**
 * Enforce employee limit - throws if limit would be exceeded
 */
export function enforceEmployeeLimit(currentCount: number, adding: number = 1): void {
  const limit = getMaxEmployees();
  if (limit >= 0 && currentCount + adding > limit) {
    throw new Error(
      `Employee limit exceeded: ${currentCount + adding}/${limit} (plan: ${getCurrentPlan()})`
    );
  }
}

/**
 * Enforce project limit - throws if limit would be exceeded
 */
export function enforceProjectLimit(currentCount: number, adding: number = 1): void {
  const limit = getMaxProjects();
  if (limit >= 0 && currentCount + adding > limit) {
    throw new Error(
      `Project limit exceeded: ${currentCount + adding}/${limit} (plan: ${getCurrentPlan()})`
    );
  }
}

/**
 * Enforce department limit - throws if limit would be exceeded
 */
export function enforceDepartmentLimit(currentCount: number, adding: number = 1): void {
  const limit = getMaxDepartments();
  if (limit >= 0 && currentCount + adding > limit) {
    throw new Error(
      `Department limit exceeded: ${currentCount + adding}/${limit} (plan: ${getCurrentPlan()})`
    );
  }
}

/**
 * Enforce memory entry limit - throws if limit would be exceeded
 */
export function enforceMemoryLimit(currentCount: number, adding: number = 1): void {
  const limit = getMaxMemoryEntries();
  if (limit >= 0 && currentCount + adding > limit) {
    throw new Error(
      `Memory entry limit exceeded: ${currentCount + adding}/${limit} (plan: ${getCurrentPlan()})`
    );
  }
}

/**
 * Require a specific feature - throws if not available
 */
export function requireFeature(feature: AdvancedFeature, context: string): void {
  if (!hasAdvancedFeature(feature)) {
    throw new Error(
      `Feature '${feature}' required for ${context} but not available in ${getCurrentPlan()} plan`
    );
  }
}

/**
 * Require a verification type - throws if not available
 */
export function requireVerificationType(type: VerificationType, context: string): void {
  if (!hasVerificationType(type)) {
    throw new Error(
      `Verification type '${type}' required for ${context} but not available in ${getCurrentPlan()} plan`
    );
  }
}

/**
 * Require API access - throws if not available
 */
export function requireApiAccess(context: string): void {
  if (!hasApiAccess()) {
    throw new Error(
      `API access required for ${context} but not available in ${getCurrentPlan()} plan`
    );
  }
}

/**
 * Require webhook access - throws if not available
 */
export function requireWebhookAccess(context: string): void {
  if (!hasWebhookAccess()) {
    throw new Error(
      `Webhook access required for ${context} but not available in ${getCurrentPlan()} plan`
    );
  }
}

/**
 * Require custom roles - throws if not available
 */
export function requireCustomRoles(context: string): void {
  if (!hasCustomRoles()) {
    throw new Error(
      `Custom roles required for ${context} but not available in ${getCurrentPlan()} plan`
    );
  }
}

/**
 * Check if HR features are available
 */
export function isHrEnabled(): boolean {
  return hasAdvancedFeature('hr-recruitment');
}

/**
 * Check if auto-hire is available
 */
export function isAutoHireEnabled(): boolean {
  return hasAdvancedFeature('auto-hire');
}

/**
 * Check if GitHub candidate discovery is available
 */
export function isGitHubDiscoveryEnabled(): boolean {
  return hasAdvancedFeature('github-candidate-discovery');
}

/**
 * Check if skill gap analysis is available
 */
export function isSkillGapAnalysisEnabled(): boolean {
  return hasAdvancedFeature('skill-gap-analysis');
}

/**
 * Check if training recommendations are available
 */
export function isTrainingRecommendationsEnabled(): boolean {
  return hasAdvancedFeature('training-recommendations');
}

/**
 * Check if org chart visualization is available
 */
export function isOrgChartEnabled(): boolean {
  return hasAdvancedFeature('org-chart-visualization');
}

/**
 * Check if project templates are available
 */
export function areProjectTemplatesEnabled(): boolean {
  return hasAdvancedFeature('project-templates');
}

/**
 * Check if project isolation modes are available
 */
export function isProjectIsolationEnabled(): boolean {
  return hasAdvancedFeature('project-isolation-modes');
}

/**
 * Check if memory semantic search is available
 */
export function isSemanticSearchEnabled(): boolean {
  return hasAdvancedFeature('memory-semantic-search');
}

/**
 * Check if memory linking is available
 */
export function isMemoryLinkingEnabled(): boolean {
  return hasAdvancedFeature('memory-linking');
}

/**
 * Check if audit real-time streaming is available
 */
export function isAuditStreamingEnabled(): boolean {
  return hasAdvancedFeature('audit-realtime-streaming');
}

/**
 * Check if audit compliance reports are available
 */
export function isAuditComplianceEnabled(): boolean {
  return hasAdvancedFeature('audit-compliance-reports');
}

/**
 * Check if permission delegation is available
 */
export function isPermissionDelegationEnabled(): boolean {
  return hasAdvancedFeature('permission-delegation');
}

/**
 * Check if department budgets are available
 */
export function isDepartmentBudgetsEnabled(): boolean {
  return hasAdvancedFeature('department-budgets');
}

/**
 * Check if department KPI tracking is available
 */
export function isDepartmentKpiEnabled(): boolean {
  return hasAdvancedFeature('department-kpi-tracking');
}

/**
 * Check if multi-tenancy is available
 */
export function isMultiTenancyEnabled(): boolean {
  return hasAdvancedFeature('multi-tenancy');
}

/**
 * Get a summary of current plan limits
 */
export function getPlanSummary(): {
  plan: PlanTier;
  limits: {
    employees: number;
    projects: number;
    departments: number;
    memoryEntries: number;
    auditRetentionDays: number;
  };
  features: {
    hr: boolean;
    autoHire: boolean;
    githubDiscovery: boolean;
    apiAccess: boolean;
    webhookAccess: boolean;
    customRoles: boolean;
    sso: boolean;
    verificationTypes: VerificationType[];
    advancedFeatures: AdvancedFeature[];
  };
} {
  const entitlements = getCurrentEntitlements();
  return {
    plan: getCurrentPlan(),
    limits: {
      employees: entitlements.maxEmployees,
      projects: entitlements.maxProjects,
      departments: entitlements.maxDepartments,
      memoryEntries: entitlements.maxMemoryEntries,
      auditRetentionDays: entitlements.maxAuditRetentionDays
    },
    features: {
      hr: isHrEnabled(),
      autoHire: isAutoHireEnabled(),
      githubDiscovery: isGitHubDiscoveryEnabled(),
      apiAccess: hasApiAccess(),
      webhookAccess: hasWebhookAccess(),
      customRoles: hasCustomRoles(),
      sso: hasSso(),
      verificationTypes: entitlements.verificationTypes,
      advancedFeatures: entitlements.advancedFeatures
    }
  };
}

/**
 * Get upgrade message for a feature
 */
export function getUpgradeMessage(feature: string): string {
  const plan = getCurrentPlan();
  const planOrder: PlanTier[] = ['free', 'starter', 'pro', 'ultra', 'max'];

  // Find the minimum plan that has this feature
  for (const testPlan of planOrder) {
    const entitlements = PLAN_ENTITLEMENTS[testPlan];
    if (!entitlements) continue;
    if (entitlements.advancedFeatures.includes(feature as AdvancedFeature) ||
        entitlements.verificationTypes.includes(feature as VerificationType) ||
        (feature === 'apiAccess' && entitlements.apiAccess) ||
        (feature === 'webhookAccess' && entitlements.webhookAccess) ||
        (feature === 'customRoles' && entitlements.customRoles) ||
        (feature === 'sso' && entitlements.ssoEnabled)) {
      if (planOrder.indexOf(testPlan) > planOrder.indexOf(plan)) {
        return `This feature requires ${testPlan} plan or higher. Current: ${plan}`;
      }
      break;
    }
  }

  return `Feature not available in current plan: ${plan}`;
}