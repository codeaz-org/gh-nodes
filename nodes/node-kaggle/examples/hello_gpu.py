# Minimal kaggle job honoring the compute-node contract.
import subprocess, pathlib
out = pathlib.Path("/kaggle/working")
gpu = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout
(out / "result.txt").write_text(f"hello from kaggle\n{gpu}")
print("done")
