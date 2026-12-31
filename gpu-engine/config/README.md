# ComfyUI workflow configuration

Export a tested ComfyUI API-format workflow as `workflow.json` in this folder. Do not commit model weights or private credentials.

Set each node mapping in `.env` as `node_id.input_name`:
- `PROMPT_NODE_INPUT` — positive prompt text input (required).
- `NEGATIVE_NODE_INPUT` — negative prompt text input (optional).
- `IMAGE_NODE_INPUT` — image loader input (required when accepting reference images).
- `DURATION_SECONDS_NODE_INPUT` — optional input that accepts duration in seconds.
- `DURATION_FRAMES_NODE_INPUT` — optional frame-count input. When set, the worker calculates `round(seconds × VIDEO_FPS) + VIDEO_FRAME_OFFSET`; defaults are 24 FPS and an inclusive first frame offset of 1.
- `REQUIRE_REFERENCE_IMAGE=true` — keep enabled for this I2V workflow so a missing upload never silently animates the template's sample image. Set false only after switching to a text-to-video workflow.

The workflow must save an MP4 video file in ComfyUI output using a video output node that exposes its file under `outputs[*].videos` or `outputs[*].gifs` in the ComfyUI history response. The current worker accepts MP4 only.

## Official candidates: HunyuanVideo 1.5 Text-to-Video and Image-to-Video

Two original Comfy-Org templates are archived here:
- `hunyuanvideo15_t2v_720p.source.json` — text-only prompt to video; no reference image required.
- `hunyuanvideo15_i2v_720p.source.json` — animate a supplied still image.

Both are original ComfyUI editor workflows, not the API-format JSON consumed by the worker. Load the selected template in a current ComfyUI installation, verify all nodes and model files, run a real sample, then use ComfyUI's **Save (API Format)** to create `workflow.json`.

### Text-to-Video (T2V)

The 720p T2V source uses `CLIPTextEncode` node `44` for the positive prompt, node `93` for the negative prompt, `EmptyHunyuanVideo15Latent` node `124` for the frame count, and `SaveVideo` node `102` for H.264 output. After API-format export, verify the IDs and configure:
- `PROMPT_NODE_INPUT=44.text`
- `NEGATIVE_NODE_INPUT=93.text`
- `DURATION_FRAMES_NODE_INPUT=124.length`
- `REQUIRE_REFERENCE_IMAGE=false`
- `VIDEO_FPS=24`, `VIDEO_FRAME_OFFSET=1`

No `IMAGE_NODE_INPUT` is needed for T2V.

### Image-to-Video (I2V)

The official Comfy-Org 720p I2V template is archived here as `hunyuanvideo15_i2v_720p.source.json`. It is the original ComfyUI editor workflow, not the API-format JSON consumed by the worker. Load it in a current ComfyUI installation, verify all nodes and model files, run a real sample, then use ComfyUI's **Save (API Format)** to create `workflow.json`.

The official template includes a 720p image-to-video path using:
- `hunyuanvideo1.5_720p_i2v_fp16.safetensors` diffusion model.
- Qwen 2.5 VL and ByT5 text encoders.
- SigCLIP vision encoder and HunyuanVideo 1.5 VAE.
- A native HunyuanVideo 1.5 image-to-video node and MP4-capable video output path.

The source template also contains an optional, disabled 1080p super-resolution branch. Keep that branch disabled for the first integration test to reduce GPU memory requirements. The 720p I2V diffusion weights are approximately 15.5 GB, with additional encoder and VAE files; this is still a large GPU workload and must only be assigned to a machine whose VRAM, RAM, storage and compatible ComfyUI version have been checked.

For the I2V source graph, the relevant editor nodes are positive prompt `44` (`text`), negative prompt `93` (`text`), image loader `80` (`image`), image-to-video node `78` (`length` in frames), and MP4 output node `102`. These are inspection hints only: after exporting API format, verify the actual node IDs and input names before configuring `PROMPT_NODE_INPUT=44.text`, `NEGATIVE_NODE_INPUT=93.text`, `IMAGE_NODE_INPUT=80.image`, and `DURATION_FRAMES_NODE_INPUT=78.length`. Set `VIDEO_FPS=24`, `VIDEO_FRAME_OFFSET=1`, and `REQUIRE_REFERENCE_IMAGE=true`. Do not mark the integration as validated until the API-format workflow has been executed on a compatible GPU and a generated MP4 has been uploaded through the coordinator.

Official references:
- Workflow template: https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_hunyuan_video_1.5_720p_i2v.json
- Model and setup notes: https://github.com/Tencent-Hunyuan/HunyuanVideo-1.5/blob/main/ComfyUI/README.md
