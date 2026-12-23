# Research results · V3

No clear first-versus-second separation in twelve cells. JPY one-session Extended loss was 85.70 versus 1.58 for LogExtended. GBP twenty-session quantile coverage was 73.8%. Stable alarms occurred on three of fifty paths. Performance matched Static.

[Protocol](docs/V3_PROTOCOL.md) · [Results and limitations](docs/V3_RESEARCH.md) · [Verification](docs/V3_FINAL_VERIFICATION.md)

---

## Historical record through V2.1

# Synthetic monitoring and retraining results

The initial stable controls at commit 475edd0 spent 45.6%, 65.2% and 84.6% of eligible sessions in alert. The original detector also counted continuing alarms at onset. Exclude its detection delays from evidence.

## Fresh seeds · bea4c17

Stable alarm occupancy ranged from 11.1% to 16.2%. Ten of twelve changed paths had a new alert within 60 sessions. The mean shift and gradual drift at seed 127 were missed. Shock and reversal share the same early path, so these are dependent observations. An alarm within the window may arise by chance. Three seeds cannot establish superiority, and changing seeds prevents attributing differences solely to the revised threshold.

The last three columns show mean absolute error in annualised decimal volatility over 395 origins. Lower is better. Delay is measured in sessions. NaN means no applicable detection or a missed shift as marked.

```
scenario  seed  false_alarm_fraction  delay  miss   static  scheduled  adaptive
  stable   107              0.111111    NaN  None 0.041389   0.045661  0.042831
  stable   117              0.148148    NaN  None 0.051407   0.052971  0.056475
  stable   127              0.162393    NaN  None 0.040728   0.044388  0.040771
   shock   107              0.047170   37.0 False 0.182142   0.117431  0.104496
   shock   117              0.009434    2.0 False 0.195090   0.149057  0.203098
   shock   127              0.122642   14.0 False 0.137597   0.117468  0.112406
    mean   107              0.047170   25.0 False 0.045385   0.051116  0.058402
    mean   117              0.009434    5.0 False 0.065754   0.056645  0.062448
    mean   127              0.122642    NaN  True 0.039684   0.044123  0.040442
 gradual   107              0.047170   36.0 False 0.146180   0.094058  0.133735
 gradual   117              0.009434    5.0 False 0.130732   0.094267  0.099152
 gradual   127              0.122642    NaN  True 0.099421   0.091655  0.088737
reversal   107              0.047170   37.0 False 0.090191   0.085813  0.080212
reversal   117              0.009434    2.0 False 0.134170   0.136615  0.208245
reversal   127              0.122642   14.0 False 0.080103   0.100984  0.101488
```

## EUR/USD retrospective replay · first frozen six-model run
Source: European Central Bank. Modified by AFRIE as documented in DATA_SOURCES.md. 1,782 origins from 2020 through 14 December 2026. The last five observations supply outcomes.

|Model|QLIKE ↓|MAE ↓|RMSE ↓|
|---|---:|---:|---:|
|GARCH|0.379114|0.024893|0.031923|
|Ridge|0.386299|0.024498|0.031512|
|HAR-inspired|0.386465|0.024463|0.031470|
|EWMA|0.400660|0.024039|0.031773|
|Boosting|0.409588|0.025000|0.032475|
|Historical|0.448785|0.024909|0.033048|

GARCH's 95% paired block interval for MAE gain over historical was −0.00108 to 0.00117, spanning zero. Nominal 90% empirical bands achieved 88.74% coverage after warmup, mean width 0.09584. Lowest FX QLIKE varied across the dot-com window (681 origins, EWMA), 2008 (256, EWMA), COVID (62, Ridge) and 2022 (257, GARCH).

Exploratory policy comparison on the same origins: the adaptive gate produced zero trials and equalled static Ridge (QLIKE 0.456636, MAE 0.023427). Scheduled refitting made 28 updates (QLIKE 0.432440, MAE 0.023536). Changing the threshold after seeing this result would contaminate the test.

# Independent simulations · 30 seeds per scenario

Detection delay conditional on detection. Columns 40 and 60 report challenger MAE by cooldown.

```
            threshold  false_alarm_fraction  detected     delay   static       40       60  promote40  rollback40
scenario                                                                                                         
clustering    3.97675               0.06006   0.60000  23.72222  0.06171  0.06019  0.06075    0.96667     0.36667
gradual       3.97675               0.06006   0.60000  27.22222  0.12640  0.11324  0.11295    1.30000     0.60000
leverage      3.97675               0.06006   0.53333  23.43750  0.05840  0.05814  0.05866    0.83333     0.33333
mean          3.97675               0.06006   0.56667  23.58824  0.06896  0.06459  0.06479    1.00000     0.40000
reversal      3.97675               0.06006   0.93333  12.39286  0.10144  0.10410  0.10363    1.03333     0.50000
shock         3.97675               0.06006   0.93333  12.39286  0.16200  0.14813  0.14791    1.33333     0.43333
stable        3.97675               0.05878       NaN       NaN  0.05536  0.05545  0.05599    0.53333     0.26667
```

The stable control spent 5.88% of eligible sessions in alert. Abrupt shock and reversal coincide for the first 100 sessions, so their identical detection rates are expected. Cooldown 40 reduced mean error on abrupt shocks but increased it during temporary shocks. Differences are descriptive, with shared random paths across scenarios.
