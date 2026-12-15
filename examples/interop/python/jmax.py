"""JMax ABI 1. Standard library only, with optional NumPy conversion."""
import ctypes as C
import json
import operator
import os
import sys
import weakref
from pathlib import Path

_names = {"win32":"jmax_bridge.dll", "darwin":"libjmax_bridge.dylib"}
_default = Path(__file__).resolve().parents[1] / "lib" / _names.get(sys.platform, "libjmax_bridge.so")
_lib = C.CDLL(str(Path(os.environ.get("JMAX_LIBRARY", _default)).resolve(strict=True)))
_size, _u32, _id, _ptr = C.c_size_t, C.c_uint32, C.c_uint64, C.c_void_p

class _Reply(C.Structure):
    _fields_ = [("value", _id), ("code", C.c_int32), ("message", C.c_char*244)]

class JMaxError(Exception):
    """A native error with a stable numeric code and an owned Python message."""
    def __init__(self, code, message):
        self.code = code
        super().__init__(message)

class ClosedError(JMaxError):
    """The handle has already been released."""

class ShapeError(JMaxError):
    """Invalid dimensions, axes or column lengths."""

class ModelError(JMaxError):
    """Model training, import or prediction failed."""

_lib.jm_abi.restype = _u32
_lib.jm_abi.argtypes = []
if _lib.jm_abi() != 1 or C.sizeof(_Reply) != 256:
    raise ImportError("Expected JMax bridge ABI 1")

for name, signature in {
    "live":[], "clone":[_id], "release":[_id],
    "array":[_ptr,_size,_ptr,_size], "binary":[_id,_id,_u32],
    "transform":[_id,_u32,_ptr,_size], "parse":[_u32,_ptr,_size],
    "append":[_id,_ptr,_size,_id], "column":[_id,_size], "group":[_id,_size,_size,_u32],
    **{key:[_id,_ptr,_size] for key in ("values","shape","json")},
}.items():
    func = getattr(_lib, "jm_"+name)
    func.argtypes, func.restype = signature, _Reply

def _call(fn, *args):
    r = fn(*args)
    if r.code:
        error = {2:ClosedError,4:ShapeError,7:ModelError}.get(r.code,JMaxError)
        raise error(r.code, r.message.decode("utf-8"))
    return r.value

def _index(x):
    n = operator.index(x)
    if n < 0 or n > _size(-1).value:
        raise ShapeError(4, "index is outside the size_t range")
    return n

def _copy(fn, ident, dtype):
    length = _call(fn, ident, None, 0)
    dest = (dtype*length)()
    _call(fn, ident, dest, length)
    return dest

def _parse(op, obj):
    raw = json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",",":")).encode("utf-8")
    return _call(_lib.jm_parse, op, raw, len(raw))

def live_handles():
    """Number of outstanding tokens in this library instance."""
    return _call(_lib.jm_live)

class _Owned:
    @classmethod
    def _own(cls, ident):
        obj = object.__new__(cls)
        obj._bind(ident)
        return obj

    def _bind(self, ident):
        self._ident = ident
        self._finish = weakref.finalize(self, _lib.jm_release, ident)

    @property
    def _handle(self):
        if not self._finish.alive:
            raise ClosedError(2, "released JMax object")
        return self._ident

    def clone(self):
        return type(self)._own(_call(_lib.jm_clone, self._handle))

    def __copy__(self):
        return self.clone()

    def __deepcopy__(self, memo):
        return self.clone()

    def __reduce__(self):
        raise TypeError("Export JMax data before crossing processes")

    def close(self):
        self._finish()

    def __enter__(self):
        if not self._finish.alive:
            raise ClosedError(2, "released JMax object")
        return self

    def __exit__(self, *args):
        self.close()

class Array(_Owned):
    """An immutable tensor copied from flat, row-major doubles."""
    def __init__(self, shape, values):
        dims = tuple(map(_index, shape))
        data = tuple(values)
        if len(dims) > 16 or len(data) > 4194304:
            raise JMaxError(6, "array exceeds rank or storage budget")
        self._bind(_call(_lib.jm_array, (_size*len(dims))(*dims), len(dims),
                         (C.c_double*len(data))(*data), len(data)))

    @classmethod
    def from_numpy(cls, data):
        import numpy as np
        a = np.asarray(data)
        if a.dtype.kind not in "biuf":
            raise TypeError("Expected real NumPy data")
        buffer = np.ascontiguousarray(a, dtype=np.float64)
        return cls._own(_call(_lib.jm_array, (_size*a.ndim)(*a.shape), a.ndim, buffer.ctypes.data, a.size))

    def numpy(self):
        import numpy as np
        return np.ctypeslib.as_array(_copy(_lib.jm_values, self._handle, C.c_double)).reshape(self.shape)

    @property
    def shape(self):
        return tuple(_copy(_lib.jm_shape, self._handle, _size))

    def values(self):
        return list(_copy(_lib.jm_values, self._handle, C.c_double))

    def _binary(self, other, op):
        if not isinstance(other, Array):
            return NotImplemented
        return Array._own(_call(_lib.jm_binary, self._handle, other._handle, op))

    def __add__(self, other): return self._binary(other, 0)
    def __sub__(self, other): return self._binary(other, 1)
    def __mul__(self, other): return self._binary(other, 2)
    def __truediv__(self, other): return self._binary(other, 3)
    def __matmul__(self, other): return self._binary(other, 4)

    def _transform(self, op, args):
        dims = tuple(map(_index, args))
        return Array._own(_call(_lib.jm_transform, self._handle, op, (_size*len(dims))(*dims), len(dims)))

    def reshape(self, shape): return self._transform(0, shape)
    def permute(self, axes): return self._transform(1, axes)
    def sum(self, axes=None): return self._transform(2, range(len(self.shape)) if axes is None else axes)
    def mean(self, axes=None): return self._transform(3, range(len(self.shape)) if axes is None else axes)

class Table(_Owned):
    """Ordered columns. Each descriptor has name, type (float/text), and values."""
    def __init__(self, columns):
        self._bind(_parse(0,columns))

    def columns(self):
        return json.loads(bytes(_copy(_lib.jm_json, self._handle, C.c_ubyte)))

    def _index(self, key):
        if isinstance(key,str):
            for i, field in enumerate(self.columns()):
                if field["name"] == key:
                    return i
            raise KeyError(key)
        return _index(key)

    def column(self, key):
        return Array._own(_call(_lib.jm_column, self._handle, self._index(key)))

    def append(self, name, array):
        raw = name.encode("utf-8")
        return Table._own(_call(_lib.jm_append, self._handle, raw, len(raw), array._handle))

    def group(self, key, value, op="sum"):
        operations = ("sum","mean","count","min","max","median")
        return Table._own(_call(_lib.jm_group, self._handle, self._index(key),
                                self._index(value), operations.index(op)))

def learn(request):
    """Train, inspect, or predict with a portable JMax learning request."""
    with _Owned._own(_parse(1, request)) as answer:
        return json.loads(bytes(_copy(_lib.jm_json, answer._handle, C.c_ubyte)))
