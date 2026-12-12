/**
 * DEMON GROUP - License Validator
 *
 * Validates license keys and manages device activation enforcement.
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
  LicenseErrorCode,
  PlanTier
} from './types.js';
import { getEntitlementsForPlan, validateLicenseKeyFormat } from './types.js';
import { LicensingDatabase } from './database.js';
import { createHmac, timingSafeEqual } from 'crypto';

export interface ValidatorConfig {
  database: LicensingDatabase;
  signingSecret: string;
  maxDevicesPerLicense: number;
  allowOfflineValidation: boolean;
  offlineGracePeriodHours: number;
  clockSkewToleranceSeconds: number;
}

export class LicenseValidator {
  private config: ValidatorConfig;
  private validationCache: Map<string, { response: LicenseValidationResponse; expiresAt: number }> = new Map();
  private cacheTTL = 5 * 60 * 1000; // 5 minutes

  constructor(config: ValidatorConfig) {
    this.config = config;
  }

  /**
   * Validate a license key and device
   */
  async validate(request: LicenseValidationRequest): Promise<LicenseValidationResponse> {
    // Check cache first
    const cacheKey = `${request.licenseKey}:${request.deviceId}`;
    const cached = this.validationCache.get(cacheKey);
    if (cached && cached.expiresAt > Date.now()) {
      return cached.response;
    }

    // Validate key format
    if (!validateLicenseKeyFormat(request.licenseKey)) {
      return this.errorResponse('INVALID_KEY_FORMAT', 'Invalid license key format');
    }

    // Get license from database
    const license = await this.config.database.getLicense(request.licenseKey);
    if (!license) {
      return this.errorResponse('KEY_NOT_FOUND', 'License key not found');
    }

    // Check license status
    if (license.status === 'revoked') {
      return this.errorResponse('KEY_REVOKED', 'License has been revoked');
    }

    if (license.status === 'expired') {
      return this.errorResponse('KEY_EXPIRED', 'License has expired');
    }

    // Check expiration
    if (license.expiresAt && new Date(license.expiresAt) < new Date()) {
      // Update license status to expired
      await this.config.database.updateLicense(license.key, { status: 'expired' });
      return this.errorResponse('KEY_EXPIRED', 'License has expired');
    }

    // Get or create device activation
    let device = await this.config.database.getDevice(request.deviceId);

    if (!device) {
      // Check device limit
      const existingDevices = await this.config.database.getDevicesByLicense(request.licenseKey);
      const activeDevices = existingDevices.filter(d => d.status === 'active');

      if (activeDevices.length >= this.config.maxDevicesPerLicense) {
        return this.errorResponse('DEVICE_LIMIT_EXCEEDED', `Maximum device limit (${this.config.maxDevicesPerLicense}) reached`);
      }

      // Create new device activation
      const newDevice: DeviceActivation = {
        deviceId: request.deviceId,
        licenseKey: request.licenseKey,
        activatedAt: new Date().toISOString(),
        lastSeenAt: new Date().toISOString(),
        platform: request.platform,
        platformVersion: request.platformVersion,
        os: request.os,
        hostname: request.hostname,
        status: 'active'
      };
      if (request.ipAddress) newDevice.ipAddress = request.ipAddress;

      device = newDevice;
      await this.config.database.createDevice(device);
    } else {
      // Check if device belongs to this license
      if (device.licenseKey !== request.licenseKey) {
        return this.errorResponse('DEVICE_MISMATCH', 'Device is registered to a different license');
      }

      // Check if device is active
      if (device.status !== 'active') {
        return this.errorResponse('DEVICE_MISMATCH', 'Device is not active');
      }

      // Update last seen
      const updateData: Partial<DeviceActivation> = {
        lastSeenAt: new Date().toISOString(),
        platformVersion: request.platformVersion
      };
      if (request.ipAddress) updateData.ipAddress = request.ipAddress;
      await this.config.database.updateDevice(request.deviceId, updateData);

      device = { ...device, lastSeenAt: new Date().toISOString() };
      if (request.ipAddress) device.ipAddress = request.ipAddress;
    }

    // Get entitlements for plan
    const entitlements = getEntitlementsForPlan(license.plan);

    // Build response
    const response: LicenseValidationResponse = {
      valid: true,
      license,
      entitlements,
      device
    };

    // Cache response
    this.validationCache.set(cacheKey, {
      response,
      expiresAt: Date.now() + this.cacheTTL
    });

    return response;
  }

  /**
   * Activate a device for a license
   */
  async activateDevice(request: DeviceActivationRequest): Promise<DeviceActivationResponse> {
    // Validate key format
    if (!validateLicenseKeyFormat(request.licenseKey)) {
      return { success: false, error: 'Invalid license key format', errorCode: 'INVALID_KEY_FORMAT' };
    }

    // Get license
    const license = await this.config.database.getLicense(request.licenseKey);
    if (!license) {
      return { success: false, error: 'License key not found', errorCode: 'KEY_NOT_FOUND' };
    }

    if (license.status !== 'active') {
      return { success: false, error: `License is ${license.status}`, errorCode: license.status === 'expired' ? 'KEY_EXPIRED' : 'KEY_REVOKED' };
    }

    // Check expiration
    if (license.expiresAt && new Date(license.expiresAt) < new Date()) {
      await this.config.database.updateLicense(license.key, { status: 'expired' });
      return { success: false, error: 'License has expired', errorCode: 'KEY_EXPIRED' };
    }

    // Check device limit
    const existingDevices = await this.config.database.getDevicesByLicense(request.licenseKey);
    const activeDevices = existingDevices.filter(d => d.status === 'active');

    if (activeDevices.length >= this.config.maxDevicesPerLicense) {
      return { success: false, error: `Maximum device limit (${this.config.maxDevicesPerLicense}) reached`, errorCode: 'DEVICE_LIMIT_EXCEEDED' };
    }

    // Check if device already exists
    let device = await this.config.database.getDevice(request.deviceId);

    if (device) {
      if (device.licenseKey !== request.licenseKey) {
        return { success: false, error: 'Device is registered to a different license', errorCode: 'DEVICE_MISMATCH' };
      }

      // Reactivate if deactivated
      if (device.status === 'deactivated') {
        const updateData: Partial<DeviceActivation> = {
          status: 'active',
          lastSeenAt: new Date().toISOString(),
          platformVersion: request.platformVersion
        };
        if (request.ipAddress) updateData.ipAddress = request.ipAddress;
        await this.config.database.updateDevice(request.deviceId, updateData);

        device = { ...device, status: 'active', lastSeenAt: new Date().toISOString() };
        if (request.ipAddress) device.ipAddress = request.ipAddress;
      }
    } else {
      // Create new device
      const newDevice: DeviceActivation = {
        deviceId: request.deviceId,
        licenseKey: request.licenseKey,
        activatedAt: new Date().toISOString(),
        lastSeenAt: new Date().toISOString(),
        platform: request.platform,
        platformVersion: request.platformVersion,
        os: request.os,
        hostname: request.hostname,
        status: 'active'
      };
      if (request.ipAddress) newDevice.ipAddress = request.ipAddress;

      device = newDevice;
      await this.config.database.createDevice(device);
    }

    return { success: true, device };
  }

  /**
   * Deactivate a device
   */
  async deactivateDevice(request: DeviceDeactivationRequest): Promise<DeviceDeactivationResponse> {
    const device = await this.config.database.getDevice(request.deviceId);

    if (!device) {
      return { success: false, error: 'Device not found' };
    }

    if (device.licenseKey !== request.licenseKey) {
      return { success: false, error: 'Device does not belong to this license' };
    }

    await this.config.database.deactivateDevice(request.deviceId);

    // Invalidate cache
    const cacheKey = `${request.licenseKey}:${request.deviceId}`;
    this.validationCache.delete(cacheKey);

    return { success: true };
  }

  /**
   * Get entitlements for a license
   */
  async getEntitlements(licenseKey: string): Promise<Entitlements | null> {
    const license = await this.config.database.getLicense(licenseKey);
    if (!license) return null;
    return getEntitlementsForPlan(license.plan);
  }

  /**
   * Check if license has a specific feature
   */
  async hasFeature(licenseKey: string, feature: string): Promise<boolean> {
    const entitlements = await this.getEntitlements(licenseKey);
    if (!entitlements) return false;

    // Check advanced features
    if (entitlements.advancedFeatures.includes(feature as any)) return true;

    // Check verification types
    if (entitlements.verificationTypes.includes(feature as any)) return true;

    // Check boolean features
    const booleanFeatures: (keyof Entitlements)[] = [
      'apiAccess', 'webhookAccess', 'customRoles', 'ssoEnabled',
      'auditExport', 'prioritySupport', 'dedicatedSupport',
      'customIntegrations', 'whiteLabel', 'onPremiseDeployment'
    ];

    for (const f of booleanFeatures) {
      if (f === feature && entitlements[f] === true) return true;
    }

    return false;
  }

  /**
   * Get license usage statistics
   */
  async getUsageStats(licenseKey: string): Promise<{
    employees: number;
    projects: number;
    departments: number;
    memoryEntries: number;
    devices: number;
    limits: Entitlements;
  } | null> {
    const license = await this.config.database.getLicense(licenseKey);
    if (!license) return null;

    const devices = await this.config.database.getDevicesByLicense(licenseKey);
    const entitlements = getEntitlementsForPlan(license.plan);

    // These would be populated from the actual application data
    // For now, return the limits with placeholder usage
    return {
      employees: 0,
      projects: 0,
      departments: 0,
      memoryEntries: 0,
      devices: devices.filter(d => d.status === 'active').length,
      limits: entitlements
    };
  }

  /**
   * Generate a signed license token for offline validation
   */
  generateOfflineToken(license: LicenseKey, device: DeviceActivation): string {
    const payload = {
      licenseKey: license.key,
      plan: license.plan,
      deviceId: device.deviceId,
      expiresAt: license.expiresAt,
      issuedAt: new Date().toISOString()
    };

    const data = Buffer.from(JSON.stringify(payload)).toString('base64url');
    const signature = createHmac('sha256', this.config.signingSecret)
      .update(data)
      .digest('base64url');

    return `${data}.${signature}`;
  }

  /**
   * Validate an offline token
   */
  validateOfflineToken(token: string): { valid: boolean; payload?: any; error?: string } {
    try {
      const [data, signature] = token.split('.');
      if (!data || !signature) {
        return { valid: false, error: 'Invalid token format' };
      }

      const expectedSignature = createHmac('sha256', this.config.signingSecret)
        .update(data)
        .digest('base64url');

      if (!timingSafeEqual(Buffer.from(signature), Buffer.from(expectedSignature))) {
        return { valid: false, error: 'Invalid signature' };
      }

      const payload = JSON.parse(Buffer.from(data, 'base64url').toString());

      // Check expiration
      if (payload.expiresAt && new Date(payload.expiresAt) < new Date()) {
        return { valid: false, error: 'Token expired' };
      }

      // Check clock skew
      const issuedAt = new Date(payload.issuedAt).getTime();
      const now = Date.now();
      if (Math.abs(now - issuedAt) > this.config.clockSkewToleranceSeconds * 1000) {
        return { valid: false, error: 'Clock skew detected' };
      }

      return { valid: true, payload };
    } catch {
      return { valid: false, error: 'Token validation failed' };
    }
  }

  private errorResponse(code: LicenseErrorCode, message: string): LicenseValidationResponse {
    return {
      valid: false,
      error: message,
      errorCode: code
    };
  }

  /**
   * Clear validation cache
   */
  clearCache(): void {
    this.validationCache.clear();
  }

  /**
   * Get cache statistics
   */
  getCacheStats(): { size: number; hitRate: number } {
    // Simple implementation - would need more sophisticated tracking in production
    return { size: this.validationCache.size, hitRate: 0 };
  }
}

export function createValidator(config: ValidatorConfig): LicenseValidator {
  return new LicenseValidator(config);
}