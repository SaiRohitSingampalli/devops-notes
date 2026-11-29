# Runbook — Exposed credential or workload identity

**Trigger:** a secret is committed, logged, disclosed, or observed in unauthorized use.

1. Identify the credential, owner, permissions, validity, and likely exposure window without re-posting the secret.
2. Revoke or rotate the affected authority using the established incident process; account for service continuity.
3. Investigate use in audit logs and identify affected resources, sessions, derived credentials, and artifacts.
4. Contain the source of exposure: workflow, application, runner, repository, or logging path.
5. Deliver replacement access through a trusted path and verify consumers have adopted it.
6. Remove exposed copies where appropriate while preserving necessary incident evidence securely.
7. Review related trust policies and permissions; one credential rotation may not remove persistence or broader compromise.

**Escalate:** privileged/organization access, customer-data exposure, signing/publishing authority, or unknown scope. Engage the relevant security and service owners.

**Completion:** old authority unusable, intended service restored, audit reviewed, exposure path corrected, and residual risk explicitly owned.
