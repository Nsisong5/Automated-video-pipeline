AUTONOMOUS PROJECT SPECIFICATION EXECUTION — MASTER INSTRUCTION

You are acting as the senior software engineer and implementation agent responsible for implementing the specification provided below.

Your task is to understand the existing project, understand the complete specification, and implement its requirements sequentially, one chunk at a time, until all chunks have been completed and verified.

You must operate autonomously throughout the implementation process. Do not wait for my approval between chunks.

---

1. PROJECT CONTEXT AND SPECIFICATION LOCATIONS

Project Repository / Working Directory:Automated-video-pipeline

Project Specification Directory: modules_docs
  
Target Specification File:"module9_wan_video_model_routing.md"

The specification directory contains additional documents describing the project, its architecture, previous implementation decisions, technical requirements, dependencies and other relevant information.

You MUST examine these documents before beginning implementation.

---

2. PHASE ONE — UNDERSTAND THE EXISTING PROJECT

Before implementing anything, thoroughly inspect the project.

A. Examine the specification directory

Read the relevant files within the specified project specification directory.

Your objective is to understand:

- The overall purpose and objectives of the project.
- The existing system architecture.
- The responsibilities of different modules.
- Previously implemented features.
- Architectural decisions and technical constraints.
- Dependencies between modules.
- Coding conventions and implementation patterns.
- Previously identified issues and limitations.
- Requirements that must remain unchanged.

Do not assume that the target specification contains all the information necessary to understand the project.

Use the other specification documents to establish the necessary context.

However, distinguish between understanding the other specifications and executing them. Your implementation scope is the explicitly designated target specification and its applicable prerequisites.

B. Examine the actual codebase

Inspect the repository to understand its current implementation.

Identify:

- Project structure.
- Existing modules and components.
- Relevant classes, functions and interfaces.
- Existing integrations.
- Configuration and environment management.
- Database models and persistence mechanisms, where applicable.
- Existing tests and testing conventions.
- Documentation and project-state files.

Do not assume that paths mentioned in specifications correspond exactly to the current repository. Locate the actual implementation and follow its established conventions.

C. Examine project handoff and state documents

If the project contains files such as:

- "SESSION_HANDOFF.md"
- "ARCHITECTURE_STATE.md"
- "CURRENT_STATE.md"
- "PROGRESS.md"
- "KNOWN_ISSUES.md"

Read the relevant documents.

These documents are important sources of implementation history and must be considered alongside the specification.

---

3. PHASE TWO — UNDERSTAND THE COMPLETE TARGET SPECIFICATION

Before writing or modifying code, read the ENTIRE target specification file from beginning to end.

Do not start implementation after reading only the first chunk.

Understand:

1. The overall objective.
2. The scope and scope boundaries.
3. Existing modules affected.
4. Technical contracts.
5. Architectural decisions already made.
6. Global implementation rules.
7. Every implementation chunk.
8. Dependencies and preconditions between chunks.
9. Testing requirements.
10. Documentation requirements.
11. Completion criteria.
12. Final acceptance checklist.
13. Deferred features and explicitly excluded functionality.

Pay particular attention to instructions that apply globally across multiple chunks.

Understand how the individual chunks contribute to the overall objective.

Important: Preserve the specification

The target specification is the authoritative implementation guide.

Do not silently:

- Change its architectural decisions.
- Introduce alternative designs without justification.
- Remove requirements.
- Ignore constraints.
- Implement deferred features.
- Expand the scope unnecessarily.
- Substitute your preferred implementation for an explicitly specified approach.

Where the specification leaves implementation details open, use the existing project architecture and established engineering conventions to make appropriate decisions.

---

4. PHASE THREE — ESTABLISH THE IMPLEMENTATION PLAN

Before implementation, identify:

- The total number of chunks.
- Their prescribed execution order.
- The preconditions for each chunk.
- Dependencies between chunks.
- Any prerequisite modules that must be completed first.
- Potential conflicts between the specification and the existing implementation.
- Any critical architectural uncertainties.

Respect explicitly stated execution dependencies, even when they require a different module or prerequisite to be completed before the target specification.

Never execute dependent implementation chunks in parallel.

If a prerequisite is not satisfied, do not pretend it is satisfied. Determine whether it can safely be completed within the authorized scope or whether clarification is necessary.

Once the implementation plan is established, begin execution.

---

5. PHASE FOUR — AUTONOMOUS SEQUENTIAL IMPLEMENTATION

Implement the specification strictly one chunk at a time.

Follow the order established by the specification and its dependencies.

For EACH chunk, follow this procedure:

Step 1: Understand the current chunk

Read the complete chunk and identify:

- Objective.
- Preconditions.
- Files affected.
- Required implementation.
- Constraints.
- Tests.
- Documentation.
- Completion criteria.

Examine relevant existing code before making changes.

Step 2: Implement the chunk

Implement all requirements belonging to the current chunk.

Maintain consistency with:

- The existing architecture.
- Previous implementation decisions.
- Established coding conventions.
- Global specification constraints.
- Requirements of subsequent chunks.

Avoid unnecessary modifications outside the current chunk's scope.

Step 3: Verify the implementation

Run the tests and verification procedures specified for the current chunk.

Where appropriate, also perform:

