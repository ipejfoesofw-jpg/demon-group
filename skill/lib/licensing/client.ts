/**
 * DEMON GROUP - Licensing Client
 *
 * Client-side library for license activation, validation, and device management.
 * Used by the CLI and platform entry points.
 */

import type {
  LicenseKey,
  DeviceActivation,
  Entitlements,
  LicenseValidationRequest,
  LicenseValidationResponse,
  DeviceActivationRequest,
  DeviceActivationResponse,
  DeviceDeactivationRequest,
  DeviceDeactivationResponse,
  PlanTier,
  LicenseErrorCode
} from './types.js';
import { validateLicenseKeyFormat } from './types.js';
import { fileURLToPath } from 'url';
import * as path from 'path';
import * as fs from 'fs/promises';
import * as os from 'os';
import { generateDeviceId } from '../config/validator.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

export interface ClientConfig {
  apiBaseUrl: string;
  timeout: number;
  retryAttempts: number;
  retryDelay: number;
  offlineTokenPath?: string;
}

export interface ActivationResult {
  success: boolean;
  license?: LicenseKey;
  entitlements?: Entitlements;
  device?: DeviceActivation;
  offlineToken?: string;
  error?: string;
  errorCode?: LicenseErrorCode;
}

export interface ValidationResult {
  valid: boolean;
  license?: LicenseKey;
  entitlements?: Entitlements;
  device?: DeviceActivation;
  error?: string;
  errorCode?: LicenseErrorCode;
  offline?: boolean;
}

const DEFAULT_CONFIG: ClientConfig = {
  apiBaseUrl: process.env.DEMON_GROUP_LICENSE_API || 'https://api.demon-group.com',
  timeout: 10000,
  retryAttempts: 3,
  retryDelay: 1000,
  offlineTokenPath: path.join(os.homedir(), '.demon-group', 'offline-token.json')
};

export class LicensingClient {
  private config: ClientConfig;
  private deviceId: string;
  private platform: 'claude-code' | 'codex' | 'api';
  private platformVersion: string;
  private cachedValidation: ValidationResult | null = null;
  private cacheExpiry: number = 0;
  private cacheTTL = 5 * 60 * 1000; // 5 minutes

  constructor(config: Partial<ClientConfig> = {}, platform: 'claude-code' | 'codex' | 'api' = 'claude-code') {
    this.config = { ...DEFAULT_CONFIG, ...config };
    this.deviceId = generateDeviceId();
    this.platform = platform;
    this.platformVersion = '0.1.0'; // Would be read from package.json in production
  }

  /**
   * Get or generate device ID
   */
  getDeviceId(): string {
    return this.deviceId;
  }

  /**
   * Activate a license key
   */
  async activate(licenseKey: string): Promise<ActivationResult> {
    if (!validateLicenseKeyFormat(licenseKey)) {
      return { success: false, error: 'Invalid license key format', errorCode: 'INVALID_KEY_FORMAT' };
    }

    const ipAddress = await this.getPublicIp();
    const request: DeviceActivationRequest = {
      licenseKey,
      deviceId: this.deviceId,
      platform: this.platform,
      platformVersion: this.platformVersion,
      os: os.platform(),
      hostname: os.hostname(),
      ...(ipAddress && { ipAddress })
    };

    try {
      const response = await this.post<DeviceActivationResponse>('/api/v1/device/activate', request);

      if (response.success && response.device) {
        // Get entitlements
        const entitlements = await this.getEntitlements(licenseKey);

        // Get license info
        const license = await this.getLicense(licenseKey);

        // Generate and store offline token
        const offlineToken = await this.generateOfflineToken(licenseKey);
        if (offlineToken) {
          await this.saveOfflineToken(licenseKey, offlineToken);
        }

        const result: ActivationResult = { success: true, device: response.device };
        if (license) result.license = license;
        if (entitlements) result.entitlements = entitlements;
        if (offlineToken) result.offlineToken = offlineToken;
        return result;
      } else {
        const result: ActivationResult = { success: false };
        if (response.error) result.error = response.error;
        if (response.errorCode) result.errorCode = response.errorCode;
        return result;
      }
    } catch (error) {
      // Try offline validation as fallback
      const offlineResult = await this.tryOfflineValidation(licenseKey);
      if (offlineResult.valid) {
        const result: ActivationResult = { success: true };
        if (offlineResult.license) result.license = offlineResult.license;
        if (offlineResult.entitlements) result.entitlements = offlineResult.entitlements;
        if (offlineResult.device) result.device = offlineResult.device;
        const offlineToken = await this.loadOfflineToken(licenseKey);
        if (offlineToken) result.offlineToken = offlineToken;
        return result;
      }

      return {
        success: false,
        error: error instanceof Error ? error.message : 'Activation failed',
        errorCode: 'SERVER_ERROR'
      };
    }
  }

