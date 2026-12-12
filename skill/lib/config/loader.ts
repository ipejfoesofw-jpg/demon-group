/**
 * DEMON GROUP - Configuration Loader
 *
 * Loads, merges, and validates configuration from multiple sources:
 * 1. Defaults (skill/config/defaults.json)
 * 2. User config file (~/.demon-group/config.json)
 * 3. License entitlements (from backend)
 * 4. Environment variables (highest priority)
 */

import * as fs from 'fs/promises';
import * as path from 'path';
import { fileURLToPath } from 'url';
import type {
  DemonGroupConfig,
  License,
  PlanTier,
  LicenseFeatures,
  CompanyConfig,
  PlatformConfig,
  BackendConfig,
  EmployeeConfig,
  DepartmentConfig,
  VerificationConfig,
  MemoryConfig,
  PermissionsConfig,
  ProjectsConfig
} from '../types/index.js';
import {
  validateConfig,
  validateLicense,
  validatePlanTier,
  generateDeviceId
} from './validator.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Default config paths
const DEFAULT_CONFIG_DIR = path.join(process.env.HOME || process.cwd(), '.demon-group');
const DEFAULT_CONFIG_FILE = path.join(DEFAULT_CONFIG_DIR, 'config.json');
const SCHEMA_FILE = path.resolve(__dirname, '..', '..', 'config', 'schema.json');
const DEFAULTS_FILE = path.resolve(__dirname, '..', '..', 'config', 'defaults.json');

interface ConfigSources {
  defaults: DemonGroupConfig;
  userConfig: Partial<DemonGroupConfig>;
  licenseEntitlements: Partial<LicenseFeatures>;
  envOverrides: Partial<DemonGroupConfig>;
}

let configCache: DemonGroupConfig | null = null;
let configSources: ConfigSources | null = null;

/**
 * Deep merge objects (later sources override earlier)
 */
function deepMerge(
  target: Record<string, unknown>,
  ...sources: Partial<Record<string, unknown>>[]
): Record<string, unknown> {
  const result = { ...target };

  for (const source of sources) {
    if (!source) continue;

    for (const key of Object.keys(source)) {
      const sourceValue = source[key];
      const targetValue = result[key];

      if (sourceValue === undefined) continue;

      if (
        sourceValue !== null &&
        typeof sourceValue === 'object' &&
        !Array.isArray(sourceValue) &&
        targetValue !== null &&
        typeof targetValue === 'object' &&
        !Array.isArray(targetValue)
      ) {
        result[key] = deepMerge(targetValue as Record<string, unknown>, sourceValue as Record<string, unknown>);
      } else {
        result[key] = sourceValue;
      }
    }
  }

  return result;
}

/**
 * Load JSON file safely
 */
async function loadJsonFile<T>(filePath: string): Promise<T | null> {
  try {
    const content = await fs.readFile(filePath, 'utf-8');
    return JSON.parse(content);
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code === 'ENOENT') {
      return null;
    }
    throw error;
  }
}

/**
 * Load defaults from skill/config/defaults.json
 */
async function loadDefaults(): Promise<DemonGroupConfig> {
  const defaults = await loadJsonFile<DemonGroupConfig>(DEFAULTS_FILE);
  if (!defaults) {
    throw new Error(`Defaults file not found: ${DEFAULTS_FILE}`);
  }
  return defaults;
}

/**
 * Load user config from ~/.demon-group/config.json
 */
async function loadUserConfig(): Promise<Partial<DemonGroupConfig>> {
  return await loadJsonFile<Partial<DemonGroupConfig>>(DEFAULT_CONFIG_FILE) || {};
}

/**
 * Load environment variable overrides
 * Prefix: DEMON_GROUP_
 * Nested keys use double underscore: DEMON_GROUP_LICENSE__PLAN=pro
 */
function loadEnvOverrides(): Partial<DemonGroupConfig> {
  const overrides: Record<string, unknown> = {};
  const prefix = 'DEMON_GROUP_';

  for (const [key, value] of Object.entries(process.env)) {
    if (!key.startsWith(prefix) || value === undefined) continue;

    const configPath = key.slice(prefix.length).toLowerCase().split('__').filter(Boolean);
    let current: Record<string, unknown> = overrides;

    for (let i = 0; i < configPath.length - 1; i++) {
      const segment = configPath[i];
      if (!segment) continue;
      const next = current[segment];
      if (!next || typeof next !== 'object') {
        current[segment] = {};
      }
      current = current[segment] as Record<string, unknown>;
    }

    const lastKey = configPath[configPath.length - 1];
    if (!lastKey) continue;
    // Parse value based on content
    let parsed: unknown = value;
    if (value === 'true') parsed = true;
    else if (value === 'false') parsed = false;
    else if (/^\d+$/.test(value)) parsed = parseInt(value, 10);
    else if (/^\d+\.\d+$/.test(value)) parsed = parseFloat(value);
    else if (value.startsWith('[') || value.startsWith('{')) {
      try { parsed = JSON.parse(value); } catch { /* keep as string */ }
    }
    current[lastKey] = parsed;
  }

  return overrides as Partial<DemonGroupConfig>;
}

/**
 * Fetch license entitlements from backend
 */
async function fetchLicenseEntitlements(
  licenseKey: string,
  backendConfig: BackendConfig
): Promise<Partial<LicenseFeatures>> {
  try {
    const response = await fetch(`${backendConfig.licenseUrl}/api/v1/licenses/${licenseKey}/entitlements`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
        'User-Agent': `demon-group-skill/0.1.0`
      },
      signal: AbortSignal.timeout(backendConfig.timeoutMs)
    });

    if (!response.ok) {
      if (response.status === 404) return {};
      throw new Error(`License entitlements fetch failed: ${response.status}`);
    }

    const data = await response.json() as { features?: Partial<LicenseFeatures> };
    return data.features || {};
  } catch (error) {
    // Log but don't fail - use defaults
    console.warn('[DEMON GROUP] Failed to fetch license entitlements:', (error as Error).message);
    return {};
  }
}

