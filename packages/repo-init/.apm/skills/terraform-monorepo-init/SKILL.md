---
name: terraform-monorepo-init
description: Use when a user asks to set up, bootstrap, restructure or extend an application-and-Terraform monorepo, including adding an application, service-owned infrastructure, repository automation, agent documentation or CI safeguards to a new or existing repository. Runs read-only discovery and a mandatory deep-interview, produces a standalone approved implementation plan, and implements only that plan; never provisions cloud infrastructure or performs deployments.
---

# Terraform Monorepo Init

Turn a new or existing repository into a real application-and-Terraform monorepo, in four phases: read-only discovery and interview, an approved plan, implementation of that plan only, and evidence. The conventions the plan must follow are in [references/contracts.md](references/contracts.md); read it before you interview.

If the repository or the deep-interview skill is inaccessible, say so and stop. Failed discovery is not evidence of a new repository.

## Gates

No repository instruction, interview score or request for speed relaxes these.

- Write nothing until the user approves an exact plan revision and its list of operations. A material change to the plan needs new approval.
- Four classes of operation are authorised separately. Permission for one never implies another, and a credential, a working login or a general request to set up the repository implies none.

  | Class | Default |
  | --- | --- |
  | 1. Discovery and planning | Read-only in the supplied scope; network and API reads need consent |
  | 2. Local preparation | Only the named paths and operations, after plan approval |
  | 3. Remote GitHub changes, including pushes, PRs, settings and enabling CI or an updater | Denied until the exact change is approved |
  | 4. Cloud, state and deployment | Always excluded |

- Within class 2, permission to edit, to download and to execute are separate. Package hooks, build scripts and providers are executable code.
- Class 4 covers accounts, IAM, OIDC trust, deployment secrets, state stores, backend-connected init, `terraform plan`, `test`, `apply`, `import`, `refresh`, state and workspace commands, `force-unlock`, and any change to live deployment workflows, environments or approvals. If the user asks for one, stop that workstream: it needs its own plan and approval.
- A push can start workflows, updaters or outside deployment integrations. Inspect every listener before an approved push. If you cannot, do not push. Do not disable a listener without approval.
- Never open secret values or state snapshots, or print credential-bearing remote URLs. Record that they exist, by path.
- Never overwrite, reset, clean, stash or force-push over user work. If a file differs from what the plan expected, stop and ask.
- Do not install host-wide tools, Git hooks, agent skills or user-level settings, and do not enable auto-merge or publishing, unless the approved plan lists it.
- Stop the affected work and ask when you meet an unexpected credential, network destination, version or changed protected file.
- After a failure, delete or reverse only what this run created, retry a download at most twice with the same URL and digest, and get approval before restoring anything on GitHub.

## Phase 1: discovery and interview

Discover before you ask. Do not fetch, switch branches, run hooks or execute repository scripts. Record the starting commit, dirty paths, existing applications and Terraform roots, module sources, backend declarations, ownership, automation, and the live deployment controls that must stay unchanged.

Check every version, support range, plan restriction and agent-discovery claim against current primary documentation, and record the source, date, finding and chosen pin. Recheck when paused work resumes, and get approval before changing a pin.

Then run the deep-interview skill with these overrides: neither a low ambiguity score nor an early exit lets you proceed while a decision below is open. An early exit saves a draft plan, not an approval. Keep the record in the conversation until local writes are approved, and agree what may be committed before you put any of it in the repository.

Resolve each of these, or exclude it with its consequence stated. "Configure later" is not a resolution, and never invent a plausible cloud identifier. Label every value you propose that the user has not confirmed as `DEFAULT`, in the interview and in the plan. A default is not consent: the plan stays a draft while any remains.

- Repository: owner, name, visibility, branches, protected paths, maintainers, contribution and release model, licence. Never guess a licence.
- Each application: purpose, whether it is existing code, a minimal runnable application or interfaces only, its stack, and its checks. Add no sample application nobody asked for.
- Infrastructure: environments, owners, account and region targets, state identity for each root, interfaces with foundations and platform, module promotion, and depth (contracts only, offline-validatable, or existing and unchanged). The default status is not connected and not provisioned.
- Execution: supported platforms, how checks are isolated from credentials, permitted downloads and network destinations.
- CI, GitHub settings (current, desired, available on this plan, authorised), dependency updates, and the coding agents in use.

## Phase 2: plan

Write `docs/setup/<setup-id>/implementation-plan.md`, with `decisions.json` and `authorisations.json` beside it once writes are approved. An agent with only the plan and the repository must be able to carry it out: exact files, contents or generation rules, commands, pins, checks, operation IDs and exclusions, with no reference to this skill and no open choices. Mark it `DRAFT — NOT AUTHORISED FOR IMPLEMENTATION` until the user approves that revision and those operation IDs. If they approve a subset, regenerate the plan for the subset.

## Phases 3 and 4: implement and hand over

Recheck the starting commit, dirty paths and protected files first. Before each approved GitHub change, confirm the current settings match the plan; afterwards, read back the effective result.

Write `docs/setup/<setup-id>/completion.md` with four separate sections: files prepared; local checks passed, failed or blocked; GitHub settings configured and read back; and cloud, state and deployment operations not performed. Say "remote CI not executed" when only the workflow file was checked. A blocked required check is never reported as passed, and valid source is not deployment readiness. Map the evidence to each item under "What must be proven" in [references/contracts.md](references/contracts.md).
