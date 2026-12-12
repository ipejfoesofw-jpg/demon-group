/**
 * DEMON GROUP - Licensing Backend Types
 * Shared types for the licensing server
 */

export type PlanTier = 'free' | 'starter' | 'pro' | 'ultra' | 'max';

export interface LicenseKey {
  key: string;
  plan: PlanTier;
  status: 'active' | 'expired' | 'revoked' | 'pending';
  issuedAt: string;
  expiresAt: string | null;
  revokedAt: string | null;
  metadata: LicenseMetadata;
}

export interface LicenseMetadata {
  customerId: string;
  customerEmail: string;
  customerName: string;
  companyName?: string;
  subscriptionId?: string;
  paymentMethod?: 'stripe' | 'paddle' | 'manual';
  notes?: string;
}

export interface DeviceActivation {
  deviceId: string;
  licenseKey: string;
  activatedAt: string;
  lastSeenAt: string;
  platform: 'claude-code' | 'codex' | 'api';
  platformVersion: string;
  os: string;
  hostname: string;
  ipAddress?: string;
  status: 'active' | 'deactivated' | 'revoked';
  deactivatedAt?: string;
}

export interface Entitlements {
  maxEmployees: number;
  maxProjects: number;
  maxDepartments: number;
  maxMemoryEntries: number;
  maxAuditRetentionDays: number;
  maxAgentUsagePerMonth: number;
  verificationTypes: VerificationType[];
  advancedFeatures: AdvancedFeature[];
  apiAccess: boolean;
  webhookAccess: boolean;
  customRoles: boolean;
  ssoEnabled: boolean;
  auditExport: boolean;
  prioritySupport: boolean;
  dedicatedSupport: boolean;
  slaUptime?: number;
  customIntegrations: boolean;
  whiteLabel: boolean;
  onPremiseDeployment: boolean;
}

export type VerificationType =
  | 'code-review'
  | 'security-audit'
  | 'adversarial-review'
  | 'architecture-review'
  | 'performance-review'
  | 'compliance-review'
  | 'performance-test'
  | 'integration-test'
  | 'acceptance-test';

export type AdvancedFeature =
  | 'hr-recruitment'
  | 'auto-hire'
  | 'github-candidate-discovery'
  | 'skill-gap-analysis'
  | 'training-recommendations'
  | 'org-chart-visualization'
  | 'project-templates'
  | 'project-isolation-modes'
  | 'memory-semantic-search'
  | 'memory-linking'
  | 'audit-realtime-streaming'
  | 'audit-compliance-reports'
  | 'permission-custom-roles'
  | 'permission-delegation'
  | 'department-budgets'
  | 'department-kpi-tracking'
  | 'multi-tenancy';

export interface LicenseValidationRequest {
  licenseKey: string;
  deviceId: string;
  platform: 'claude-code' | 'codex' | 'api';
  platformVersion: string;
  os: string;
  hostname: string;
  ipAddress?: string;
}

export interface LicenseValidationResponse {
  valid: boolean;
  license?: LicenseKey;
  entitlements?: Entitlements;
  device?: DeviceActivation;
  error?: string;
  errorCode?: LicenseErrorCode;
  retryAfter?: number;
}

export type LicenseErrorCode =
  | 'INVALID_KEY_FORMAT'
  | 'KEY_NOT_FOUND'
  | 'KEY_EXPIRED'
  | 'KEY_REVOKED'
  | 'DEVICE_LIMIT_EXCEEDED'
  | 'DEVICE_MISMATCH'
  | 'PLAN_MISMATCH'
  | 'SIGNATURE_INVALID'
  | 'RATE_LIMITED'
  | 'SERVER_ERROR';

export interface DeviceActivationRequest {
  licenseKey: string;
  deviceId: string;
  platform: 'claude-code' | 'codex' | 'api';
  platformVersion: string;
  os: string;
  hostname: string;
  ipAddress?: string;
}

export interface DeviceActivationResponse {
  success: boolean;
  device?: DeviceActivation;
  error?: string;
  errorCode?: LicenseErrorCode;
}

export interface DeviceDeactivationRequest {
  licenseKey: string;
  deviceId: string;
}

export interface DeviceDeactivationResponse {
  success: boolean;
  error?: string;
}

export interface PlanEntitlements {
  [plan: string]: Entitlements;
}

export interface SubscriptionEvent {
  id: string;
  type: 'subscription.created' | 'subscription.updated' | 'subscription.cancelled' | 'subscription.past_due' | 'payment.succeeded' | 'payment.failed';
  licenseKey: string;
  plan: PlanTier;
  customerId: string;
  timestamp: string;
  payload: Record<string, unknown>;
}

export interface WebhookPayload {
  event: SubscriptionEvent;
  signature: string;
  timestamp: string;
}

export interface LicenseBackendConfig {
  port: number;
  host: string;
  database: {
    type: 'sqlite' | 'postgres' | 'memory';
    path?: string;
    connectionString?: string;
  };
  signing: {
    algorithm: 'HS256' | 'RS256';
    secret: string;
    publicKey?: string;
    privateKey?: string;
  };
  rateLimit: {
    windowMs: number;
    maxRequests: number;
  };
  cors: {
    origin: string | string[];
    credentials: boolean;
  };
  webhooks: {
    stripe?: {
      secret: string;
      endpoint: string;
    };
    paddle?: {
      publicKey: string;
      endpoint: string;
    };
  };
}

