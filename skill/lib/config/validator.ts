/**
 * DEMON GROUP - Configuration Validator
 *
 * Validates configuration against JSON Schema.
 * Uses AJV for fast, standards-compliant validation.
 */

import Ajv from 'ajv';
import type { JSONSchemaType, ValidateFunction, ErrorObject } from 'ajv';
import addFormats from 'ajv-formats';
import * as fs from 'fs/promises';
import * as path from 'path';
import type { DemonGroupConfig, PlanTier, LicenseFeatures } from '../types/index.js';

const ajv = new (Ajv as any)({
  allErrors: true,
  strict: true,
  allowUnionTypes: true,
  coerceTypes: 'array',
  verbose: true
});
(addFormats as any)(ajv);

// Cache compiled validators
const validatorCache = new Map<string, ValidateFunction<DemonGroupConfig>>();

/**
 * Load and compile JSON schema
 */
async function loadSchema(schemaPath: string): Promise<JSONSchemaType<DemonGroupConfig>> {
  const absolutePath = path.isAbsolute(schemaPath)
    ? schemaPath
    : path.resolve(process.cwd(), schemaPath);

  const content = await fs.readFile(absolutePath, 'utf-8');
  return JSON.parse(content);
}

/**
 * Get or compile validator for schema
 */
async function getValidator(schemaPath: string): Promise<ValidateFunction<DemonGroupConfig>> {
  if (!validatorCache.has(schemaPath)) {
    const schema = await loadSchema(schemaPath);
    const validate = ajv.compile(schema) as ValidateFunction<DemonGroupConfig>;
    validatorCache.set(schemaPath, validate);
  }
  return validatorCache.get(schemaPath)!;
}

/**
 * Format AJV errors into readable messages
 */
function formatErrors(errors: ErrorObject[] | null | undefined): string[] {
  if (!errors || errors.length === 0) return [];

  return errors.map(err => {
    const path = err.instancePath || err.schemaPath || 'root';
    const message = err.message || 'validation failed';
    const params = Object.entries(err.params || {})
      .map(([k, v]) => `${k}=${JSON.stringify(v)}`)
      .join(', ');
    return `${path}: ${message}${params ? ` (${params})` : ''}`;
  });
}

/**
 * Validate configuration against schema
 */
export async function validateConfig(
  config: unknown,
  schemaPath?: string
): Promise<{ valid: boolean; errors: string[] }> {
  const schemaFile = schemaPath || path.resolve(
    __dirname,
    '..',
    '..',
    'config',
    'schema.json'
  );

  const validate = await getValidator(schemaFile);
  const valid = validate(config);

  return {
    valid: valid ?? false,
    errors: formatErrors(validate.errors)
  };
}

/**
 * Validate license key format
 */
export function validateLicenseKey(key: string): boolean {
  return /^dg_[a-zA-Z0-9]{32}$/.test(key);
}

/**
 * Validate device ID format (UUID v4)
 */
export function validateDeviceId(deviceId: string): boolean {
  return /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(deviceId);
}

/**
 * Validate plan tier
 */
export function validatePlanTier(plan: string): plan is PlanTier {
  return ['starter', 'pro', 'ultra', 'max', 'free'].includes(plan);
}

/**
 * Validate license features against plan defaults
 */
export function validateLicenseFeatures(
  features: LicenseFeatures,
  plan: PlanTier,
  planDefaults: Record<PlanTier, LicenseFeatures>
): { valid: boolean; errors: string[] } {
  const defaults = planDefaults[plan];
  const errors: string[] = [];

  if (features.maxEmployees > defaults.maxEmployees) {
    errors.push(`maxEmployees (${features.maxEmployees}) exceeds plan limit (${defaults.maxEmployees})`);
  }
  if (features.maxDepartments > defaults.maxDepartments) {
    errors.push(`maxDepartments (${features.maxDepartments}) exceeds plan limit (${defaults.maxDepartments})`);
  }
  if (features.maxProjects > defaults.maxProjects) {
    errors.push(`maxProjects (${features.maxProjects}) exceeds plan limit (${defaults.maxProjects})`);
  }
  if (features.maxAgentUsagePerMonth > defaults.maxAgentUsagePerMonth) {
    errors.push(`maxAgentUsagePerMonth (${features.maxAgentUsagePerMonth}) exceeds plan limit (${defaults.maxAgentUsagePerMonth})`);
  }
  if (features.hrEnabled && !defaults.hrEnabled) {
    errors.push('hrEnabled not available in this plan');
  }
  if (features.verificationEnabled && !defaults.verificationEnabled) {
    errors.push('verificationEnabled not available in this plan');
  }
  if (features.apiAccess && !defaults.apiAccess) {
    errors.push('apiAccess not available in this plan');
  }

  const unknownIntegrations = features.integrations.filter(
    i => !defaults.integrations.includes(i) && i !== 'custom'
  );
  if (unknownIntegrations.length > 0) {
    errors.push(`Unknown integrations: ${unknownIntegrations.join(', ')}`);
  }

  return { valid: errors.length === 0, errors };
}

/**
 * Validate complete license object
 */
export function validateLicense(
  license: unknown,
  planDefaults: Record<PlanTier, LicenseFeatures>
): { valid: boolean; errors: string[] } {
  const errors: string[] = [];

  if (!license || typeof license !== 'object') {
    return { valid: false, errors: ['License must be an object'] };
  }

  const lic = license as Record<string, unknown>;

  if (typeof lic.key !== 'string' || !validateLicenseKey(lic.key)) {
    errors.push('Invalid license key format (expected: dg_[a-zA-Z0-9]{32})');
  }

  if (typeof lic.plan !== 'string' || !validatePlanTier(lic.plan)) {
    errors.push('Invalid plan tier (must be: starter, pro, ultra, max, or free)');
  }

  if (typeof lic.deviceId !== 'string' || !validateDeviceId(lic.deviceId)) {
    errors.push('Invalid deviceId (must be UUID v4)');
  }

  if (typeof lic.expiresAt !== 'string' || isNaN(Date.parse(lic.expiresAt))) {
    errors.push('Invalid expiresAt (must be ISO 8601 date)');
  } else if (new Date(lic.expiresAt) < new Date()) {
    errors.push('License has expired');
  }

  if (lic.features && typeof lic.features === 'object') {
    const featureValidation = validateLicenseFeatures(
      lic.features as LicenseFeatures,
      lic.plan as PlanTier,
      planDefaults
    );
    errors.push(...featureValidation.errors);
  } else {
    errors.push('Missing or invalid features object');
  }

  return { valid: errors.length === 0, errors };
}

/**
 * Generate UUID v4
 */
export function generateDeviceId(): string {
  return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
    const r = Math.random() * 16 | 0;
    const v = c === 'x' ? r : (r & 0x3 | 0x8);
    return v.toString(16);
  });
}

/**
 * Generate license key
 */
export function generateLicenseKey(): string {
  const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
  let key = 'dg_';
  for (let i = 0; i < 32; i++) {
    key += chars.charAt(Math.floor(Math.random() * chars.length));
  }
  return key;
}