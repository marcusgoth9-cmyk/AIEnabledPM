import ctypes
from battery_charger_api import Config, Context, Input, Output, State

def test_funktionen_vorhanden(lib):
    assert hasattr(lib, "charger_init")
    assert hasattr(lib, "charger_step")


def test_config_groesse(lib):
    assert ctypes.sizeof(Config) == 60   # 15 Felder x 4 Byte
    assert ctypes.sizeof(Input) == 16    # inkl. 3 Füllbytes nach bool
    assert ctypes.sizeof(Output) == 16
    assert ctypes.sizeof(Context) == 80


def test_init(lib):
    cfg = Config(16.8, 0.05, 12.0, 16.2, 17.2,
                 2.0, 0.2, 0.1, 3.0,
                 0.0, 40.0, 50.0,
                 5000, 1800000, 14400000)
    assert cfg.i_cc == 2.0
    assert cfg.charge_timeout_ms == 14400000

def test_erster_schritt_ist_cc(lib):
    cfg = Config(16.8, 0.05, 12.0, 16.2, 17.2,
        2.0, 0.2, 0.1, 3.0,
        0.0, 40.0, 50.0,
        5000, 1800000, 14400000,)  # deine Konfigurationswerte
    ctx, out = Context(), Output()
    inp = Input(15.0, 0.0, 25.0, True)

    lib.charger_init(ctypes.byref(ctx), ctypes.byref(cfg))
    lib.charger_step(ctypes.byref(ctx), ctypes.byref(inp),
                     ctypes.byref(out), 1000)

    assert out.state == State.CC