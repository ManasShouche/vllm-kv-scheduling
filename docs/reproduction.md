# Reproducing on a GPU

The original runs used an EC2 g5 instance (NVIDIA A10G), vLLM 0.22.1 and
Qwen2.5-3B-Instruct at revision `aa8e72537993ba99e69dfaafa59ed015b17504d1` with a 1 GiB
KV cache. The run scripts currently read EC2 instance metadata, so another host needs
small changes.

Prerequisites: NVIDIA driver, Docker, NVIDIA Container Toolkit, Python 3.12.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-client.txt
bash scripts/build_on_ec2.sh          # builds the patched vLLM image, records its digest
RUN_ID=heldout-repro PILOT_MODE=heldout \
PILOT_CONFIG=configs/cost-heldout.json \
MODEL_REVISION=aa8e72537993ba99e69dfaafa59ed015b17504d1 \
bash scripts/run_first_arm_on_ec2.sh  # runs all six arms and packages the results
```

Use a new `RUN_ID` each time. A rebuilt image will not be bit-identical to the original,
so treat the output as a new replication, not the original held-out run. Do not edit
`configs/cost-heldout-lock.json`.

The script does not stop the instance. `lab/supervise.py` and `lab/aws_guard.py`
provide an optional shutdown timer for a dedicated host; set one up before starting,
since a stopped instance still bills for its disk.

`python -m lab.compare` and `python -m lab.trace_audit` work on any new run directory.
