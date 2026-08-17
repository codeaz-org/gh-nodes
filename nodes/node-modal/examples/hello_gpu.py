# Minimal modal job honoring the compute-node contract.
import pathlib, subprocess

def main(input_dir: str, output_dir: str) -> None:
    gpu = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout
    inputs = [str(p) for p in pathlib.Path(input_dir).rglob("*")]
    pathlib.Path(output_dir, "result.txt").write_text(
        f"hello from modal\n{gpu}\ninputs: {inputs}\n")
