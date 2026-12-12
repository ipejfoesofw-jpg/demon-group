---
name: task-review
description: "Claude Code self-review skill - automatically reviews completed tasks for correctness, security, and quality"
version: "1.0.0"
author: "DEMON GROUP"
tags: ["review", "quality", "security", "verification", "automation"]
---

# Task Review Skill

**Automated self-review for every completed task in DEMON GROUP.**

This skill implements mandatory post-task review for all work performed by Claude Code agents. It ensures:
- Correctness verification against requirements
- Security vulnerability detection
- Code quality and maintainability checks
- Test coverage validation
- Integration with DEMON GROUP Verification Department workflow

## Harness Loading

This skill is loaded by the **Claude Code hook system** via the `post_task` hook in `.claude/settings.json`. When a task completes, the hook triggers this skill automatically.

## Agent Behavior Changes

This skill changes agent behavior by:
1. **Enforcing mandatory review** after every task completion - no task is "done" until reviewed
2. **Blocking deployment** if critical/high severity findings exist
3. **Auto-creating verification tasks** for the Verification Department
4. **Requiring adversarial verification** of all findings (2 independent verifiers)
5. **Integrating with DEMON GROUP's verification workflow** via the VerificationService

## No Existing Coverage

No existing instruction file covers automated post-task self-review with adversarial verification and Verification Department integration. The closest are:
- `ecc:orch-review` - but for PR-level multi-dimension review, not per-task
- `ecc:code-review` - but for local uncommitted changes, not automated post-task
- `verification-loop` - but for independent verification, not self-review

## User's Verbatim Instruction

"Create a task-review skill at /home/x/trustguard-ai/.claude/skills/task-review/skill.md that implements Claude Code self-review after every task. The skill should:
1. Be triggered automatically after any task completion
2. Review the work against: correctness, completeness, security, code quality, tests
3. Output a structured review with findings
4. If critical issues found, block and require fixes
5. Follow the ecc:orch-review pattern but for individual task review"

---

## Trigger Conditions

This skill activates **automatically after every task completion** when:
- A file is created, modified, or deleted
- A command produces output that modifies project state
- A task is marked as "completed" in the task management system
- Any code change is committed

## Review Dimensions

### 1. Correctness
- Does the implementation match the stated requirements?
- Are all acceptance criteria satisfied?
- Are edge cases handled?
- Is the logic sound and complete?

### 2. Security
- No hardcoded secrets, API keys, or credentials
- No SQL injection vulnerabilities
- No XSS or CSRF vulnerabilities
- Proper authentication/authorization checks
- Input validation and sanitization
- Secure defaults and configurations

### 3. Performance
- No N+1 query problems
- Efficient algorithms and data structures
- Appropriate caching strategies
- Database index usage
- Memory leak prevention

### 4. Maintainability
- Clear, descriptive naming conventions
- Consistent code style and formatting
- Adequate documentation and comments
- Modular, reusable components
- Low coupling, high cohesion

### 5. Test Coverage
- Unit tests for new functionality
- Integration tests for API endpoints
- Edge case coverage
- Mock external dependencies
- Test naming follows conventions

## Review Process

### Phase 1: Automated Static Analysis
```bash
# Run automatically after task completion
ruff check .                    # Python linting
mypy .                          # Type checking
bandit -r .                     # Security scanning
pytest --cov                    # Test coverage
```

### Phase 2: Semantic Review
The agent reviews:
1. **Requirements traceability** - Every requirement has implementation
2. **Error handling** - All failure paths handled gracefully
3. **Logging** - Appropriate log levels and structured logging
4. **Configuration** - No hardcoded values, proper env usage
5. **Dependencies** - Minimal, justified, up-to-date

### Phase 3: Adversarial Verification
For each finding, spawn 2 independent verifiers:
- **Verifier A**: Attempts to refute the finding
- **Verifier B**: Attempts to reproduce the issue
- Finding survives only if **both** confirm it's real

### Phase 4: Verdict & Action
```
PASSED          → No blocking issues, task approved
NEEDS_CHANGES   → Minor issues, auto-fix or quick fix required
BLOCKED         → Critical issues, task rejected, must redo
APPROVED_FOR_RELEASE → All checks passed, ready for deployment
```

## Integration with DEMON GROUP Verification Workflow

When a task is completed in the Project Management system:

```python
# Automatic trigger in ProjectService.complete_task()
async def complete_task(self, task_id, result, actual_hours):
    # 1. Mark task as completed
    task.status = "completed"
    task.verification_status = VerificationStatus.AWAITING_VERIFICATION
    
    # 2. Trigger self-review
    review_result = await self.trigger_self_review(task_id)
    
    # 3. If review fails, block verification
    if review_result.verdict in ["NEEDS_CHANGES", "BLOCKED"]:
        task.verification_status = VerificationStatus.BLOCKED
        task.error = review_result.summary
    
    # 4. Create verification task for Verification Department
    await verification_service.create_verification_from_project_task(
        project_task_id=task_id,
        verifier_id=review_result.recommended_verifier,
        assigned_by_id=review_result.reviewer_id,
        requires_second_verifier=review_result.risk_level in ["HIGH", "CRITICAL"]
    )
```

