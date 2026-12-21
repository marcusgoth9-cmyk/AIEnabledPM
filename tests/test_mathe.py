import ctypes
from pathlib import Path

#lib = ctypes.CDLL
print('Das aktuelle Skript befindet sich in:')
print(Path(__file__).parent.parent)
lib_path = Path(__file__).parent.parent / 'mathe.dll'

# Lade die DLL
lib = ctypes.CDLL(str(lib_path))

# Definiere die Argument- und Rückgabewerte der Funktion
lib.addiere.argtypes = (ctypes.c_float, ctypes.c_float)
lib.addiere.restype = ctypes.c_float

# Teste die Funktion
def test_addiere():
    assert lib.addiere(3.0, 4.0) == 7.0
    assert lib.addiere(-1.0, 1.0) == 0.0
    assert lib.addiere(0.0, 0.0) == 0.0