/**
 * Apply plan defaults to license features
 */
function applyPlanDefaults(
  license: License,
  defaults: DemonGroupConfig
): License {
  const planDefaults = defaults.planFeatures[license.plan as keyof typeof defaults.planFeatures];
  if (!planDefaults) return license;

  return {
    ...license,
    features: {
      ...planDefaults,
      ...license.features  // License-specific overrides take precedence
    }
  };
}

/**
 * Ensure device ID exists
 */
function ensureDeviceId(config: DemonGroupConfig): DemonGroupConfig {
  if (!config.license.deviceId) {
    return {
      ...config,
      license: {
        ...config.license,
        deviceId: generateDeviceId()
      }
    };
  }
  return config;
}

/**
 * Main configuration loader
 */
export async function loadConfig(options?: {
  configFile?: string;
  skipValidation?: boolean;
  skipBackendFetch?: boolean;
}): Promise<DemonGroupConfig> {
  if (configCache) return configCache;

  // 1. Load defaults
  const defaults = await loadDefaults();

  // 2. Load user config
  const userConfig = options?.configFile
    ? await loadJsonFile<Partial<DemonGroupConfig>>(options.configFile) || {}
    : await loadUserConfig();

  // 3. Load env overrides
  const envOverrides = loadEnvOverrides();

  // 4. Merge: defaults -> user -> env
  let merged = deepMerge({ ...defaults } as Record<string, unknown>, { ...userConfig } as Record<string, unknown>, { ...envOverrides } as Record<string, unknown>) as unknown as DemonGroupConfig;

  // 5. Ensure device ID
  merged = ensureDeviceId(merged);

  // 6. Fetch license entitlements from backend (if license key present)
  let licenseEntitlements: Partial<LicenseFeatures> = {};
  if (merged.license.key && !options?.skipBackendFetch) {
    licenseEntitlements = await fetchLicenseEntitlements(merged.license.key, merged.backend);
    merged.license = {
      ...merged.license,
      features: {
        ...merged.license.features,
        ...licenseEntitlements
      }
    };
  }

  // 7. Apply plan defaults to license features
  merged.license = applyPlanDefaults(merged.license, defaults);

  // 8. Validate configuration
  if (!options?.skipValidation) {
    const validation = await validateConfig(merged, SCHEMA_FILE);
    if (!validation.valid) {
      throw new Error(`Configuration validation failed:\n${validation.errors.join('\n')}`);
    }

    // Validate license specifically
    const licenseValidation = validateLicense(merged.license, defaults.planFeatures as Record<string, LicenseFeatures>);
    if (!licenseValidation.valid) {
      throw new Error(`License validation failed:\n${licenseValidation.errors.join('\n')}`);
    }
  }

  // Cache sources for debugging
  configSources = {
    defaults,
    userConfig,
    licenseEntitlements,
    envOverrides
  };

  configCache = merged;
  return merged;
}

/**
 * Get cached config (throws if not loaded)
 */
export function getConfig(): DemonGroupConfig {
  if (!configCache) {
    throw new Error('Configuration not loaded. Call loadConfig() first.');
  }
  return configCache;
}

/**
 * Reset cache (for testing or config reload)
 */
export function resetConfigCache(): void {
  configCache = null;
  configSources = null;
}

/**
 * Get config sources for debugging
 */
export function getConfigSources(): ConfigSources | null {
  return configSources;
}

/**
 * Save user config to file
 */
export async function saveUserConfig(config: Partial<DemonGroupConfig>): Promise<void> {
  await fs.mkdir(DEFAULT_CONFIG_DIR, { recursive: true });
  await fs.writeFile(DEFAULT_CONFIG_FILE, JSON.stringify(config, null, 2), 'utf-8');
  resetConfigCache();
}

/**
 * Update specific config section
 */
export async function updateConfigSection<K extends keyof DemonGroupConfig>(
  section: K,
  value: DemonGroupConfig[K]
): Promise<DemonGroupConfig> {
  const current = await loadConfig();
  const updated = { ...current, [section]: value };
  await saveUserConfig(updated);
  return loadConfig();
}

/**
 * Validate and set license
 */
export async function setLicense(license: License): Promise<DemonGroupConfig> {
  const defaults = await loadDefaults();

  const validation = validateLicense(license, defaults.planFeatures as Record<string, LicenseFeatures>);
  if (!validation.valid) {
    throw new Error(`Invalid license:\n${validation.errors.join('\n')}`);
  }

  return updateConfigSection('license', license);
}

/**
 * Get effective license features (merged from plan + license + entitlements)
 */
export function getEffectiveFeatures(config: DemonGroupConfig): LicenseFeatures {
  return config.license.features;
}

/**
 * Check if feature is enabled for current plan
 */
export function isFeatureEnabled(config: DemonGroupConfig, feature: keyof LicenseFeatures): boolean {
  const features = getEffectiveFeatures(config);
  const value = features[feature];
  return typeof value === 'boolean' ? value : true;
}

/**
 * Get numeric limit for current plan
 */
export function getPlanLimit(config: DemonGroupConfig, limit: 'maxEmployees' | 'maxDepartments' | 'maxProjects' | 'maxAgentUsagePerMonth'): number {
  const features = getEffectiveFeatures(config);
  return features[limit] ?? 0;
}