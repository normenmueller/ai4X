# Who moved the Story to Ready?

Imagine two Stories side by side on the ai4X board. Both show **Ready**. Can Gertrud start work on either one?

| What GitHub records | What Gertrud can conclude |
| --- | --- |
| The Product Owner personally moved the Story from Refinement to Ready. | The move authorizes the agreed implementation. Check the scope and dependencies before starting. |
| An agent moved the Story after reading a comment saying “Ready”. | The required personal move is missing. Leave the Story untouched. |
| Only another board’s history is available, or the relevant event is missing. | The decision is unverified. Stop and explain which evidence is missing. |

The [offline checker](../../../.ai4x/utl/check_policy.py) validates the [rule and accounts](../../../.ai4x/governance/work-authority.json). The [Ready reader](../../../.ai4x/utl/check_ready.py) checks what GitHub recorded. Immediately before a Story start, follow the [start instructions](../../../.ai4x/governance/work-authority.md#start-a-story) and pass the Issue number as digits, for example `python -B .ai4x/utl/check_ready.py 256`.

For [Story #256](https://github.com/normenmueller/ai4X/issues/256), GitHub recorded the PO moving the item from Refinement to Ready at 23:50:11 UTC on 22 December 2026. Gertrud then moved it to In progress. The original decision remains in the history. Checking the Story again at that point correctly refuses a second start.

The reader checks the open Story and board, then follows the latest status event back to the current membership. Removing and adding an Issue creates a new membership. A previous decision cannot carry over. The reader pages through history and stops if labels or board memberships exceed its single page of 100 each. A positive result requires two matching observations of the board item and its status history back to the latest addition. GitHub reports the acting account and whether a workflow automated the move. Those fields cannot prove who operated an account. Stop if delegation is known or the evidence is unclear.

GitHub can record the board item and its addition in different seconds. The reader accepts a one-second delay only when the same GitHub project bot created the item, added it and set its first status to Inbox or, historically, Backlog. The addition and initial status must share a timestamp. This cross-check concerns board membership only. The personal Ready decision still requires its own evidence.

| Exit | Result | Next action |
| --- | --- | --- |
| 0 | Matching GitHub evidence, including separate board item and event IDs, account, time, stages and automation flag | Check scope, dependencies and any contrary evidence before acting. |
| 1 | Observed state or transition fails the rule | Leave the Story untouched. |
| 2 | Invalid input, missing access, incomplete or conflicting evidence | Report the gap and stop. |

For an Issue admitted from Inbox, the reader also checks the [earlier admission](../../../.ai4x/governance/work-authority.md#capture-and-admit-an-issue) and the structure of its PO summary. People assess whether that summary explains the outcome. The reader never changes GitHub or saves a decision. A greeting does not invoke it. Run the synthetic cases with `python -B utl/repository/tst/test-ready.py` in the same environment.

See also [how ai4X stores rules and evidence](structured-data.md).
