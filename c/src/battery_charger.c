#include "battery_charger.h"
    
static void enter(charger_ctx_t *c, charger_state_t s)
{
    c->state = s;
    c->state_time_ms = 0;
    c->term_timer_ms = 0;
}

static void set_fault(charger_ctx_t *c, charger_fault_t f)
{
    c->fault = f;
    enter(c, Charger_Fault);
}

/* Faktor 1.0 .. 0.0 zwischen t_derate_start und t_max_charge */
static float derate_factor(const charger_config_t *cfg, float temp)
{
    if (temp <= cfg->t_derate_start) return 1.0f;
    if (temp >= cfg->t_max_charge)   return 0.0f;
    return (cfg->t_max_charge - temp) /
           (cfg->t_max_charge - cfg->t_derate_start);
}

void charger_init(charger_ctx_t *ctx, const charger_config_t *cfg)
{
    ctx->cfg = *cfg;
    ctx->fault = Charger_Fault_None;
    ctx->charge_time_ms = 0;
    enter(ctx, Charger_Idle);
}

void charger_reset(charger_ctx_t *ctx)
{
    ctx->fault = Charger_Fault_None;
    ctx->charge_time_ms = 0;
    enter(ctx, Charger_Idle);
}

void charger_step(charger_ctx_t *c, const charger_input_t *in,
                  charger_output_t *out, uint32_t dt_ms)
{
    const charger_config_t *cfg = &c->cfg;
    bool temp_ok = (in->temperature_c >= cfg->t_min_charge) &&
                   (in->temperature_c <  cfg->t_max_charge);

    c->state_time_ms += dt_ms;

    /* ---- Sicherheitsprüfungen in allen aktiven Zuständen ---- */
    if (c->state != Charger_Idle && c->state != Charger_Fault) {
        if (in->voltage_v > cfg->v_ov_limit)
            set_fault(c, Charger_Fault_Overvoltage);
        else if (in->current_a > cfg->i_oc_limit)
            set_fault(c, Charger_FAULT_OVERCURRENT);
        else if (in->temperature_c >= cfg->t_max_charge)
            set_fault(c, Charger_FAULT_OVERTEMP);
        else if (in->temperature_c < cfg->t_min_charge)
            set_fault(c, Charger_FAULT_UNDERTEMP);
        else if (!in->enable)
            enter(c, Charger_Idle);
    }
    /* ---- Zustandsautomat ---- */
    switch (c->state) {
    case Charger_Idle:
        if (in->enable && temp_ok) {
            c->charge_time_ms = 0;
            if (in->voltage_v < cfg->v_precharge_thr) enter(c, Charger_Precharge);
            else if (in->voltage_v >= cfg->v_recharge) enter(c, Charger_Done);
            else                                       enter(c, Charger_CC);
        }
        break;

    case Charger_Precharge:
        if (in->voltage_v >= cfg->v_precharge_thr)
            enter(c, Charger_CC);
        else if (c->state_time_ms > cfg->precharge_timeout_ms)
            set_fault(c, Charger_FAULT_TIMEOUT);   /* Zelle defekt? */
        break;

    case Charger_CC:
        c->charge_time_ms += dt_ms;
        if (in->voltage_v >= cfg->v_cv - cfg->v_cv_hyst)
            enter(c, Charger_CV);
        break;

    case Charger_CV:
        c->charge_time_ms += dt_ms;
        if (in->current_a < cfg->i_term) {
            c->term_timer_ms += dt_ms;
            if (c->term_timer_ms >= cfg->term_hold_ms)
                enter(c, Charger_Done);
        } else {
            c->term_timer_ms = 0;
        }
        break;

    case Charger_Done:
        if (in->voltage_v < cfg->v_recharge && in->enable && temp_ok) {
            c->charge_time_ms = 0;
            enter(c, Charger_CC);
        }
        break;

    case Charger_Fault:
        break;  /* nur charger_reset() verlässt den Zustand */
    }

    if ((c->state == Charger_CC || c->state == Charger_CV) &&
        c->charge_time_ms > cfg->charge_timeout_ms)
        set_fault(c, Charger_FAULT_TIMEOUT);

    /* ---- Sollwerte ausgeben ---- */
    float k = derate_factor(cfg, in->temperature_c);

    switch (c->state) {
    case Charger_Precharge:
        out->voltage_set_v = cfg->v_cv;
        out->current_set_a = cfg->i_precharge * k;
        break;
    case Charger_CC:
    case Charger_CV:
        out->voltage_set_v = cfg->v_cv;
        out->current_set_a = cfg->i_cc * k;
        break;
    default:   /* Charger_Idle, Charger_Done, Charger_Fault: Ausgang aus */
        out->voltage_set_v = 0.0f;
        out->current_set_a = 0.0f;
        break;
    }
    out->state = c->state;
    out->fault = c->fault;
}