  /**
   * Validate current license
   */
  async validate(licenseKey: string, forceRefresh = false): Promise<ValidationResult> {
    // Check cache
    if (!forceRefresh && this.cachedValidation && Date.now() < this.cacheExpiry) {
      return this.cachedValidation;
    }

    const ipAddress = await this.getPublicIp();
    const request: LicenseValidationRequest = {
      licenseKey,
      deviceId: this.deviceId,
      platform: this.platform,
      platformVersion: this.platformVersion,
      os: os.platform(),
      hostname: os.hostname(),
      ...(ipAddress && { ipAddress })
    };

    try {
      const response = await this.post<LicenseValidationResponse>('/api/v1/license/validate', request);

      const result: ValidationResult = { valid: response.valid, offline: false };
      if (response.license) result.license = response.license;
      if (response.entitlements) result.entitlements = response.entitlements;
      if (response.device) result.device = response.device;
      if (response.error) result.error = response.error;
      if (response.errorCode) result.errorCode = response.errorCode;

      // Cache successful validation
      if (response.valid) {
        this.cachedValidation = result;
        this.cacheExpiry = Date.now() + this.cacheTTL;
      }

      return result;
    } catch (error) {
      // Try offline validation as fallback
      const offlineResult = await this.tryOfflineValidation(licenseKey);
      if (offlineResult.valid) {
        const fallbackResult: ValidationResult = { valid: true, offline: true };
        if (offlineResult.license) fallbackResult.license = offlineResult.license;
        if (offlineResult.entitlements) fallbackResult.entitlements = offlineResult.entitlements;
        if (offlineResult.device) fallbackResult.device = offlineResult.device;
        return fallbackResult;
      }

      return {
        valid: false,
        error: error instanceof Error ? error.message : 'Validation failed',
        errorCode: 'SERVER_ERROR',
        offline: false
      };
    }
  }

  /**
   * Deactivate current device
   */
  async deactivate(licenseKey: string): Promise<boolean> {
    try {
      const request: DeviceDeactivationRequest = { licenseKey, deviceId: this.deviceId };
      const response = await this.post<DeviceDeactivationResponse>('/api/v1/device/deactivate', request);

      if (response.success) {
        // Clear offline token
        await this.clearOfflineToken(licenseKey);
        // Clear cache
        this.cachedValidation = null;
        this.cacheExpiry = 0;
        return true;
      }
      return false;
    } catch {
      return false;
    }
  }

  /**
   * Get entitlements for a license
   */
  async getEntitlements(licenseKey: string): Promise<Entitlements | null> {
    try {
      const response = await this.post<{ entitlements: Entitlements }>('/api/v1/license/entitlements', { licenseKey });
      return response.entitlements || null;
    } catch {
      return null;
    }
  }

  /**
   * Get license info
   */
  async getLicense(licenseKey: string): Promise<LicenseKey | null> {
    try {
      const response = await this.get(`/api/v1/license/${licenseKey}`);
      return response as LicenseKey;
    } catch {
      return null;
    }
  }

  /**
   * Get usage statistics
   */
  async getUsageStats(licenseKey: string): Promise<{
    employees: number;
    projects: number;
    departments: number;
    memoryEntries: number;
    devices: number;
    limits: Entitlements;
  } | null> {
    try {
      const response = await this.get(`/api/v1/license/${licenseKey}/usage`);
      return response as any;
    } catch {
      return null;
    }
  }

  /**
   * Generate offline token from server
   */
  async generateOfflineToken(licenseKey: string): Promise<string | null> {
    try {
      const response = await this.post<{ token: string }>('/api/v1/license/offline-token', {
        licenseKey,
        deviceId: this.deviceId
      });
      return response.token || null;
    } catch {
      return null;
    }
  }

  /**
   * Validate offline token with server
   */
  async validateOfflineToken(token: string): Promise<ValidationResult> {
    try {
      const response = await this.post<{ valid: boolean; payload?: any }>('/api/v1/license/validate-offline', { token });

      if (response.valid && response.payload) {
        const license = await this.getLicense(response.payload.licenseKey);
        const entitlements = await this.getEntitlements(response.payload.licenseKey);

        const result: ValidationResult = { valid: true, offline: true };
        if (license) result.license = license;
        if (entitlements) result.entitlements = entitlements;
        result.device = { deviceId: response.payload.deviceId } as DeviceActivation;
        return result;
      }

      return { valid: false, error: 'Invalid offline token', errorCode: 'SIGNATURE_INVALID', offline: true };
    } catch {
      return { valid: false, error: 'Offline validation failed', errorCode: 'SERVER_ERROR', offline: true };
    }
  }

