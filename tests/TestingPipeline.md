# Testing C code with pytest (Windows, gcc)

## 1. Idea

pytest cannot call C directly. The C code is built as a DLL, which Python loads with `ctypes`.

`C source -> gcc -> DLL -> ctypes -> pytest`

## 2. Requirements

- Python and gcc (MinGW), both with the same bitness (usually 64-bit)
- `python -m pip install pytest`

## 3. Project layout

```
project/
├─ pyproject.toml
├─ src/
│  └─ mathe.c
└─ tests/
   ├─ conftest.py
   └─ test_mathe.py
```

## 4. C code (`src/mathe.c`)

```c
__declspec(dllexport) float addiere(float a, float b)
{
    return a + b;
}
```

## 5. Build automatically (`tests/conftest.py`)

```python
import ctypes
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent


@pytest.fixture(scope="session")
def lib(tmp_path_factory):
    dll_path = tmp_path_factory.mktemp("build") / "mathe.dll"
    subprocess.run(
        ["gcc", "-shared", "-static-libgcc", "-Wall", "-Wextra",
         "-o", str(dll_path), str(ROOT / "src" / "mathe.c")],
        check=True,
    )
    dll = ctypes.CDLL(str(dll_path))
    dll.addiere.argtypes = [ctypes.c_float, ctypes.c_float]
    dll.addiere.restype = ctypes.c_float
    return dll
```

`scope="session"` builds once per test run, so you never test an outdated DLL.

## 6. Tests (`tests/test_mathe.py`)

```python
import pytest


@pytest.mark.parametrize("a, b, expected", [
    (3.0, 4.0, 7.0),
    (-1.0, 1.0, 0.0),
    (0.1, 0.2, 0.3),
])
def test_addiere(lib, a, b, expected):
    assert lib.addiere(a, b) == pytest.approx(expected)
```

## 7. Configuration (`pyproject.toml`)

Add this section to your existing file. If `[tool.pytest.ini_options]` already exists, edit it instead.

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
```

## 8. Run

Run from the project folder:

| Command | Effect |
|---|---|
| `python -m pytest` | build and run all tests |
| `python -m pytest -v` | show each test |
| `python -m pytest -x` | stop at first failure |
| `python -m pytest -k addiere` | filter by name |

## 9. Structs and pointers

```c
typedef struct { float voltage_v; float current_a; } sample_t;
```

```python
class Sample(ctypes.Structure):
    _fields_ = [("voltage_v", ctypes.c_float),
                ("current_a", ctypes.c_float)]
```

- Field order and types must match the C header exactly.
- Pass pointers with `ctypes.byref(sample)`.
- Always set `argtypes` and `restype` (`None` for `void`).
- For stateful code, create a fresh context in a function-scoped fixture.

## 10. What to test

- Normal behavior
- Boundary values (just below, at, and above a threshold)
- Fault cases and timeouts
- State transitions

## 11. Common errors

| Error | Likely cause |
|---|---|
| `WinError 193` | Python and DLL bitness differ |
| `function ... not found` | missing `__declspec(dllexport)` |
| `collected 0 items` | file or function does not start with `test_` |
| `fixture 'lib' not found` | `conftest.py` is in the wrong folder |
| strange values | wrong `argtypes`, `restype` or struct layout |