export const PLAN_ENTITLEMENTS: PlanEntitlements = {
  free: {
    maxEmployees: 50,
    maxProjects: 5,
    maxDepartments: 10,
    maxMemoryEntries: 1000,
    maxAuditRetentionDays: 30,
    maxAgentUsagePerMonth: 10000,
    verificationTypes: ['code-review'],
    advancedFeatures: [],
    apiAccess: false,
    webhookAccess: false,
    customRoles: false,
    ssoEnabled: false,
    auditExport: false,
    prioritySupport: false,
    dedicatedSupport: false,
    customIntegrations: false,
    whiteLabel: false,
    onPremiseDeployment: false
  },
  starter: {
    maxEmployees: 10,
    maxProjects: 5,
    maxDepartments: 5,
    maxMemoryEntries: 1000,
    maxAuditRetentionDays: 30,
    maxAgentUsagePerMonth: 10000,
    verificationTypes: ['code-review', 'security-audit'],
    advancedFeatures: ['hr-recruitment', 'skill-gap-analysis', 'project-templates', 'department-kpi-tracking'],
    apiAccess: true,
    webhookAccess: false,
    customRoles: false,
    ssoEnabled: false,
    auditExport: true,
    prioritySupport: false,
    dedicatedSupport: false,
    customIntegrations: false,
    whiteLabel: false,
    onPremiseDeployment: false
  },
  pro: {
    maxEmployees: 50,
    maxProjects: 25,
    maxDepartments: 10,
    maxMemoryEntries: 10000,
    maxAuditRetentionDays: 90,
    maxAgentUsagePerMonth: 50000,
    verificationTypes: ['code-review', 'security-audit', 'adversarial-review', 'architecture-review', 'performance-test', 'integration-test', 'acceptance-test'],
    advancedFeatures: ['hr-recruitment', 'auto-hire', 'github-candidate-discovery', 'skill-gap-analysis', 'training-recommendations', 'org-chart-visualization', 'project-templates', 'project-isolation-modes', 'memory-linking', 'audit-compliance-reports', 'department-budgets', 'department-kpi-tracking'],
    apiAccess: true,
    webhookAccess: true,
    customRoles: true,
    ssoEnabled: false,
    auditExport: true,
    prioritySupport: true,
    dedicatedSupport: false,
    customIntegrations: false,
    whiteLabel: false,
    onPremiseDeployment: false
  },
  ultra: {
    maxEmployees: 200,
    maxProjects: 100,
    maxDepartments: 20,
    maxMemoryEntries: 100000,
    maxAuditRetentionDays: 365,
    maxAgentUsagePerMonth: 250000,
    verificationTypes: ['code-review', 'security-audit', 'adversarial-review', 'architecture-review', 'performance-review', 'compliance-review', 'performance-test', 'integration-test', 'acceptance-test'],
    advancedFeatures: ['hr-recruitment', 'auto-hire', 'github-candidate-discovery', 'skill-gap-analysis', 'training-recommendations', 'org-chart-visualization', 'project-templates', 'project-isolation-modes', 'memory-semantic-search', 'memory-linking', 'audit-realtime-streaming', 'audit-compliance-reports', 'permission-custom-roles', 'permission-delegation', 'department-budgets', 'department-kpi-tracking', 'multi-tenancy'],
    apiAccess: true,
    webhookAccess: true,
    customRoles: true,
    ssoEnabled: true,
    auditExport: true,
    prioritySupport: true,
    dedicatedSupport: true,
    slaUptime: 99.9,
    customIntegrations: true,
    whiteLabel: false,
    onPremiseDeployment: false
  },
  max: {
    maxEmployees: -1,
    maxProjects: -1,
    maxDepartments: -1,
    maxMemoryEntries: -1,
    maxAuditRetentionDays: -1,
    maxAgentUsagePerMonth: 1000000,
    verificationTypes: ['code-review', 'security-audit', 'adversarial-review', 'architecture-review', 'performance-review', 'compliance-review'],
    advancedFeatures: ['hr-recruitment', 'auto-hire', 'github-candidate-discovery', 'skill-gap-analysis', 'training-recommendations', 'org-chart-visualization', 'project-templates', 'project-isolation-modes', 'memory-semantic-search', 'memory-linking', 'audit-realtime-streaming', 'audit-compliance-reports', 'permission-custom-roles', 'permission-delegation', 'department-budgets', 'department-kpi-tracking', 'multi-tenancy'],
    apiAccess: true,
    webhookAccess: true,
    customRoles: true,
    ssoEnabled: true,
    auditExport: true,
    prioritySupport: true,
    dedicatedSupport: true,
    slaUptime: 99.99,
    customIntegrations: true,
    whiteLabel: true,
    onPremiseDeployment: true
  }
};

export function getEntitlementsForPlan(plan: PlanTier): Entitlements {
  const entitlements = PLAN_ENTITLEMENTS[plan] ?? PLAN_ENTITLEMENTS['free'];
  if (!entitlements) throw new Error('No entitlements configured for any plan');
  return entitlements;
}

export function validateLicenseKeyFormat(key: string): boolean {
  return /^dg_[a-zA-Z0-9]{32}$/.test(key);
}

export function generateLicenseKey(): string {
  const chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
  let result = 'dg_';
  for (let i = 0; i < 32; i++) {
    result += chars.charAt(Math.floor(Math.random() * chars.length));
  }
  return result;
}
