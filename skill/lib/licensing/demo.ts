/**
 * DEMON GROUP - Licensing Demo
 *
 * Demonstration of the licensing system capabilities.
 */

import {
  createDatabase,
  createValidator,
  createLicensingClient,
  PLAN_ENTITLEMENTS,
  generateLicenseKey,
  validateLicenseKeyFormat,
  type LicenseKey,
  type DeviceActivation,
  type Entitlements,
  type PlanTier
} from './index.js';
import * as os from 'os';

async function runDemo(): Promise<void> {
  console.log('╔══════════════════════════════════════════════════════════════╗');
  console.log('║       DEMON GROUP - Licensing System Demo                    ║');
  console.log('╚══════════════════════════════════════════════════════════════╝\n');

  // 1. Show plan entitlements
  console.log('📋 Plan Entitlements:');
  for (const [plan, entitlements] of Object.entries(PLAN_ENTITLEMENTS)) {
    console.log(`\n  ${plan.toUpperCase()}:`);
    console.log(`    Employees: ${entitlements.maxEmployees === -1 ? 'Unlimited' : entitlements.maxEmployees}`);
    console.log(`    Projects: ${entitlements.maxProjects === -1 ? 'Unlimited' : entitlements.maxProjects}`);
    console.log(`    Departments: ${entitlements.maxDepartments === -1 ? 'Unlimited' : entitlements.maxDepartments}`);
    console.log(`    Verification Types: ${entitlements.verificationTypes.join(', ')}`);
    console.log(`    Advanced Features: ${entitlements.advancedFeatures.length}`);
    console.log(`    API Access: ${entitlements.apiAccess ? 'Yes' : 'No'}`);
    console.log(`    Custom Roles: ${entitlements.customRoles ? 'Yes' : 'No'}`);
    console.log(`    SSO: ${entitlements.ssoEnabled ? 'Yes' : 'No'}`);
    console.log(`    Priority Support: ${entitlements.prioritySupport ? 'Yes' : 'No'}`);
  }

  // 2. Test license key generation and validation
  console.log('\n🔑 License Key Generation:');
  const testKey = generateLicenseKey();
  console.log(`  Generated: ${testKey}`);
  console.log(`  Valid format: ${validateLicenseKeyFormat(testKey) ? '✓' : '✗'}`);
  console.log(`  Invalid format: ${validateLicenseKeyFormat('invalid-key') ? '✓' : '✗'}`);

  // 3. Initialize in-memory database
  console.log('\n💾 Initializing Database (in-memory)...');
  const database = await createDatabase({ type: 'memory' });
  console.log('  ✓ Database ready');

  // 4. Create a test license
  console.log('\n📝 Creating Test License...');
  const license: LicenseKey = {
    key: generateLicenseKey(),
    plan: 'pro',
    status: 'active',
    issuedAt: new Date().toISOString(),
    expiresAt: new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString(),
    revokedAt: null,
    metadata: {
      customerId: 'cust_demo_123',
      customerEmail: 'demo@company.com',
      customerName: 'Demo Company Inc.',
      companyName: 'Demo Company Inc.',
      subscriptionId: 'sub_demo_456',
      paymentMethod: 'stripe'
    }
  };

  await database.createLicense(license);
  console.log(`  ✓ License created: ${license.key}`);
  console.log(`  Plan: ${license.plan}`);
  console.log(`  Expires: ${license.expiresAt}`);

  // 5. Initialize validator
  console.log('\n✅ Initializing Validator...');
  const validator = createValidator({
    database,
    signingSecret: 'demo-secret-key-for-testing-only',
    maxDevicesPerLicense: 1,
    allowOfflineValidation: true,
    offlineGracePeriodHours: 12,
    clockSkewToleranceSeconds: 300
  });
  console.log('  ✓ Validator ready');

  // 6. Test device activation
  console.log('\n📱 Device Activation:');
  const deviceId = `dev_${os.hostname()}_${Date.now()}`;
  const activationResult = await validator.activateDevice({
    licenseKey: license.key,
    deviceId,
    platform: 'claude-code',
    platformVersion: '0.1.0',
    os: os.platform(),
    hostname: os.hostname()
  });

  if (activationResult.success) {
    console.log(`  ✓ Device activated: ${activationResult.device?.deviceId}`);
    console.log(`  Platform: ${activationResult.device?.platform}`);
    console.log(`  Status: ${activationResult.device?.status}`);
  } else {
    console.log(`  ✗ Activation failed: ${activationResult.error}`);
  }

  // 7. Test license validation
  console.log('\n🔍 License Validation:');
  const validationResult = await validator.validate({
    licenseKey: license.key,
    deviceId,
    platform: 'claude-code',
    platformVersion: '0.1.0',
    os: os.platform(),
    hostname: os.hostname()
  });

  if (validationResult.valid) {
    console.log(`  ✓ License valid`);
    console.log(`  Plan: ${validationResult.license?.plan}`);
    console.log(`  Status: ${validationResult.license?.status}`);
    console.log(`  Entitlements:`);
    console.log(`    Max Employees: ${validationResult.entitlements?.maxEmployees}`);
    console.log(`    Max Projects: ${validationResult.entitlements?.maxProjects}`);
    console.log(`    Verification Types: ${validationResult.entitlements?.verificationTypes.join(', ')}`);
    console.log(`    Advanced Features: ${validationResult.entitlements?.advancedFeatures.length}`);
  } else {
    console.log(`  ✗ Validation failed: ${validationResult.error}`);
  }

  // 8. Test feature checking
  console.log('\n🎯 Feature Checks:');
  const features = ['hr-recruitment', 'auto-hire', 'github-candidate-discovery', 'custom-roles', 'sso', 'white-label', 'on-premise'];
  for (const feature of features) {
    const hasFeature = await validator.hasFeature(license.key, feature);
    console.log(`  ${feature}: ${hasFeature ? '✓' : '✗'}`);
  }

  // 9. Test device limit enforcement
  console.log('\n🚫 Device Limit Enforcement (max 1 device):');
  const secondDeviceId = `dev_second_${Date.now()}`;
  const secondActivation = await validator.activateDevice({
    licenseKey: license.key,
    deviceId: secondDeviceId,
    platform: 'codex',
    platformVersion: '0.1.0',
    os: os.platform(),
    hostname: os.hostname()
  });

  if (!secondActivation.success) {
    console.log(`  ✓ Correctly rejected: ${secondActivation.error}`);
    console.log(`  Error Code: ${secondActivation.errorCode}`);
  } else {
    console.log(`  ✗ Should have been rejected!`);
  }

  // 10. Test offline token generation
  console.log('\n📴 Offline Token Generation:');
  const device = await database.getDevice(deviceId);
  if (device) {
    const offlineToken = validator.generateOfflineToken(license, device);
    console.log(`  ✓ Token generated (${offlineToken.length} chars)`);

    // Validate offline token
    const offlineValidation = validator.validateOfflineToken(offlineToken);
    if (offlineValidation.valid) {
      console.log(`  ✓ Offline validation successful`);
      console.log(`  Payload: ${JSON.stringify(offlineValidation.payload, null, 2)}`);
    } else {
      console.log(`  ✗ Offline validation failed: ${offlineValidation.error}`);
    }
  }

  // 11. Test client
  console.log('\n🌐 Client Demo:');
  const client = createLicensingClient('claude-code', {
    apiBaseUrl: 'http://localhost:3000', // Would be real API in production
    timeout: 5000
  });
  console.log(`  Device ID: ${client.getDeviceId()}`);
  console.log(`  Platform: claude-code`);

  // 12. Test deactivation
  console.log('\n🔌 Device Deactivation:');
  const deactivationResult = await validator.deactivateDevice({
    licenseKey: license.key,
    deviceId
  });

  if (deactivationResult.success) {
    console.log(`  ✓ Device deactivated`);
  } else {
    console.log(`  ✗ Deactivation failed: ${deactivationResult.error}`);
  }

  // 13. Verify deactivated device can't validate
  console.log('\n🔒 Post-Deactivation Validation:');
  const postDeactivationValidation = await validator.validate({
    licenseKey: license.key,
    deviceId,
    platform: 'claude-code',
    platformVersion: '0.1.0',
    os: os.platform(),
    hostname: os.hostname()
  });

  if (!postDeactivationValidation.valid) {
    console.log(`  ✓ Correctly rejected: ${postDeactivationValidation.error}`);
  } else {
    console.log(`  ✗ Should have been rejected!`);
  }

  // Cleanup
  await database.close();

  console.log('\n╔══════════════════════════════════════════════════════════════╗');
  console.log('║       Demo Completed Successfully! ✓                         ║');
  console.log('╚══════════════════════════════════════════════════════════════╝');
}

// Run demo
runDemo().catch(console.error);