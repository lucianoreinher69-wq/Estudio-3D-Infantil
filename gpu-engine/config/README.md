# ComfyUI workflow configuration

Export a tested ComfyUI API-format workflow as `workflow.json` in this folder. Do not commit model weights or private credentials.

Set each node mapping in `.env` as `node_id.input_name`:
- `PROMPT_NODE_INPUT` — positive prompt text input (required).
- `NEGATIVE_NODE_INPUT` — negative prompt text input (optional).
- `IMAGE_NODE_INPUT` — image loader input (required when accepting reference images).
- `DURATION_SECONDS_NODE_INPUT` — optional input that accepts duration in seconds. Leave blank if the workflow uses frames or another unit; those require a model-specific conversion.

The workflow must save an MP4 video file in ComfyUI output using a video output node that exposes its file under `outputs[*].videos` or `outputs[*].gifs` in the ComfyUI history response. The current worker accepts MP4 only.


## First model candidate: HunyuanVideo I2V v2 (open weights)

For an initial still-image animation test, use the official ComfyUI HunyuanVideo Image-to-Video v2 "replace" workflow from the ComfyUI Workflow Templates. It is an open-weight, local workflow, not a paid partner API. The documented model set includes the Hunyuan I2V v2 diffusion model, Hunyuan VAE, CLIP-L, LLaVA text encoder and LLaVA vision encoder. This is a large model family (13B); only assign it to a volunteer machine whose GPU memory and storage have been checked. Do not promise it will run on ordinary laptops or phones.

In ComfyUI, load the official I2V v2 template, verify that it runs manually with a sample image, then export the workflow in API format. Inspect the exported JSON and set the node mappings above to the actual node IDs and input names. Do not guess node IDs from a screenshot or commit model weights to this repository. The worker integration is not considered validated until a generated MP4 has been uploaded through the coordinator.