  /**
   * Try offline validation using stored token
   */
  private async tryOfflineValidation(licenseKey: string): Promise<ValidationResult> {
    const token = await this.loadOfflineToken(licenseKey);
    if (!token) {
      return { valid: false, error: 'No offline token available', errorCode: 'KEY_NOT_FOUND', offline: true };
    }

    // Validate locally first (would use crypto in production)
    // For now, try server validation
    return this.validateOfflineToken(token);
  }

  /**
   * Save offline token to disk
   */
  private async saveOfflineToken(licenseKey: string, token: string): Promise<void> {
    if (!this.config.offlineTokenPath) return;

    try {
      const dir = path.dirname(this.config.offlineTokenPath);
      await fs.mkdir(dir, { recursive: true });

      const data = { [licenseKey]: { token, savedAt: new Date().toISOString() } };
      await fs.writeFile(this.config.offlineTokenPath, JSON.stringify(data, null, 2), 'utf-8');
    } catch {
      // Ignore errors - offline token is optional
    }
  }

  /**
   * Load offline token from disk
   */
  private async loadOfflineToken(licenseKey: string): Promise<string | null> {
    if (!this.config.offlineTokenPath) return null;

    try {
      const data = await fs.readFile(this.config.offlineTokenPath, 'utf-8');
      const parsed = JSON.parse(data);
      return parsed[licenseKey]?.token || null;
    } catch {
      return null;
    }
  }

  /**
   * Clear offline token
   */
  private async clearOfflineToken(licenseKey: string): Promise<void> {
    if (!this.config.offlineTokenPath) return;

    try {
      const data = await fs.readFile(this.config.offlineTokenPath, 'utf-8');
      const parsed = JSON.parse(data);
      delete parsed[licenseKey];
      await fs.writeFile(this.config.offlineTokenPath, JSON.stringify(parsed, null, 2), 'utf-8');
    } catch {
      // Ignore
    }
  }

  /**
   * Get public IP address (best effort)
   */
  private async getPublicIp(): Promise<string | undefined> {
    try {
      // In production, would use a service like ipify.org
      // For now, return local IP
      const interfaces = os.networkInterfaces();
      for (const [, addrs] of Object.entries(interfaces)) {
        if (addrs) {
          for (const addr of addrs) {
            if (addr.family === 'IPv4' && !addr.internal) {
              return addr.address;
            }
          }
        }
      }
    } catch {
      // Ignore
    }
    return undefined;
  }

  /**
   * HTTP POST request with retries
   */
  private async post<T>(endpoint: string, body: any): Promise<T> {
    const url = `${this.config.apiBaseUrl}${endpoint}`;

    for (let attempt = 0; attempt <= this.config.retryAttempts; attempt++) {
      try {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), this.config.timeout);

        const response = await fetch(url, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-Device-ID': this.deviceId,
            'X-Platform': this.platform,
            'X-Platform-Version': this.platformVersion
          },
          body: JSON.stringify(body),
          signal: controller.signal
        });

        clearTimeout(timeoutId);

        if (!response.ok) {
          const errorData = await response.json().catch(() => ({})) as Record<string, unknown>;
          throw new Error((errorData.error as string) || `HTTP ${response.status}`);
        }

        return await response.json() as T;
      } catch (error: unknown) {
        if (attempt === this.config.retryAttempts) throw error;
        await this.sleep(this.config.retryDelay * (attempt + 1));
      }
    }

    throw new Error('Max retries exceeded');
  }

  /**
   * HTTP GET request with retries
   */
  private async get<T>(endpoint: string): Promise<T> {
    const url = `${this.config.apiBaseUrl}${endpoint}`;

    for (let attempt = 0; attempt <= this.config.retryAttempts; attempt++) {
      try {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), this.config.timeout);

        const response = await fetch(url, {
          method: 'GET',
          headers: {
            'X-Device-ID': this.deviceId,
            'X-Platform': this.platform,
            'X-Platform-Version': this.platformVersion
          },
          signal: controller.signal
        });

        clearTimeout(timeoutId);

        if (!response.ok) {
          const errorData = await response.json().catch(() => ({})) as Record<string, unknown>;
          throw new Error((errorData.error as string) || `HTTP ${response.status}`);
        }

        return await response.json() as T;
      } catch (error: unknown) {
        if (attempt === this.config.retryAttempts) throw error;
        await this.sleep(this.config.retryDelay * (attempt + 1));
      }
    }

    throw new Error('Max retries exceeded');
  }

  private sleep(ms: number): Promise<void> {
    return new Promise(resolve => setTimeout(resolve, ms));
  }

  /**
   * Clear validation cache
   */
  clearCache(): void {
    this.cachedValidation = null;
    this.cacheExpiry = 0;
  }
}

/**
 * Create a licensing client for the current platform
 */
export function createLicensingClient(
  platform: 'claude-code' | 'codex' | 'api' = 'claude-code',
  config?: Partial<ClientConfig>
): LicensingClient {
  return new LicensingClient(config, platform);
}