## Configuration

```yaml
# .claude/skills/task-review/config.yaml
review:
  enabled: true
  auto_fix: true
  block_on_critical: true
  block_on_high: false
  
dimensions:
  correctness:
    weight: 1.0
    required: true
  security:
    weight: 1.5
    required: true
  performance:
    weight: 0.8
    required: false
  maintainability:
    weight: 0.7
    required: false
  test_coverage:
    weight: 1.0
    required: true
    minimum: 80

adversarial:
  verifiers: 2
  consensus_threshold: 0.5  # Majority required
  timeout_seconds: 60

integrations:
  verification_department: true
  github_pr_review: true
  slack_notifications: true
```

## Output Format

```json
{
  "task_id": "uuid",
  "review_id": "uuid",
  "timestamp": "2026-01-15T10:30:00Z",
  "verdict": "PASSED",
  "risk_level": "LOW",
  "dimensions": {
    "correctness": {"score": 95, "findings": []},
    "security": {"score": 100, "findings": []},
    "performance": {"score": 88, "findings": []},
    "maintainability": {"score": 92, "findings": []},
    "test_coverage": {"score": 87, "findings": []}
  },
  "findings": [
    {
      "id": "finding-uuid",
      "dimension": "performance",
      "severity": "MEDIUM",
      "title": "Potential N+1 query in get_project_dashboard",
      "description": "The dashboard loads project members in a loop",
      "file": "app/services/project_service.py",
      "line": 704,
      "recommendation": "Use selectinload for members relationship",
      "status": "CONFIRMED",
      "auto_fixable": true
    }
  ],
  "statistics": {
    "total_findings": 1,
    "critical": 0,
    "high": 0,
    "medium": 1,
    "low": 0,
    "auto_fixed": 0
  },
  "recommended_verifier": "verifier-uuid",
  "reviewer_id": "claude-code-agent-uuid"
}
```

## Usage

### Automatic (Recommended)
Add to your CLAUDE.md or settings:
```yaml
hooks:
  post_task:
    - skill: task-review
```

### Manual Invocation
```bash
/task-review --task-id <uuid> --dimensions correctness,security,performance
```

### CI/CD Integration
```yaml
# .github/workflows/task-review.yml
- name: Task Review
  run: |
    claude-code skill task-review --task-id ${{ github.event.task_id }}
```

## Verification Department Handoff

When review completes with `AWAITING_VERIFICATION` status:

1. **Auto-assign verifier** based on:
   - Task domain (security → Victor Hayes, testing → Nadia Foster, etc.)
   - Verifier workload (least busy)
   - Risk level (HIGH/CRITICAL → requires second verifier)

2. **Create VerificationTask** with:
   - Source: "self_review"
   - Requirements checked: from review dimensions
   - Evidence: review findings, test results, static analysis output

3. **Notify Verification Department** via WebSocket/Slack

## Examples

### Example 1: API Endpoint Creation
```python
# Task: Create GET /api/v1/companies/{id}/employees endpoint
# Review checks:
# - Correctness: Returns correct data, proper pagination
# - Security: Requires employee:read permission, validates company access
# - Performance: Uses selectinload, indexes on company_id
# - Maintainability: Follows existing endpoint patterns
# - Tests: Unit test + integration test with auth
```

### Example 2: Database Migration
```python
# Task: Add organization_id to tasks table
# Review checks:
# - Correctness: FK constraint, proper indexing, nullable handling
# - Security: No data exposure, proper CASCADE/SET NULL
# - Performance: Index on organization_id, analyzed query plans
# - Maintainability: Clear migration name, reversible
# - Tests: Migration up/down test, data integrity test
```

### Example 3: Frontend Component
```typescript
// Task: Create EmployeeDirectory component
// Review checks:
# - Correctness: Displays all fields, filtering works, pagination
# - Security: No XSS, proper permission checks for actions
# - Performance: Virtualized list, memoized components
# - Maintainability: TypeScript interfaces, reusable subcomponents
# - Tests: Unit tests for filters, integration test with MSW
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Review times out | Increase `adversarial.timeout_seconds` |
| Too many false positives | Adjust dimension weights, add exclusions |
| Verifier not found | Check Verification Department staffing |
| Auto-fix breaks build | Disable `auto_fix` for specific dimensions |

## Related Skills

- `ecc:orch-review` - Multi-dimension adversarial review for PRs
- `ecc:code-review` - Local code review with PRP-style checklist
- `ecc:security-review` - Security-focused vulnerability detection
- `verification-loop` - Independent verification workflow

---

**DEMON GROUP** - *Autonomous AI Company Operating System*