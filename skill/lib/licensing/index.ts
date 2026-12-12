/**
 * DEMON GROUP - Licensing Module
 *
 * Main entry point for the licensing system.
 */

// Types
export * from './types.js';

// Database
export { LicensingDatabase, createDatabase } from './database.js';

// Validator
export { LicenseValidator, createValidator } from './validator.js';

// Server
export { createLicenseServer } from './server.js';

// Client
export { LicensingClient, createLicensingClient, type ClientConfig, type ActivationResult, type ValidationResult } from './client.js';

// Re-export commonly used types
export type {
  PlanTier,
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
  LicenseBackendConfig,
  SubscriptionEvent,
  WebhookPayload,
  VerificationType,
  AdvancedFeature
} from './types.js';