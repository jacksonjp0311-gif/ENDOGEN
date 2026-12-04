"""Ordinary byte BPE from the local GGUF. No tokenizer downloads or templates."""
from tokenizers import Tokenizer, models, pre_tokenizers, decoders, Regex


class Text:
    def __init__(self, meta):
        if meta["tokenizer.ggml.pre"] != "qwen35":
            raise ValueError("Expected the pinned Qwen tokenizer")
        tokens = meta["tokenizer.ggml.tokens"]
        vocab = {s: i for i, s in enumerate(tokens)}
        merges = [tuple(s.split(" ")) for s in meta["tokenizer.ggml.merges"]]
        self.bpe = Tokenizer(models.BPE(vocab, merges))
        # No special-token registration, system prompt, chat history or BOS.
        pattern = Regex(r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?\p{L}+|\p{N}| ?[^\s\p{L}\p{N}]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+")
        self.bpe.pre_tokenizer = pre_tokenizers.Sequence([
            pre_tokenizers.Split(pattern, behavior="isolated"),
            pre_tokenizers.ByteLevel(add_prefix_space=False, use_regex=False),
        ])
        self.bpe.decoder = decoders.ByteLevel()
        self.end = {meta["tokenizer.ggml.eos_token_id"], meta["tokenizer.ggml.padding_token_id"]}

    def encode(self, text):
        if not 1 <= len(text) <= 512 or not text.isascii() or not text.isprintable():
            raise ValueError("Use a short printable ASCII test string")
        ids = self.bpe.encode(text, add_special_tokens=False).ids
        if not ids or len(ids) > 64 or self.decode(ids) != text:
            raise ValueError("Input must round-trip within 64 tokens")
        return ids

    def decode(self, ids):
        return self.bpe.decode(list(ids), skip_special_tokens=False)
