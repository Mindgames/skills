# Provider Notes

## Choice

Use AgentMail for agent-native email because it supports programmatic inboxes, send/receive, threads, drafts, attachments, WebSockets/webhooks, an official AgentSkills skill, and a hosted MCP server.

Do not use Resend for agent alerts. The goal is an agent-native sender with inbox/thread support, not a generic transactional-email fallback.

Avoid browser-driven Gmail for alerts. It is brittle, session-dependent, and hard to make safe for autonomous urgent notifications.

## AgentMail Evidence

- AgentMail describes itself as an API platform for giving AI agents inboxes to send, receive, and act on email: https://docs.agentmail.to/introduction
- The official AgentMail skill is available in AgentSkills format and supports Codex-compatible agents: https://docs.agentmail.to/integrations/skills
- AgentMail exposes a hosted MCP server with tools including `send_message`: https://docs.agentmail.to/integrations/mcp
- The REST send endpoint is `POST https://api.agentmail.to/v0/inboxes/:inbox_id/messages/send`: https://docs.agentmail.to/api-reference/inboxes/messages/send
- AgentMail pricing currently lists a free tier with 3 inboxes, 3,000 emails/month, and 100 emails/day: https://www.agentmail.to/pricing

## Configuration Rule

Keep provider keys outside git. Prefer `~/.codex/agent-email-alert.env` with `chmod 600`, or set AgentMail environment variables in the calling automation runtime.
