# GPU Pool Design — volunteer/community workers

## Goal

Let independent GPU owners donate idle compute so the Estúdio can render clips without charging users per generation. This is a design proposal, not a live network.

## Important boundary

Do not split one diffusion/video model across unrelated internet GPUs and assume their VRAM combines. Consumer GPUs on different networks have variable latency and bandwidth. The reliable first design is **job-level distribution**: one worker renders one complete clip (or one independently renderable scene) on its own GPU. A film with several scenes is split into separate jobs, then assembled centrally. Multi-GPU tensor/model parallelism is a later opt-in feature for machines in the same trusted high-bandwidth cluster.

## Components

1. **Public API** — validates prompt, user session, upload size, content policy and quotas; creates a job record.
2. **Coordinator** — schedules jobs, tracks leases, worker health, supported model/version, VRAM, queue depth and estimated duration.
3. **Volunteer worker** — runs on the contributor's own machine, polls outbound over HTTPS, downloads a signed/hashed model workflow and input assets, renders locally, uploads only the result and execution metadata.
4. **Object storage** — stores references and completed clips with short-lived signed URLs and automatic expiry.
5. **Film assembler** — joins approved scene clips, music, narration and transitions after generation; never claims a clip exists until the MP4 is actually stored.

## Worker trust and privacy

- Workers initiate outbound HTTPS connections; do not require volunteers to open inbound router ports.
- A worker receives only the assets needed for its leased job.
- Never send secrets, account tokens, or unrelated user files to workers.
- Workers run pinned containers/workflows with restricted filesystem and network access; never execute arbitrary user-supplied code.
- Validate output type, size, duration, codec and basic media integrity before marking a job complete.
- Use per-worker identities, short-lived lease tokens, revocation, rate limits and audit logs.
- Offer a clear notice that reference images and prompts are sent to a community worker; provide a private/official worker route if one is later funded.
- Add abuse reporting, content policy checks and retention/deletion controls before public launch.

## Scheduling

- Match model and workflow version first, then available VRAM, disk, estimated render speed and current load.
- A lease expires if the worker disappears; the job returns to the queue.
- Retry failed jobs with bounded attempts; do not silently return a fake or cached animation.
- Prefer a worker with the exact same model version for all scenes of one character sequence when consistency matters.
- Keep a deterministic seed and character/reference package attached to each scene job.
- Store worker benchmark data, but do not treat different GPUs as equal.

## Initial rollout

1. One trusted GPU host; one ComfyUI workflow; one short test clip.
2. Add the worker-pull protocol and signed job manifests.
3. Invite 2–3 trusted volunteer machines for separate clip jobs.
4. Test failure recovery, malicious inputs, privacy, output validation and load.
5. Only then open community registration.

## What this does not solve

A volunteer pool is not guaranteed capacity: contributors can disconnect, have different GPUs, or decline work. It needs a real coordinator, storage, bandwidth and moderation. The first release should be described as community-powered beta, not unlimited or always-on.
