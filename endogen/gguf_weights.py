"""Read-only, on-demand tensor access for a single local GGUF v3 checkpoint."""

import ctypes
import ctypes.util
import math
import mmap
import operator
import os
import shutil
import struct
from pathlib import Path

import numpy as np
import torch


# GGML type ID -> (elements per block, bytes per block, native suffix).
_LAYOUTS = {
    0: (1, 4, None), 1: (1, 2, None),
    2: (32, 18, "q4_0"), 3: (32, 20, "q4_1"),
    6: (32, 22, "q5_0"), 7: (32, 24, "q5_1"), 8: (32, 34, "q8_0"),
    10: (256, 84, "q2_K"), 11: (256, 110, "q3_K"),
    12: (256, 144, "q4_K"), 13: (256, 176, "q5_K"),
    14: (256, 210, "q6_K"), 30: (1, 2, None),
}
_SCALARS = ("B", "b", "H", "h", "I", "i", "f", "?", None, None, "Q", "q", "d")


class _Header:
    def __init__(self, stream):
        self.stream = stream

    def read(self, size):
        data = self.stream.read(size)
        if len(data) != size:
            raise ValueError("Truncated GGUF header")
        return data

    def number(self, fmt):
        return struct.unpack("<" + fmt, self.read(struct.calcsize("<" + fmt)))[0]

    def string(self):
        return self.read(self.number("Q")).decode("utf-8")

    def value(self, kind):
        if kind == 8:
            return self.string()
        if kind == 9:
            item_kind, count = self.number("I"), self.number("Q")
            return [self.value(item_kind) for _ in range(count)]
        if kind >= len(_SCALARS):
            raise ValueError(f"Unknown GGUF metadata type {kind}")
        return self.number(_SCALARS[kind])


def _local_library(path, library):
    if library or os.environ.get("GGML_BASE_LIBRARY"):
        return str(Path(library or os.environ["GGML_BASE_LIBRARY"]).expanduser().resolve(strict=True))
    directories = [path.parent, path.parent.parent / "runtime" / "llama"]
    executable = shutil.which("llama-cli")
    if executable:
        directories.append(Path(executable).parent)
    for directory in directories:
        for filename in ("ggml-base.dll", "libggml-base.so", "libggml-base.dylib"):
            if (directory / filename).is_file():
                return str(directory / filename)
    return ctypes.util.find_library("ggml-base")


class GGUFWeights:
    """GGUF tensor shapes use PyTorch order. Returned weights own their storage."""

    def __init__(self, path, *, library=None):
        path = Path(path).expanduser().resolve(strict=True)
        with path.open("rb") as stream:
            header = _Header(stream)
            if header.read(4) != b"GGUF" or header.number("I") != 3:
                raise ValueError("Expected a little-endian GGUF v3 checkpoint")
            tensor_count, field_count = header.number("Q"), header.number("Q")
            self.meta = {}
            for _ in range(field_count):
                key = header.string()
                self.meta[key] = header.value(header.number("I"))
            if self.meta.get("split.count", 1) != 1:
                raise ValueError("This reader requires a single complete GGUF file")
            self.shapes, self.types, self._offsets = {}, {}, {}
            for _ in range(tensor_count):
                name, rank = header.string(), header.number("I")
                if not 1 <= rank <= 4 or name in self.shapes:
                    raise ValueError(f"Invalid GGUF tensor entry {name!r}")
                self.shapes[name] = tuple(header.number("Q") for _ in range(rank))[::-1]
                self.types[name] = header.number("I")
                self._offsets[name] = header.number("Q")
            alignment = self.meta.get("general.alignment", 32)
            if alignment < 1 or alignment & (alignment - 1):
                raise ValueError("Invalid GGUF data alignment")
            self._start = (stream.tell() + alignment - 1) // alignment * alignment
            self._data = mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ)
        self._native = None
        self._python_dequantize = None
        try:
            for name, shape in self.shapes.items():
                if self.types[name] not in _LAYOUTS:
                    raise ValueError(f"Unsupported GGML type {self.types[name]} on {name}")
                block, size, _ = _LAYOUTS[self.types[name]]
                end = self._start + self._offsets[name] + math.prod(shape) // block * size
                if min(shape) < 1 or shape[-1] % block or end > len(self._data):
                    raise ValueError(f"Invalid bounds or quantization block size on {name}")
            dll = _local_library(path, library)
            if dll:
                self._native = ctypes.CDLL(dll)
            elif any(_LAYOUTS[t][2] for t in self.types.values()):
                try:
                    from gguf.quants import dequantize
                    from gguf import GGMLQuantizationType
                except ImportError as e:
                    raise RuntimeError("Specify a local ggml-base library or use an environment with gguf installed") from e
                self._python_dequantize = lambda data, kind: dequantize(data, GGMLQuantizationType(kind))
            self._decoders = {}
            if self._native:
                for kind in set(self.types.values()):
                    suffix = _LAYOUTS[kind][2]
                    if suffix:
                        fn = getattr(self._native, "dequantize_row_" + suffix)
                        fn.argtypes = (ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int64)
                        fn.restype = None
                        self._decoders[kind] = fn
        except Exception:
            self.close()
            raise

    def _read(self, name, first, count, output_shape):
        kind = self.types[name]
        block, width, _ = _LAYOUTS[kind]
        stride = math.prod(self.shapes[name][1:])
        byte_offset = self._start + self._offsets[name] + first * stride // block * width
        elements = count * stride
        if not elements:
            return torch.empty(output_shape, dtype=torch.float32)
        if kind in (0, 1, 30):
            dtype = {0: "<f4", 1: "<f2", 30: "<u2"}[kind]
            array = np.frombuffer(self._data, dtype, elements, byte_offset).copy()
            native = torch.from_numpy(array)
            if kind == 30:
                native = native.view(torch.bfloat16)
            return native.reshape(output_shape)
        raw = np.frombuffer(self._data, np.uint8, elements // block * width, byte_offset)
        if self._native:
            out = torch.empty(output_shape, dtype=torch.float32)
            self._decoders[kind](raw.ctypes.data, out.data_ptr(), elements)
            return out
        return torch.from_numpy(self._python_dequantize(raw.reshape(1, -1), kind)).reshape(output_shape)

    def tensor(self, name, index=None, *, device="cpu", dtype=torch.float32):
        """Read a full tensor, contiguous slice, single row/expert or indexed set."""
        shape = self.shapes[name]
        if index is None:
            value = self._read(name, 0, shape[0], shape)
        elif len(shape) == 1 and _LAYOUTS[self.types[name]][0] > 1:
            # A sub-block of a quantized vector must be decoded with its neighbors.
            value = self._read(name, 0, shape[0], shape)[index]
        elif isinstance(index, slice):
            start, stop, step = index.indices(shape[0])
            if step != 1:
                raise ValueError("Only contiguous GGUF slices are supported")
            count = max(0, stop - start)
            value = self._read(name, start, count, (count,) + shape[1:])
        else:
            if isinstance(index, torch.Tensor):
                index = index.tolist()
            if isinstance(index, (list, tuple, range, np.ndarray)):
                if len(index) == 0:
                    value = torch.empty((0,) + shape[1:])
                else:
                    value = torch.stack([self.tensor(name, i, dtype=dtype) for i in index])
            else:
                row = operator.index(index)
                if row < 0:
                    row += shape[0]
                if not 0 <= row < shape[0]:
                    raise IndexError(f"Index outside first dimension of {name}")
                value = self._read(name, row, 1, shape[1:])
        return value.to(device=device, dtype=dtype)

    def close(self):
        self._data.close()
