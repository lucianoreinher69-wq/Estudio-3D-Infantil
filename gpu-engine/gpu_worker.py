import os
import tempfile
import time
from pathlib import Path

import requests
from worker import generate_video

COORDINATOR_URL = os.environ["COORDINATOR_URL"].rstrip("/")
WORKER_TOKEN = os.environ["WORKER_TOKEN"]
POLL_SECONDS = int(os.getenv("POLL_SECONDS", "5"))
HEADERS = {"Authorization": f"Bearer {WORKER_TOKEN}"}

def run():
    session = requests.Session()
    while True:
        try:
            response = session.get(f"{COORDINATOR_URL}/worker/claim", headers=HEADERS, timeout=30)
            response.raise_for_status()
            job = response.json().get("job")
            if not job:
                time.sleep(POLL_SECONDS)
                continue
            job_id = job["job_id"]
            reference_path = None
            try:
                if job.get("has_reference_image"):
                    ref = session.get(f"{COORDINATOR_URL}/worker/jobs/{job_id}/reference", headers=HEADERS, timeout=60)
                    ref.raise_for_status()
                    content_type = ref.headers.get("content-type", "")
                    suffix = ".png" if "png" in content_type else ".jpg" if "jpeg" in content_type else ".webp"
                    fd, reference_path = tempfile.mkstemp(suffix=suffix)
                    with os.fdopen(fd, "wb") as target:
                        target.write(ref.content)
                output = generate_video(job["prompt"], job.get("negative_prompt", ""), reference_path, int(job["duration_seconds"]))
                result_path = Path(output["result_path"])
                with result_path.open("rb") as video:
                    uploaded = session.post(
                        f"{COORDINATOR_URL}/worker/jobs/{job_id}/complete",
                        headers=HEADERS,
                        files={"result": ("result.mp4", video, "video/mp4")},
                        timeout=900,
                    )
                uploaded.raise_for_status()
            except Exception as exc:
                try:
                    session.post(
                        f"{COORDINATOR_URL}/worker/jobs/{job_id}/fail",
                        headers=HEADERS,
                        data={"error": str(exc)[:1000]},
                        timeout=30,
                    )
                except requests.RequestException:
                    pass
            finally:
                if reference_path:
                    Path(reference_path).unlink(missing_ok=True)
        except requests.RequestException:
            time.sleep(POLL_SECONDS)

if __name__ == "__main__":
    run()