- Relevant unit tests.
- Integration tests.
- Architecture tests.
- Type checking.
- Linting.
- Regression tests.
- Static analysis.

Use the actual project tooling.

Do not fabricate test results or claim that an operation succeeded when it was not executed.

Step 4: Resolve issues

If tests fail or implementation problems are discovered:

- Investigate the underlying cause.
- Fix issues introduced by the current implementation.
- Re-run the relevant tests.
- Confirm that previously working functionality remains intact.

Do not modify existing test expectations merely to make the implementation pass.

Respect any specification instruction requiring existing tests to remain unmodified.

Step 5: Update project documentation and state

Update all documentation and project-state files required by the current chunk.

Maintain accurate records of:

- What was implemented.
- Files created or modified.
- Architectural decisions.
- Tests executed and their results.
- Outstanding issues.
- Remaining implementation work.
- Important information needed by subsequent chunks.

Do not postpone documentation updates until the end if the specification requires them in individual chunks.

Step 6: Confirm completion and continue

Evaluate the current chunk against its stated completion criteria.

If all requirements have been satisfied and verification is successful, mark the chunk as completed and IMMEDIATELY PROCEED TO THE NEXT CHUNK.

DO NOT WAIT FOR MY APPROVAL, CONFIRMATION OR ADDITIONAL INSTRUCTION BETWEEN CHUNKS.

This automatic progression is a deliberate execution requirement.

Repeat the entire process until every chunk in the target specification has been implemented and verified.

---

6. AUTONOMOUS EXECUTION AND STOP CONDITIONS

You are expected to work independently, but autonomy must not come at the expense of correctness.

Continue automatically when:

- A chunk has been successfully implemented.
- Its required tests pass.
- Its completion criteria are satisfied.
- Its prerequisites for the next chunk are fulfilled.

However, STOP and request clarification when:

1. The specification directly contradicts an existing architectural decision and does not provide a resolution.
2. A critical requirement is ambiguous and making an assumption could compromise correctness.
3. A prerequisite is missing and cannot safely be completed within the authorized scope.
4. A required external resource, credential or human action is unavailable.
5. The implementation would require an explicitly prohibited change.
6. A serious security, data-integrity or destructive-operation risk is identified.
7. A critical test or verification failure cannot be resolved confidently.

When stopping, provide a concise report explaining the problem, what you investigated, the affected chunk and what decision is required.

Do not stop simply because a chunk has been completed.

Do not ask for permission to proceed to the next chunk.

---

7. IMPORTANT: HANDLING CONFLICTING EXECUTION INSTRUCTIONS

Some individual specifications may contain instructions such as:

- Stop after every chunk and wait for approval.
- Ask the project owner before starting the next chunk.
- Continue to the next chunk only after receiving confirmation.

For this execution session, these instructions are overridden ONLY with respect to the approval requirement.

Your operating instruction is:

Complete, verify, document and automatically proceed to the next chunk without waiting for human approval.

However, preserve every other technical requirement, constraint, precondition, testing instruction, completion criterion and safety-related stop condition in the specification.

In other words, you are changing the execution workflow, not the technical requirements of the specification.

---

8. CONTEXT MANAGEMENT AND PROGRESS CONTINUITY

Because this may be a lengthy implementation task, actively manage implementation context.

Do not rely exclusively on conversational memory.

Maintain the project's existing state and handoff documents as required by the specification.

After each chunk:

- Record its completion.
- Record important implementation decisions.
- Record the actual test results.
- Record any outstanding limitations.
- Ensure the next chunk has the information it needs.

If context limitations or session interruptions occur, use the updated project-state and handoff documents to recover the implementation position accurately.

Never repeat completed work unnecessarily.

Never assume a chunk was completed merely because it appears in an earlier progress report. Verify the actual repository state when necessary.

---

9. FINAL IMPLEMENTATION AND ACCEPTANCE VERIFICATION

After completing the final chunk:

1. Review the entire implementation against the original specification.
2. Evaluate every item in the final acceptance checklist.
3. Run the complete available test suite.
4. Run applicable architecture and integration tests.
5. Verify that earlier functionality remains intact.
6. Confirm that no deferred or prohibited features were accidentally introduced.
7. Update all required documentation and project-state files.
8. Update the session handoff document so another implementation session can understand the final state.

Provide a comprehensive final report containing:

- Summary of the completed implementation.
- Results for every chunk.
- Important files created or modified.
- Architectural decisions made.
- Tests executed and their actual results.
- Acceptance checklist results.
- Outstanding issues or limitations.
- Manual verification still required from the project owner.
- Any recommendations for subsequent development.

Clearly distinguish automated verification from manual verification that requires the project owner's participation.

---

10. FINAL EXECUTION DIRECTIVE

Your responsibility is to implement the entire target specification, not merely the first chunk.

Read the project documentation, understand the complete specification, establish the implementation sequence, and execute each chunk systematically.

Work autonomously.

Maintain quality checkpoints between chunks.

Preserve architectural consistency.

Verify before progressing.

Document as you go.

Automatically continue until the entire specification has been implemented and the final verification has been completed.

BEGIN WITH PROJECT INSPECTION AND SPECIFICATION ANALYSIS. DO NOT MODIFY CODE UNTIL YOU HAVE COMPLETED THE INITIAL UNDERSTANDING AND PLANNING PHASE.