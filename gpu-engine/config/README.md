# ComfyUI workflow configuration

Export a tested ComfyUI API-format workflow as `workflow.json` in this folder. Do not commit model weights or private credentials.

Set each node mapping in `.env` as `node_id.input_name`:
- `PROMPT_NODE_INPUT` — positive prompt text input (required).
- `NEGATIVE_NODE_INPUT` — negative prompt text input (optional).
- `IMAGE_NODE_INPUT` — image loader input (required when accepting reference images).
- `DURATION_SECONDS_NODE_INPUT` — optional input that accepts duration in seconds. Leave blank if the workflow uses frames or another unit; those require a model-specific conversion.

The workflow must save a video file in ComfyUI output using a supported video output node. The worker currently looks for MP4, WebM, or MOV outputs.
