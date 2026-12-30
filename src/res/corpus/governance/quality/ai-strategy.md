# Evaluate model and agent behavior

Draft for review.

When proposing or changing model use, tool selection, prompts or context policy, identify the task, expected evidence and deterministic alternatives. Specify tool limits, available context, context selection and truncation, uncertainty signals and fallback behavior. Explain how to audit which instructions and inputs were used.

Keep project instructions for agents in the consuming project’s designated Project Memory. Human guides may supply shared commands or facts. Verify that changing a human guide alone cannot grant permission or remove a required check.

Keep each rule with one owner. Link to it at the decision point, naming the trigger, action and stop condition. When shortening instructions, replay the task and its nearest alternative with only the intended context. Check what the agent actually reads, decides and leaves untouched. Exercise one realistic failure that challenges the expected reliability. Record evidence, safeguards, a rejected alternative and its cost. Block progression if recovery or handling of uncertain results is undefined. Escalate a material reliability limit to the product owner.
