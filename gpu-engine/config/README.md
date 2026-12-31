# ComfyUI workflow configuration

Export a tested ComfyUI API-format workflow as `workflow.json` in this folder. Do not commit model weights or private credentials.

Set each node mapping in `.env` as `node_id.input_name`:
- `PROMPT_NODE_INPUT` — positive prompt text input (required).
- `NEGATIVE_NODE_INPUT` — negative prompt text input (optional).
- `IMAGE_NODE_INPUT` — image loader input (required when accepting reference images).
- `DURATION_SECONDS_NODE_INPUT` — optional input that accepts duration in seconds. Leave blank if the workflow uses frames or another unit; those require a model-specific conversion.

The workflow must save an MP4 video file in ComfyUI output using a video output node that exposes its file under `outputs[*].videos` or `outputs[*].gifs` in the ComfyUI history response. The current worker accepts MP4 only.

## Official first candidate: HunyuanVideo 1.5 Image-to-Video

The official Comfy-Org 720p I2V template is archived here as `hunyuanvideo15_i2v_720p.source.json`. It is the original ComfyUI editor workflow, not the API-format JSON consumed by the worker. Load it in a current ComfyUI installation, verify all nodes and model files, run a real sample, then use ComfyUI's **Save (API Format)** to create `workflow.json`.

The official template includes a 720p image-to-video path using:
- `hunyuanvideo1.5_720p_i2v_fp16.safetensors` diffusion model.
- Qwen 2.5 VL and ByT5 text encoders.
- SigCLIP vision encoder and HunyuanVideo 1.5 VAE.
- A native HunyuanVideo 1.5 image-to-video node and MP4-capable video output path.

The source template also contains an optional, disabled 1080p super-resolution branch. Keep that branch disabled for the first integration test to reduce GPU memory requirements. The 720p I2V diffusion weights are approximately 15.5 GB, with additional encoder and VAE files; this is still a large GPU workload and must only be assigned to a machine whose VRAM, RAM, storage and compatible ComfyUI version have been checked.

After exporting API format, inspect the actual node IDs and input names and set the environment mappings above. The source editor node IDs are not guaranteed to match API-format node IDs. Do not guess them or mark the integration as validated until a generated MP4 has been uploaded through the coordinator.

Official references:
- Workflow template: https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_hunyuan_video_1.5_720p_i2v.json
- Model and setup notes: https://github.com/Tencent-Hunyuan/HunyuanVideo-1.5/blob/main/ComfyUI/README.md
