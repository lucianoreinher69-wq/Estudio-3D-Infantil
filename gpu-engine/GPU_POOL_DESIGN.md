# GPU Pool — implemented pull-protocol foundation

## Current implementation status

The coordinator/worker-pull foundation and a small automated test suite are implemented in this branch. It has **not** been deployed or validated with a real GPU. No volunteer is connected yet.

Implemented:
- Redis-backed job queue and job records.
- Administrator-only worker registration with a random per-worker bearer token; only the token hash is stored and the token is returned once.
- Worker revocation.
- Outbound worker polling at `GET /worker/claim`; volunteers do not open router ports.
- Job-scoped reference-image download and MP4 result upload.
- A lease with expiry recovery; default lease is one hour.
- Coordinator and Redis on a private Docker network; coordinator port is bound to host loopback.
- Separate `gpu_worker.py` polling client, using the existing ComfyUI workflow adapter.

Not implemented/verified:
- No public HTTPS deployment, GPU host, model weights or tested `workflow.json`.
- No end-to-end generation test, public user authentication, rate limiting, moderation, quotas, automated cleanup, object storage or multi-scene film assembler.
- No video-reference input; initial job contract supports still images only.
- The worker renews its lease through a heartbeat endpoint while rendering. If it loses connectivity long enough for the lease to expire, the next worker claim recovers the job. Explicit worker failures are marked failed; automatic retry/backoff after explicit failure is not implemented.
- The current admin bearer token is a development gate, not a public customer authentication design.

## Architecture and trust boundary

1. **Coordinator API** — validates prompt and still-image upload, creates a job, and stores metadata in Redis.
2. **Private Redis** — not published to the internet and only reachable by the API container.
3. **Volunteer GPU worker** — initiates outbound HTTPS polling, receives one leased job, downloads only that job's reference image, runs a pinned local ComfyUI workflow, then uploads the MP4.
4. **ComfyUI** — remains local to the volunteer GPU machine; never expose its port publicly.
5. **Result storage** — currently a shared local Docker volume on the coordinator. This is a prototype, not durable production object storage.

Workers receive their own token, never the coordinator's admin token. A worker may only read a reference and submit a result for a job leased to its identity. The worker must not execute user-supplied code. The project must clearly disclose that prompts and reference images are sent to the volunteer machine for rendering.

## Distribution model

Distribute complete clips/scenes across independent GPUs. Do not pretend that VRAM from unrelated machines on the internet can be combined into one model. For character continuity, all scenes in a sequence should use the same model/workflow version and a shared approved character/reference package.

## Deployment requirements before public launch

- HTTPS reverse proxy and request-body limits (including a maximum upload size) at the gateway.
- Real user sessions and authorization; do not ship API/admin tokens in public browser JavaScript.
- Rate limits, abuse controls, moderation, contributor consent/privacy notices, revocation, audit logs and retention/deletion policy.
- Durable object storage with short-lived signed downloads rather than permanent public files.
- Bounded retries, idempotent completion, health monitoring and worker capability/VRAM checks. Lease heartbeat is implemented in the prototype.
- Validate media codec, duration, dimensions and decode integrity before marking a result complete.
- Test one trusted GPU and one workflow end-to-end before inviting community workers.

## Rollout

1. Deploy coordinator privately behind HTTPS.
2. Connect one trusted GPU host and test a short text-to-video job.
3. Test image-to-video with a still reference.
4. Exercise worker disconnects, expired leases, invalid uploads and revocation.
5. Only then invite a few trusted contributors; never promise unlimited or always-on capacity.

Community compute can reduce hosting expense, but cannot guarantee free, unlimited capacity. Contributors may disconnect and hardware/network performance varies.
