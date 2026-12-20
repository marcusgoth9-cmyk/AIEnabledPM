/* Beispiel / Simulation mit einem sehr groben Akkumodell (PC-Test) */
#include <stdio.h>
#include "battery_charger.h"

int main(void)
{
    const charger_config_t cfg = {
        .v_cv = 16.8f, .v_cv_hyst = 0.05f, .v_precharge_thr = 12.0f,
        .v_recharge = 16.2f, .v_ov_limit = 17.2f,
        .i_cc = 2.0f, .i_precharge = 0.2f, .i_term = 0.1f, .i_oc_limit = 3.0f,
        .t_min_charge = 0.0f, .t_derate_start = 40.0f, .t_max_charge = 50.0f,
        .term_hold_ms = 5000, .precharge_timeout_ms = 1800000,
        .charge_timeout_ms = 14400000
    };
    charger_ctx_t ctx; charger_input_t in; charger_output_t out;
    charger_init(&ctx, &cfg);

    float v_oc = 13.0f;                 /* Leerlaufspannung Akku  */
    const float r_i = 0.15f;            /* Innenwiderstand        */
    in.enable = true; in.temperature_c = 25.0f;
    in.voltage_v = v_oc; in.current_a = 0.0f;

    for (uint32_t t = 0; t < 20000000u; t += 1000) {   /* 1 s Takt */
        charger_step(&ctx, &in, &out, 1000);

        /* "Netzteil": CC/CV in Hardware nachgebildet */
        float i = out.current_set_a;
        if (out.voltage_set_v <= 0.0f) i = 0.0f;
        else if (v_oc + i * r_i > out.voltage_set_v)
            i = (out.voltage_set_v - v_oc) / r_i;
        if (i < 0.0f) i = 0.0f;
        v_oc += i * 0.004f * (16.85f - v_oc);     /* grob: Ladung erhöht Spannung */
        in.current_a = i; in.voltage_v = v_oc + i * r_i;

        if (t % 600000 == 0 || out.state == Charger_Done)
            printf("t=%6us state=%d V=%.2f I=%.2f  Vset=%.2f Iset=%.2f\n",
                   t/1000, out.state, in.voltage_v, in.current_a,
                   out.voltage_set_v, out.current_set_a);
        if (out.state == Charger_Done || out.state == Charger_Fault) break;
    }
    return 0;
}