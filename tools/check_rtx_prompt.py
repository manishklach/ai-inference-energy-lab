"""CPU prompt check only. No simulated service or energy verdict."""

import argparse
import hashlib
from pathlib import Path
import platform
import runpy
import time

from energybench.protocol import chat_ids, EOS, encode, freeze, require, sha

PINS = {
    "config.json": "660db3b73d788119c04535e48cf9be5f55bc3100841a718637ae695b442f27dd",
    "generation_config.json": "2325da0f15bb848e018c5ae071b7943332e9f871d6b60e2ed22ca97d4cb993d2",
    "merges.txt": "8831e4f1a044471340f7c0a83d7bd71306a5b867e95fd870f74d0c5308a904d5",
    "model.safetensors": "f47f71177f32bcd101b7573ec9171e6a57f4f4d31148d38e382306f42996874b",
    "tokenizer.json": "aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4",
    "tokenizer_config.json": "d5d09f07b48c3086c508b30d1c9114bd1189145b74e982a265350c923acd8101",
    "vocab.json": "ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910",
}


def validate_cpu(root, output):
    import torch
    import transformers
    import tokenizers

    audit = runpy.run_path(str(Path(__file__).with_name("audit_rtx3090.py")))
    protocol = "RTX-PUBLIC-02"
    plan = freeze("back-to-back", protocol)
    require(sha(encode(plan)) == audit["PINS"][protocol]["back-to-back"], "plan")
    for filename, pin in PINS.items():
        h = hashlib.sha256()
        with (root / filename).open("rb") as f:
            for chunk in iter(lambda: f.read(1048576), b""):
                h.update(chunk)
        require(h.hexdigest() == pin, filename)
    torch.set_num_threads(4)
    tok = transformers.AutoTokenizer.from_pretrained(root, local_files_only=True)
    model = transformers.AutoModelForCausalLM.from_pretrained(
        root,
        local_files_only=True,
        dtype=torch.bfloat16,
        attn_implementation="eager",
        use_safetensors=True,
    ).eval()
    require(
        model.device.type == "cpu"
        and set(model.generation_config.eos_token_id) == set(EOS),
        "runtime",
    )
    passed = 0
    with output.open("xb") as f, torch.inference_mode():
        f.write(
            encode(
                dict(
                    protocol=protocol,
                    checkpoint=plan["revision"],
                    files=PINS,
                    torch=torch.__version__,
                    transformers=transformers.__version__,
                    tokenizers=tokenizers.__version__,
                    python=platform.python_version(),
                    device="cpu",
                    threads=torch.get_num_threads(),
                    dtype=str(model.dtype),
                    attention="eager",
                    service=None,
                    energy=None,
                )
            )
        )
        for task in plan["requests"]:
            i = task["id"]
            ids = chat_ids(tok, task["prompt"], task["prefix"])
            require(ids == audit["prompt"](i, protocol), "prompt token mismatch")
            x = torch.tensor([ids])
            cache = None
            start = time.monotonic_ns()
            events = []
            for _ in range(plan["max_tokens"]):
                y = model(x, past_key_values=cache, use_cache=True, logits_to_keep=1)
                cache = y.past_key_values
                x = y.logits[:, -1].argmax(-1, keepdim=True)
                token = x.item()
                events.append([time.monotonic_ns() - start, token])
                if token in EOS:
                    break
            out = [item[1] for item in events]
            ok = out[:-1] == [15 + task["expected"]] and out[-1] in EOS
            passed += int(ok)
            f.write(
                encode(
                    dict(
                        task=task,
                        inputs=ids,
                        events=events,
                        text=tok.decode(out),
                        correct=ok,
                    )
                )
            )
            f.flush()
            print(i, out, ok, flush=True)
    require(passed == 9, "CPU output contract failed")
    print("9/9 CPU output checks passed", sha(output.read_bytes()))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("checkpoint", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    validate_cpu(args.checkpoint, args.output)
