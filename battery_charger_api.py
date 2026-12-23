import ctypes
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
    
#Library laden:

BASE_DIR = Path(__file__).resolve().parent

def load_library():
    dll = ctypes.CDLL(str(BASE_DIR / "battery_charger.dll"))

    dll.charger_init.argtypes = [
        ctypes.POINTER(Context),
        ctypes.POINTER(Config),
    ]
    dll.charger_init.restype = None

    dll.charger_step.argtypes = [
        ctypes.POINTER(Context),
        ctypes.POINTER(Input),
        ctypes.POINTER(Output),
        ctypes.c_uint32,
    ]
    dll.charger_step.restype = None

    return dll