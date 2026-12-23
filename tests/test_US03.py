import ctypes
from battery_charger_api import Config, Context, Input, Output, State

def test_us03(lib):
    cfg = Config(16.8, 0.05, 12.0, 16.2, 17.2,
                     2.0, 0.2, 0.1, 3.0,
                     0.0, 40.0, 50.0,
                     5000, 1800000, 14400000)
    
    ctx, out = Context(), Output()
    inp = Input(15.0, 1.0, 25.0, True)

    lib.charger_init(ctypes.byref(ctx), ctypes.byref(cfg))
    lib.charger_step(ctypes.byref(ctx), ctypes.byref(inp),
                        ctypes.byref(out), 1000)
    
    assert out.state == State.CC
    assert out.current_set_a == 2.0