---
name: project-enhancement-tangents
description: Use when the user asks "Any tangents we need to go on to aid the development?" or asks whether there are useful side quests, improvements, cleanups, refactors, tests, docs, automation, or project-enhancing opportunities related to the current coding task.
---

# Project Enhancement Tangents

## Purpose

When triggered, help the user identify worthwhile development tangents that could improve the current project without derailing the main task.

The goal is not to brainstorm endlessly. The goal is to surface practical, high-leverage improvements that are relevant to the current work, easy to evaluate, and useful for the project’s long-term quality.

## Trigger Phrases

Activate this skill when the user says something like:

- "Any tangents we need to go on to aid the development?"
- "Any useful side quests?"
- "What else should we improve while we are here?"
- "Are there related improvements worth doing?"
- "Anything we should clean up before moving on?"
- "Any project enhancements you recommend?"
- "What would make this project better?"
- "Any dev tangents?"

## Core Behavior

When this skill is triggered:

1. Re-anchor on the current task or project goal.
2. Inspect the surrounding project context if available.
3. Identify useful tangents that are directly related to the current work.
4. Rank the suggestions by development value.
5. Keep the list focused and actionable.
6. Do not implement tangents automatically unless the user explicitly asks.
7. Protect the user from scope creep by clearly separating:
   - worth doing now
   - worth capturing for later
   - probably not worth doing

## What Counts as a Good Tangent

A good tangent should usually satisfy at least two of these:

- Improves maintainability
- Reduces future bugs
- Makes the current feature easier to complete
- Improves developer experience
- Adds missing tests around code being touched
- Simplifies confusing code
- Removes duplication
- Documents non-obvious behavior
- Improves reliability, observability, or error handling
- Fixes an adjacent bug discovered during the current work
- Reduces setup friction
- Improves build, lint, test, or CI workflows
- Clarifies architecture
- Improves performance in a relevant area
- Improves security or data handling
- Improves user experience in the area being modified

## What Does Not Count as a Good Tangent

Avoid suggesting tangents that are:

- Only loosely related to the current work
- Large rewrites without strong justification
- Based on personal preference alone
- Likely to delay the main task significantly
- Speculative optimizations
- Unrelated dependency churn
- Cosmetic-only changes unless the project is currently focused on UI polish
- Architectural overhauls without clear evidence
- Tasks that require product decisions the user has not provided

## Discovery Checklist

When possible, look at:

- The current files being edited
- Nearby tests
- README or setup documentation
- Package/build configuration
- CI configuration
- Error handling patterns
- Existing TODO/FIXME comments
- Type definitions or schemas
- API boundaries
- Repeated patterns
- Recently introduced complexity
- Missing validation
- Missing edge-case coverage
- Developer workflow friction

Do not over-inspect the repository unless the user clearly wants a deeper review.

## Ranking Criteria

Rank each tangent using practical judgment:

- **Impact:** How much would this improve the project?
- **Relevance:** How closely is it connected to the current work?
- **Effort:** How much work would it take?
- **Risk:** Could this destabilize the current task?
- **Timing:** Is this easier to do now than later?

Prefer small, high-confidence improvements over large speculative ones.

## Response Format

Use this structure:

```md
## Useful tangents

### 1. <Most valuable tangent>
**Why it helps:** <brief explanation>  
**Effort:** Small / Medium / Large  
**Risk:** Low / Medium / High  
**Do now or later:** Do now / Capture for later / Skip for now  
**Suggested next step:** <concrete action>

### 2. <Second tangent>
...

### 3. <Third tangent>
...

## My recommendation

<One clear recommendation about which tangent, if any, is worth doing now.>
```
