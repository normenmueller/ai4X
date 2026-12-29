# Evaluate model and agent behavior

Draft for review.

When proposing or changing model use, tool selection, prompts or context policy, identify the task, expected evidence and deterministic alternatives. Specify tool limits, available context, context selection and truncation, uncertainty signals and fallback behavior. Explain how to audit which instructions and inputs were used.

Keep project instructions for agents in the consuming project’s designated Project Memory. Human guides may supply shared commands or facts. Verify that changing a human guide alone cannot grant permission or remove a required check.

Give agents a direct reference to the applicable quality contract at the point of use. Make the action and stop condition explicit there. Before shortening a critical instruction, test that the agent still follows it. Exercise one realistic failure that challenges the expected reliability. Record evidence, safeguards, a rejected alternative and its cost. Block progression if recovery or handling of uncertain results is undefined. Escalate a material reliability limit to the product owner.
