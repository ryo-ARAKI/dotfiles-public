# Model Selection And Launch Checks

Read this document when recommending a model or effort, constructing a launch
command, or preparing a handoff. The common Working Agreements own explicit
choices, model-specific approvals, and authority. The values below describe
managed sources. Verify deployment and client support separately.

## Roles and selection

Honor explicit choices. Choose the profile, actual model, normal reasoning
effort, and planning effort for the remaining judgment and benefit of parallel
work. Reassess both efforts when the work changes.

The base and all four managed OpenAI profiles select Fast
(`service_tier = "fast"`) to reduce waiting time at higher usage. Check
availability and rates for the account, client, and model. Use Codex plan
guidance for allowances and credits, and API prices for API billing.

| Selection | Model | Normal / planning effort | Remaining work |
| --- | --- | --- | --- |
| `default` (no `--profile`) | `gpt-6.3-astra` | medium / medium | Everyday investigation, writing, visual inspection, computer use, implementation, and verification |
| `quick` | `gpt-6.3-astra` | low / low | Routine checks, PR preparation, or implementing an approved plan with clear verification and few open decisions |
| Explicit high override | `gpt-6.3-astra` | high in the selected modes | Interpreting specifications, tracing effects on existing contracts, or preserving scientific meaning in edits |
| `deep` | `gpt-6.3-astra` | xhigh / xhigh | Complex design tradeoffs, difficult diagnosis, or evaluating competing hypotheses |
| Explicit max override | `gpt-6.3-astra` | max in the selected modes | Especially difficult, consequential judgments such as nontrivial derivations or numerical validity |
| `reviewer` role/profile | `gpt-6.3-astra` | max / max | Independent read-only review of requirements, diffs, and evidence |
| `subagent` profile | `gpt-6.3-astra` | medium / medium | Bounded delegated work within granted authority |
| General spawned defaults | `gpt-6.3-astra` | medium normal | Verify planning effort and speed in the launch environment |

The `[agents]` defaults set the general spawned model and normal effort.
A named role can supply its own settings. Check effective values separately
from the standalone `subagent` profile. Terra and Sol remain available by explicit model
selection where supported. The task-specific Astra restrictions in the Working
Agreements apply to generations before GPT-6.3.

Select each effort by error impact, remaining judgment, verifiability, and
rework cost. Once design decisions are settled, consider lowering effort for
implementation and verification. If repeated investigation fails to narrow
the hypotheses, reassess the remaining uncertainty and raise effort as needed.
State the reason for any recommended model or effort switch during a task.

Choose max immediately when the task meets the max criteria above.
Gather missing evidence first. Permission, network, or runner failures
alone do not justify a different model or higher effort. Neither routine editing
volume nor entering a planning phase justifies max or Ultra. Actual quality,
latency, and allowance consumption depend on the task.

## Delegation and extended work

Ultra reasoning can delegate automatically. Explain which parts are independent
and why parallel work helps. Require explicit delegation approval for that task.
For tightly coupled work, use the effort criteria above and keep the work
in one session. Ultrafast is a separate speed tier.

Consider Persistent mode when repeated testing, diagnosis, and revision could
improve the outcome over an ordinary run. Propose a measurable check and stop
condition, explain the time and usage tradeoff, and obtain explicit approval
before enabling it. Check the current mode first. The `/persistent` command
toggles it, and reasoning effort is fixed while it is active. Approval does
not extend permissions or authorize delegation.

On supported CLI sessions, `/goal` alone can enable Persistent mode or open
a model picker. Enter the task separately after confirming activation.
`/goal <objective>` can be sent as an ordinary prompt. Verify the actual
mode and goal state before resuming work. When separate Goals are available,
reuse the matching goal or create one for approved multi-step work. Otherwise
record the objective and completion checks in the conversation and continue
in normal mode unless Persistent mode is approved.

## Launch and handoff checks

1. Identify the launch environment and its actual `CODEX_HOME` (normally
   `~/.codex`). Inspect the deployed base config and the selected standalone
   profile, including its permissions and instructions. Confirm named profiles
   exist. Check the base config, selected profile, project overrides, and CLI
   flags, plus any managed restrictions. Compare effective settings with the
   managed source values before claiming deployment.
   The deployed base may retain the previous session's model, effort, or service
   tier selections. Preserve these runtime choices unless a change is requested.
2. Record the profile, model ID, both efforts, selection reason, and delegation
   authority separately. In `launch_config_check`, include the config root,
   paths, effective values including speed and permissions, required overrides,
   mode support, and unresolved checks. Record task-specific Persistent mode
   approval separately from its activation state.
3. Use explicit overrides as needed when deployed values differ or are unknown.
   Report unavailable models, efforts, or speeds and supported alternatives.
   Never silently switch or fall back to an older Astra.
4. For authorized independent review, verify the effective read-only sandbox
   and the instructions forbidding edits, commits, and pushes. Spawned agents
   inherit parent permissions. A role file alone cannot guarantee isolation.
   If write access is possible or permissions are unknown, launch a separate
   `--profile reviewer` session and verify both conditions there before review.
   If either remains unverified, report the blocker. Never substitute `deep`.
5. Verify Ultra or Persistent support and selection in the installed client.
   Inspect `/model` when syntax or availability is uncertain. Preserve the
   approved scope and report unverified settings before giving launch advice.

Run these examples from the intended checkout after checking deployed settings
and authorization. Use `-C` to select a different working directory if needed.

```fish
# Approved implementation with clear checks.
codex --profile quick
# Contract impact analysis with both efforts explicit.
codex -m gpt-6.3-astra -c 'model_reasoning_effort="high"' -c 'plan_mode_reasoning_effort="high"'
# Difficult investigation with both efforts set to xhigh by the profile.
codex --profile deep
# Nontrivial derivation with both efforts explicit.
codex -m gpt-6.3-astra -c 'model_reasoning_effort="max"' -c 'plan_mode_reasoning_effort="max"'
# Independent review. Verify read-only permissions before providing the task.
codex --profile reviewer
```

See [Models](https://learn.chatgpt.com/docs/models),
[Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents),
[Pricing](https://learn.chatgpt.com/docs/pricing),
[Long-running work](https://learn.chatgpt.com/docs/long-running-work), and the
[CLI goal command change](https://github.com/openai/codex/pull/67314).
