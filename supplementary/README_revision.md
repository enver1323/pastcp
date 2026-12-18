# Additions to the supplement for the revision

Everything here was computed after all runs, on results already in the supplement or on new synthetic draws. Nothing
in the original supplement was changed, and no pre-specified run was repeated.

`supplementary_notes.pdf` holds the analyses that the restructured paper no longer carries in its appendix (a second axiom, a class
with random walks, the development on four other series and the two pilot runs, further audits of Run L, the zone table of the
sixth run and, since round 8, the stated offset at other safety factors, the audits of inputs within states, the label simulation
behind what pooled checks cannot see, the direct check of Theorem 1, details of coverage by weekday and, since round 9, the table of costs at the threshold). The paper and the notes no
longer name script, protocol or output files; this README is where each script is tied to what it produces. Its numbering carries the prefix N; plain numbers there are the paper's. Table numbers in the `Used for` column below
are those of the version in which each script was written; `notes_for_authors.md` maps them to the restructured paper.

| File | What it does | Used for |
|---|---|---|
| `revision_threshold_costs.py` | The certificate with known costs on the five synthetic scenarios, 500 new pasts each: Kolmogorov costs with the two-sided constant, the same with Theorem 1's constant, and costs at the target's 0.9-quantile. Independent of `whatpast_experiments.py`. | Table 5 (`tab_thr_body.tex`) |
| `revision_audits.py` | (1) The rate SD-WF+ selected in the third run against the measured profile. (2) The fourth run's low quarters: clustering by series and calendar quarter, intervals from resampling series. (3) The stated-drift menu at confidence delta/T. Reads the supplement's result files only. | Table 11 (`tab_rates_body.tex`), Appendix E.5, Remark 3 |
| `revision_target_audit.py` | Coverage given the past on the certified periods of both runs: the mean coverage of the periods that follow each state known the period before (previous period below 0.8, mean of the previous three, place in the cycle), which estimates their mean coverage given the past without bias; series-bootstrap intervals; per-series shortfalls against a noise baseline. Reads the per-day files only. Round 2. | Table 18 (`tab_target_body.tex`), Section 8 item 5, Table 1's last row |
| `revision_state_certificate.py` | The certificate given a state (Theorem 2) on Run S's 311 client series: past days weighted only if they share the target's state (the previous day's tail), water level fixed per series and state from the burn-in. Needs the public electricity file of Lai et al. (2018), `electricity.txt.gz` (github.com/laiguokun/multivariate-time-series-data), which reproduces Run S's stored daily coverage to rounding. Computed after the runs. | Superseded in round 4 by `revision_state_levels.py`; kept because its outputs feed the time-scale reading |
| `revision_state_audit.py` | Run S against the certificate given a state: coverage given the past by state, within 30-day blocks, by days since the last day below 0.8; and question 1 (a constant c0 from each burn-in). Writes `state_certificate/`. | Table 18, the time-scale reading in Appendix E.5, Section 8 item 5 |
| `revision_state_levels.py` | Round 4. Theorem 2 exactly as stated, with a level per state: the 180-day burn-in states phi, each state's share and, per state, the smallest alpha in {0.20, ..., 0.40} that share can pay for, with its water level; the burn-in then carries no weight; kappa^2 includes the deterministic bound sigma*mu/kappa on the allowance. Also records the weekly-cycle term under state weights and under age weights. Writes `state_levels/levels_col*.csv.gz`. | Table 16, Section 8 item 5, Appendix E.5 |
| `revision_state_sim.py` | Round 4. Theorem 2 where the truth is known: an observed Markov state, drift, shocks shared within a period, exact laws given the state; two worlds (inputs as stated, inputs broken). Writes `revision_state_sim.csv`. | Table 17, Section 8 item 5 |
| `revision_state_levels_audit.py` | Round 4. Run S, Run S withheld after bad days, and the level-per-state certificate on each rule's qualifying series; why more series qualify (label gap); the burn-in's cost by time; the cycle term; the simulation's table. Writes `state_levels_audit/`. | Tables 16 and 17 (`tab_levels_body.tex`, `tab_sim_body.tex`) |
| `revision_state_menu.py` | Round 5. One set of inputs, three ways to treat the state's effect on the next day: ignore it (pooled certificate at 0.8), state it (an offset per state from the burn-in, either lowering the promise or raising the level; Theorem 1(ii)), or certify it (Theorem 2, a level per state). Each input is stated for the law it bounds (dispersion pooled and per state); every rule pays the weekly cycle in its level as the stated amplitude times the realised imbalance of its weights over the week. Writes `state_menu/menu_col*.csv.gz`; the same file runs the fifth run on traffic. | Tables 16 and 18, Section 8 item 5 |
| `revision_state_menu_audit.py` | Round 5. The three ways on the series where all qualify (per-series means; significance by two standard errors); how often the stated offset was exceeded; the cycle term against what the level paid; the sufficiency audit within states. Writes `state_menu_audit/`. | Tables 16 and 18 (`tab_statemenu_body.tex`, `tab_suff_body.tex`) |
| `revision_state_inputs_audit.py` | Round 5. Dispersion and drift within each state against the stated inputs. Writes `state_menu_audit/inputs_within_states.csv`. | Appendix E.5 |
| `revision_state_sim2.py` | Round 5. Theorem 2 where the truth is known and the state is computed from the scores, with persistent shocks; exact coverage given the state and given the past (grid filter); five worlds (drift 0.5 to 4 times stated; the state's effect growing after the burn-in). Writes `sim2/`. | Table 17, Section 8 item 5 |
| `traffic_protocol.md`, `traffic_protocol.sha256`, `revision_traffic_checks.py` | Round 5. The fifth run, fixed and hashed before any traffic day was scored, and its checks. Writes `traffic/`. | Appendix E.7, Section 8 item 4 |
| `figures_round6.py` | The paper's three one-column figures. Figure 1: real data, Run S's stored daily files (`results/confirm4`): coverage of each 90-day quarter of each qualifying series under split conformal at the nominal level and under the certificate. Figure 2: what past each rule selected for one prediction, drawn from the outputs of `past_selected.py`. Figure 5: the simulated pasts of `results/synthetic_validity_raw.csv`, nine rules, interval bars, in three worlds (round 8 adds the oscillating one; round 9 labels the certificate's rows by what each is given, the true costs or a learned rate). Run from the command line it reproduces the three files pixel for pixel. | Figures 1, 2 and 5 (`fig_teaser.pdf`, `fig_past.pdf`, `fig_condcov.pdf`) |
| `past_selected.py` | For one electricity client series and one target hour, picked by a stated rule (series in file order with a bad day, at least 740 days in, on which both certificates were issued; its last such day), the weight each rule puts on each past score and day: split conformal, NexCP, HopCPT and DistMatch (our re-implementations; DistMatch at the released configuration's match threshold 0.1, and at 0.5), the pooled certificate and the certificate given the state (as `revision_state_menu.py` computes them, checked against the stored levels). The optional last argument K takes the (K+1)-th qualifying series; K = 0 is the figure's (column 3, day 1,059). Needs `jax`, scikit-learn and `gcc`. About two minutes a series on two cores. Writes `results_revision/past_selected/` (K = 0) and `results_revision/past_selected_series/kK/`, each with per-day and per-score weights. No coverage number is taken from the two learned rules. | Figure 2, Appendix E.1 |
| `revision_feedback.py` | Rounds 8 and 9, after the runs. What uncertified rules that react to the data control, and what they leave. (A) On Run S's 168 qualifying series: ACI with one threshold a day, aimed at 0.80 to 0.85 at the step of the runs (0.005) and aimed at 0.80 with steps 0.01, 0.02 and 0.05: share of quarters below 0.8, the lowest quarter, the spread of quarters, the threshold relative to split conformal's at level 0.8, the share of days with an unbounded threshold, and the lag-one autocorrelation of daily coverage, beside the certificate's. (B) A state the rules see and one they do not, on the three data sets: a rule's daily coverage replaces the pooled certificate's in a temporary copy of the rule files' results, and `revision_state_account.py`, unchanged, is run on the copy with the paper's arguments, so the effect of a bad day, the margins after bad and good days, the shortfall relative to the weekday and their intervals are on the same series and days as the paper's account. Rules: ACI aimed at 0.8 with steps 0.005, 0.01, 0.02 and 0.05, and a 28-day window calibrated within the target's state. (C) Each rule's coverage given the past in each simulated world. Writes `results_revision/feedback/feedback.json`, the accounts (`account_aci_step*_*`, `account_within_state_*`), and the table bodies `tab_aci_targets_body.tex`, `tab_feedback_rules_body.tex`, `tab_effect_rules_body.tex` and `tab_effect_weekday_body.tex`; `--tables-only` rewrites the tables from the stored json. Deterministic; about ten minutes. | Section 4.1, Table 3, and the two tables of Appendix D.6 |
| `past_selected_table.py` | Round 7. Formats the eight series' results as the table of Appendix E.1 (effective number of scores, computed per score; share of weight older than the certificate's window). | Table of Appendix E.1 |
| `revision_runS_online.py` | Round 7, after the run. NexCP and ACI on Run S's 168 qualifying series, on the same certified days and quarters as the body's table: ACI as in the third run (step 0.005, the quantile of the last 28 days), hourly and in a day-ahead form (one threshold a day), each at the nominal level and at the certificate's level of the day. Also a benchmark: each series' days in random order, 200 times, to see how far quarters spread when only the order in time is removed. Reproduces the stored 1.5% and 50.6% of quarters below 0.8 for the certificate and split conformal. | Table 2 (NexCP and ACI rows), Figure 1's caption, Section 4.1, Appendix D |
| `revision_state_account.py` | Round 6. The account of the state's effect: for each series the state's effect of a bad day (a paired contrast on the pooled threshold), each rule's margins per state, parity, the unpaid part of the stated offset, the model-based share of series truly below a promise, the offset at other safety factors, and the shortfall of a state relative to refinements; 95% intervals from a bootstrap over 28-day calendar blocks (and series). Writes `account.json`. `revision_state_account.hashed.py` is the version hashed for the sixth run; `isone_deviation.diff` is the difference (three guards for an empty quantity). | Tables 16, 18, 19; Section 8 items 5 and 6 |
| `revision_offset_raw.py` | Round 6. The burn-in's raw drop behind each stated offset (for the safety-factor sensitivity). Imports the rule file unchanged. | Table 19 |
| `revision_account_tables.py` | Round 6. Formats the three accounts as the paper's tables and describes each New England zone; in the restructured version also the body's compact table (`tab_effect_body.tex`, the same numbers as the full account). Formatting and description only. | Table 3; the account, factor, ladder and sixth-run tables of Appendix D; the zone table of the supplementary notes |
| `isone_protocol.md`, `isone_protocol.sha256`, `isone_prepare.py`, `isone_checks.py`, `isone_deviation.md` | Round 6. The sixth run on the eight ISO New England load zones (GEFCom2017, github.com/camroach87/gefcom2017data): protocol, hashes taken before scoring, data preparation, the checks, and the one deviation. Results in `results_revision/isone/`. | Appendix E.8, Tables 25 and 26 |
| `revision_general_check.py` | A direct check of Theorem 1 with fixed weights and days as observations (shared day shocks, drift at the threshold). | Appendix D |
| `figures_revision.py` | Redraws `fig_waterfill.pdf`, `fig_evidence.pdf`, `fig_readings.pdf` (with PNG copies). The panels and data files are those of `figures_main.py`, regrouped; the water-filling schematic uses Theorem 1's constant. | Figures 2, 3, 5 |
| `results_revision/` | Outputs of the first three scripts. | |
| `removed_rows/` | The table bodies of the synthetic and development-series tables as they were, with the five re-implemented learned-similarity rows that the revision withdraws. | |

## Running

Python 3 with numpy, scipy, pandas and matplotlib.

    python revision_threshold_costs.py results_revision
    python revision_audits.py <path to supplement>/results results_revision
    python revision_general_check.py results_revision
    python revision_target_audit.py <path to supplement>/results results_revision
    python revision_state_certificate.py <path to supplement> electricity.txt.gz results_revision/state_certificate
    python revision_state_audit.py <path to supplement>/results results_revision/state_certificate results_revision/state_certificate
    python revision_state_levels.py <path to supplement> electricity.txt.gz results_revision/state_levels
    python revision_state_sim.py results_revision 2000
    python revision_state_menu.py <path to supplement> electricity.txt.gz results_revision/state_menu --columns-from <path to supplement>/results/confirm4
    python revision_state_menu_audit.py results_revision/state_menu <path to supplement>/results/confirm4 results_revision/state_menu_audit
    python revision_state_inputs_audit.py <path to supplement> electricity.txt.gz results_revision/state_menu_audit results_revision/state_menu
    python revision_state_sim2.py <path to supplement> . results_revision/sim2 3000 m1   (and m0.5, m2, m4, grow)
    python revision_state_menu.py <path to supplement> traffic.txt.gz results_revision/traffic
    python revision_traffic_checks.py results_revision/traffic results_revision/traffic
    python revision_offset_raw.py <path to supplement> electricity.txt.gz results_revision/state_menu results_revision/electricity_raw_drops.csv
    python revision_state_account.py results_revision/state_menu results_revision/account_electricity --runs <path to supplement>/results/confirm4 --drops results_revision/electricity_raw_drops.csv
    python revision_state_account.py results_revision/traffic results_revision/account_traffic --drops results_revision/traffic_raw_drops.csv
    python isone_prepare.py gefcom.rda isone_hourly.csv.gz          (needs pyreadr)
    python revision_state_menu.py <path to supplement> isone_hourly.csv.gz results_revision/isone
    python revision_state_account.py results_revision/isone results_revision/isone/account --calendar-only
    python isone_checks.py results_revision/isone/account
    python revision_account_tables.py results_revision results_revision/account_tables
    python past_selected.py <path to supplement> electricity.txt.gz results_revision/state_menu results_revision/past_selected     (needs jax, gcc)
    python past_selected.py <path to supplement> electricity.txt.gz results_revision/state_menu results_revision/past_selected_series/k1 1     (and k2 ... k7)
    python past_selected_table.py results_revision
    python revision_runS_online.py <path to supplement> electricity.txt.gz <path to supplement>/results results_revision/runS_online
    python revision_feedback.py <path to supplement> <path to supplement>/results results_revision electricity.txt.gz traffic.txt.gz isone_hourly.csv.gz results_revision/feedback     (about ten minutes; then rerun revision_account_tables.py, which reads the feedback rows)
    python figures_round6.py <path to supplement>/results . results_revision/past_selected
    python revision_state_levels_audit.py <path to supplement> results_revision/state_levels results_revision/revision_state_sim.csv results_revision/state_levels_audit
    python figures_revision.py <path to supplement>/results figures

Seeds are fixed in the scripts; each finishes in under a minute, except `past_selected.py` and `revision_feedback.py` (minutes).

## What the audits read

- `results/confirm3/daily_<zone>_alpha0.2.csv`: columns `mu` (water level), `active` (days weighted), `tau` (label
  allowance), for the rows of the certified rule. The selected rate is `mu / active`.
- `results/stated/dev_profile.csv`: Kolmogorov distance between two 28-day blocks by lag; the value at 364 days is the
  floor. The weighted means use each series' median certificate and the profile's lags up to the days weighted.
- `results/confirm4/daily_col*.csv.gz`: a quarter is 90 consecutive evaluation days with at least 45 certified, as in
  the fourth run's protocol.
