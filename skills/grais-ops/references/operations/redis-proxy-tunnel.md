# Redis Proxy Tunnel Triage

Load this reference for local Grais Redis tunnel startup or failure. This is an
operator-connectivity path, not product-code diagnosis.

## Discover current handles

Read the current grais-ops instructions, startup scripts, compose configuration,
and active process state. Discover the project, zone, VM, private target, and
container connection contract there; do not reuse a dated command or address.

Keep these gates independent:

1. Docker: CLI/socket and relevant compose services are healthy.
2. Host port: the expected local Redis port has the intended listener and is
   reachable.
3. Auth/project: ADC, active account, and explicit cloud project agree.
4. SSH/IAP: the current VM/zone is reachable and troubleshoot output identifies
   IAM, network, VM, or SSH failures.
5. Container: the API container can reach the host tunnel endpoint.

Use an explicit command shape only after discovery:

    gcloud compute ssh <vm> --zone=<zone> --project=<project> \
      -- -fN -L 0.0.0.0:<local-port>:<private-host>:<redis-port>

On failure, preserve the full command and exact terminal message. Verify auth
and project, then use the provider's SSH troubleshoot mode; add IAP only when
the evidence requires it. Stop blind retries after repeated SSH failures.

Success requires both host and container proof. Do not conflate Docker recovery
with tunnel recovery, silently normalize conflicting project IDs, kill tunnel
processes, free ports, restart Docker/compose, or change cloud configuration
without explicit approval. Never print tokens, keys, or secrets.
