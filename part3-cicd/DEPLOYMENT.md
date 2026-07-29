# Deployment and Operations

This document covers best practices for securely deploying this agent pipeline, managing secrets, and handling production incidents.

## Secrets and API Key Management

Agent workflows often rely on highly privileged API keys (e.g., OpenAI API, database credentials). It is critical that these are never exposed.

1. **GitHub Actions Secrets**: 
   - We use `${{ secrets.API_KEY }}` in the workflow file. Keys are injected as environment variables (e.g., `env: API_KEY: ${{ secrets.API_KEY }}`) directly into the runner.
   - **Never hardcode** secrets in source code, default arguments, or configuration files.
2. **Environment Variable Injection**: 
   - The application code should rely purely on `os.getenv('API_KEY')` or a configuration library like `pydantic-settings`.
3. **Least-Privilege Scoping**:
   - API keys should have the narrowest possible scope. A key used by a read-only agent should not have database write permissions.
   - Service accounts used for deployment should only have permissions to deploy to the specific staging/production service, not full administrative access.
4. **Secret Rotation**:
   - Establish an automated rotation policy (e.g., 90 days) for all API keys.
   - For compromised keys, immediate revocation on the provider side is required before deploying a new key.

## Rollback Plan (First 5 Minutes)

If a deployment breaks production (e.g., the new agent pipeline starts failing heavily or sending malformed data), time is of the essence. Follow this checklist for the first 5 minutes:

1. **Minute 0-1: Acknowledge and Verify**
   - Acknowledge the alert (e.g., PagerDuty, Slack).
   - Check the /health endpoint or synthetic monitoring to confirm the outage is real and isolated to the recent deployment.
2. **Minute 1-2: Mitigate via Rollback**
   - **DO NOT debug the root cause yet.** The priority is restoring service.
   - If using a PaaS (Render, Vercel, Fly.io), use the platform UI/CLI to instantly rollback to the last known-good deployment.
   - If deploying via Git, run: 
     ```bash
     git revert <bad_commit_hash>
     git push origin main
     ```
     This triggers the CI/CD pipeline to deploy the reverted, stable code.
3. **Minute 3-4: Communication**
   - Post an update in the incident response channel: "Rollback initiated. Awaiting deployment of previous stable version."
   - If the outage affects customers directly, update the public Status Page (e.g., "Investigating degraded performance in Agent API").
4. **Minute 5: Verification of Mitigation**
   - Monitor the logs and /health endpoint to verify the rollback succeeded and error rates have returned to baseline.
   - *Once stable*, begin root-cause analysis on the bad commit using the observability setup outlined in the Debugging Walkthrough.
