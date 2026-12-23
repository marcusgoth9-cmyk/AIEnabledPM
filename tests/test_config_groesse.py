import ctypes
from battery_charger_api import Config, Context, Input, Output

def test_config_groesse(lib):
    assert ctypes.sizeof(Config) == 60   # 15 Felder x 4 Byte
    assert ctypes.sizeof(Input) == 16    # inkl. 3 Füllbytes nach bool
    assert ctypes.sizeof(Output) == 16
    assert ctypes.sizeof(Context) == 80