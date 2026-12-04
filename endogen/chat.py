"""One pinned GGUF chat-template branch, no system prompt, tools or history."""
from hashlib import sha256
from time import perf_counter

from .stages import Trace, unsupported

TEMPLATE_SHA256 = "e84f32a23fdda27689f868aa4a1a5621f41133e51a48d7f3efcbea2839574259"
# Known token spellings in the pinned GGUF, including byte-BPE newline symbols.
_REQUIRED = {846: "user", 74455: "assistant", 198: "Ċ", 271: "ĊĊ",
             248044: "<|endoftext|>", 248045: "<|im_start|>", 248046: "<|im_end|>",
             248068: "<think>", 248069: "</think>"}


def frame(ids):
    """Single user, add_generation_prompt=True, enable_thinking=False, no BOS."""
    if not 1 <= len(ids) <= 52 or any(type(i) is not int or not 0 <= i < 248044 for i in ids):
        raise ValueError("Use 1–52 ordinary message tokens")
    return [248045, 846, 198, *ids, 248046, 198, 248045, 74455, 198, 248068, 271, 248069, 271]


def prompt(text, meta, message):
    """Validate the pinned template and tokenize only the untrusted user segment."""
    if not message.isascii() or not message.isprintable() or not message.strip():
        raise ValueError("Use /chat followed by one printable ASCII message")
    if "<" in message or ">" in message or "[PAD" in message:
        raise ValueError("Chat does not accept markup or special tokens")
    template = meta.get("tokenizer.chat_template")
    vocab = meta.get("tokenizer.ggml.tokens")
    if not (isinstance(template, str) and sha256(template.encode()).hexdigest() == TEMPLATE_SHA256
            and meta.get("tokenizer.ggml.pre") == "qwen35"
            and meta.get("tokenizer.ggml.add_bos_token") is False
            and meta.get("tokenizer.ggml.eos_token_id") == 248046
            and meta.get("tokenizer.ggml.padding_token_id") == 248044
            and isinstance(vocab, (tuple, list)) and len(vocab) == 248320
            and all(vocab[i] == value for i, value in _REQUIRED.items())):
        raise ValueError("Unsupported Qwen chat template or vocabulary")
    return frame(text.encode(message.strip()))


def complete(session, message, observe=None):
    """Never open the bank or dispatch message content as a command."""
    start = perf_counter()
    try:
        ids = prompt(session.text, session.rt.base.store.meta, message)
    except ValueError as exc:
        return unsupported(str(exc))
    trace = Trace()
    trace.parsed("chat")
    trace.marks["fallback"] = "ordinary"
    try:
        result = session._complete(ids, observe)
        # Keep actual generated IDs for parity, omit a terminal marker from display.
        if result["tokens"] and result["tokens"][-1] in session.text.end:
            result["text"] = session.text.decode(result["tokens"][:-1])
    except (ValueError, RuntimeError, ArithmeticError, OSError) as exc:
        result = dict(status="error", reason=str(exc))
    return trace.finish(dict(result, seconds=perf_counter() - start))
