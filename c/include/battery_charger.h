#ifndef battery_charger_H
#define battery_charger_H

#include <stdbool.h>
#include <stdint.h>

/* Zustände definieren*/
typedef enum{
    Charger_Idle =0,
    Charger_Precharge,
    Charger_CC,
    Charger_CV,
    Charger_Done,
    Charger_Fault,
} charger_state_t;

typedef enum{
    Charger_Fault_None=0,
    Charger_Fault_Overvoltage,
    Charger_FAULT_OVERCURRENT,
    Charger_FAULT_OVERTEMP,
    Charger_FAULT_UNDERTEMP,
    Charger_FAULT_TIMEOUT
} charger_fault_t;

/* Eingänge definieren*/
typedef struct{
    float voltage_v;
    float current_a;
    float temperature_c;
    bool enable;
} charger_input_t;

/*Ausgänge definieren*/
typedef struct {
    float voltage_set_v;
    float current_set_a;
    charger_state_t state;
    charger_fault_t fault;
} charger_output_t;

/* ---------- Parameter (an Akku anpassen!) ---------- */
typedef struct {
    float v_cv;              /* Ladeschlussspannung, z.B. 4.20 V * Zellzahl */
    float v_cv_hyst;         /* CC->CV Umschaltung ab v_cv - hyst           */
    float v_precharge_thr;   /* darunter: Vorladung, z.B. 3.0 V * Zellen    */
    float v_recharge;        /* Nachladen wenn darunter, z.B. 4.05 V * Z.   */
    float v_ov_limit;        /* Überspannungsabschaltung                    */
 
    float i_cc;              /* Ladestrom (Konstantstrom) [A]               */
    float i_precharge;       /* Vorladestrom [A]                            */
    float i_term;            /* Abschaltstrom in CV [A], z.B. 0.05 C        */
    float i_oc_limit;        /* Überstromabschaltung [A]                    */
 
    float t_min_charge;      /* unter dieser Temp. nicht laden, z.B. 0 °C   */
    float t_derate_start;    /* ab hier Strom linear reduzieren, z.B. 40 °C */
    float t_max_charge;      /* ab hier Abschaltung, z.B. 50 °C             */
 
    uint32_t term_hold_ms;       /* i < i_term muss so lange anliegen       */
    uint32_t precharge_timeout_ms;
    uint32_t charge_timeout_ms;  /* CC + CV zusammen                        */
} chg_config_t;
 
/* ---------- Kontext (interner Zustand) ---------- */
typedef struct {
    chg_config_t cfg;
    chg_state_t  state;
    chg_fault_t  fault;
    uint32_t     state_time_ms;  /* Zeit im aktuellen Zustand      */
    uint32_t     charge_time_ms; /* Gesamtzeit CC+CV               */
    uint32_t     term_timer_ms;
} chg_ctx_t;
 
void charger_init(chg_ctx_t *ctx, const chg_config_t *cfg);
void charger_reset(chg_ctx_t *ctx);   /* Fehler quittieren */
 
/* Periodisch aufrufen (z.B. alle 10..100 ms), dt_ms = Aufrufperiode */
void charger_step(chg_ctx_t *ctx, const chg_input_t *in,
                  chg_output_t *out, uint32_t dt_ms);

#endif