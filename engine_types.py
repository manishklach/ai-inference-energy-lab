from dataclasses import dataclass


@dataclass(frozen=True)
class QwenCheckpoint:
    model: str
    revision: str
    layers: int
    heads: int
    kv_heads: int = 8
    head_dim: int = 128

    def validate(self, lm):
        config = lm.config
        expected = (self.revision, ["Qwen3ForCausalLM"], self.layers, self.heads,
                    self.kv_heads, self.head_dim, [151643, 151645], "torch.bfloat16")
        actual = (config._commit_hash, config.architectures, config.num_hidden_layers,
                  config.num_attention_heads, config.num_key_value_heads, config.head_dim,
                  sorted(lm.generation_config.eos_token_id), str(lm.lm_head.weight.dtype))
        if actual != expected:
            raise ValueError(f"Checkpoint mismatch for {self.model}: {actual!r}, expected {expected!r}")


QWEN_CHECKPOINTS = {
    "0.6B": QwenCheckpoint("Qwen/Qwen3-0.6B", "c1899de289a04d12100db370d81485cdf75e47ca", 28, 16),
    "8B": QwenCheckpoint("Qwen/Qwen3-8B", "b968826d9c46dd6066d109eabc6255188de91218", 36, 32),
}


@dataclass(frozen=True)
class Request:
    req_id: int
    prompt_ids: list[int]
    max_tokens: int
    arrival_time: float = 0.0  # seconds from the scheduled harness origin


@dataclass(frozen=True)
class TokenEvent:
    req_id: int
    token_id: int
    finished: bool
