import ctypes
import pytest
from pathlib import Path
from enum import IntEnum


class State(IntEnum):
    IDLE = 0
    PRECHARGE = 1
    CC = 2
    CV = 3
    DONE = 4
    FAULT = 5

class Fault(IntEnum):
    NONE = 0
    OVERVOLTAGE = 1
    OVERCURRENT = 2
    OVERTEMP = 3
    UNDERTEMP = 4
    TIMEOUT = 5

class Config(ctypes.Structure):
    _fields_ = [("voltage_v", ctypes.c_float),
                ("v_cv_hyst", ctypes.c_float),
                ("v_precharge_thr", ctypes.c_float),
                ("v_recharge", ctypes.c_float),
                ("v_ov_limit", ctypes.c_float),
                ("i_cc", ctypes.c_float),
                ("i_precharge", ctypes.c_float),
                ("i_term", ctypes.c_float),
                ("i_oc_limit", ctypes.c_float),
                ("t_min_charge", ctypes.c_float),
                ("t_derate", ctypes.c_float),
                ("t_max_charge", ctypes.c_float),
                ("term_hold_ms", ctypes.c_uint32),
                ("precharge_timeout_ms", ctypes.c_uint32),
                ("charge_timeout_ms", ctypes.c_uint32)]

class Context(ctypes.Structure):
    _fields_ = [
        ("cfg", Config),              # muss nach Config stehen
        ("state", ctypes.c_int),
        ("fault", ctypes.c_int),
        ("state_time_ms", ctypes.c_uint32),
        ("charge_time_ms", ctypes.c_uint32),
        ("term_timer_ms", ctypes.c_uint32),
    ]


class Input(ctypes.Structure):
    _fields_ = [
        ("voltage_v", ctypes.c_float),
        ("current_a", ctypes.c_float),
        ("temperature_c", ctypes.c_float),
        ("enable", ctypes.c_bool),
    ]


class Output(ctypes.Structure):
    _fields_ = [
        ("voltage_set_v", ctypes.c_float),
        ("current_set_a", ctypes.c_float),
        ("state", ctypes.c_int),
        ("fault", ctypes.c_int),
    ]
#lib = ctypes.CDLL
print('Das aktuelle Skript befindet sich in:')
print(Path(__file__).parent.parent)
lib_path = Path(__file__).parent.parent / 'battery_charger.dll'

# Lade die DLL
lib = ctypes.CDLL(str(lib_path))

# Definiere die Argument- und Rückgabewerte der Funktion
DLL = Path(__file__).parent.parent / "battery_charger.dll"
lib = ctypes.CDLL(str(DLL))

# runt tests:
# python -m pytest -v tests\battery_charger_test1.py

def test_funktionen_vorhanden():
    assert hasattr(lib, "charger_init")
    assert hasattr(lib, "charger_step")

# Definiere die Argument- und Rückgabewerte der Funktion
lib.charger_init.argtypes = [ctypes.c_void_p, ctypes.POINTER(Config)]
lib.charger_step.restype = None

def test_config_groesse():
    assert ctypes.sizeof(Config) == 60   # 15 Felder x 4 Byte
    assert ctypes.sizeof(Input) == 16    # inkl. 3 Füllbytes nach bool
    assert ctypes.sizeof(Output) == 16
    assert ctypes.sizeof(Context) == 80


def test_init():
    cfg = Config(16.8, 0.05, 12.0, 16.2, 17.2,
                 2.0, 0.2, 0.1, 3.0,
                 0.0, 40.0, 50.0,
                 5000, 1800000, 14400000)
    assert cfg.i_cc == 2.0
    assert cfg.charge_timeout_ms == 14400000

def test_erster_schritt_ist_cc():
    cfg = Config(16.8, 0.05, 12.0, 16.2, 17.2,
                 2.0, 0.2, 0.1, 3.0,
                 0.0, 40.0, 50.0,
                 5000, 1800000, 14400000)
    ctx, out = Context(), Output()
    inp = Input(voltage_v=13.0, current_a=0.0, temperature_c=25.0, enable=True)

    lib.charger_init(ctypes.byref(ctx), ctypes.byref(cfg))
    lib.charger_step(ctypes.byref(ctx), ctypes.byref(inp), ctypes.byref(out), 1000)

    assert out.state == State.CC
    assert out.current_set_a == 2.0

## Abtesten der User-Stories:

# Fixture anlegen:

@pytest.fixture
def charger():
    cfg = Config(16.8, 0.05, 12.0, 16.2, 17.2,
                 2.0, 0.2, 0.1, 3.0,
                 0.0, 40.0, 50.0,
                 5000, 1800000, 14400000)
    ctx = Context()
    lib.charger_init(ctypes.byref(ctx), ctypes.byref(cfg))

    def step(voltage=13.0, current=0.0, temperature=25.0, enable=True, dt_ms=1000):
        inp = Input(voltage, current, temperature, enable)
        out = Output()
        lib.charger_step(ctypes.byref(ctx), ctypes.byref(inp),
                         ctypes.byref(out), dt_ms)
        return out

    return step

def test_us01_ueberspannung_stoppt_laden(charger):
    # Gegeben: der Lader lädt
    assert charger().state == State.CC

    # Wenn: die Spannung über 17,2 V steigt
    out = charger(voltage=17.5)

    # Dann: Fehler und kein Strom
    assert out.state == State.FAULT
    assert out.fault == Fault.OVERVOLTAGE
    assert out.current_set_a == 0.0
