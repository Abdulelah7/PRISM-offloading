# Results (30 seeds unless stated)

## Main comparison: mean ± SD [95% bootstrap CI]

| Method | Energy (J) | Latency (s) | Success (%) | Confirmation (s) |
|---|---|---|---|---|
| EEDTO | 1940.6 ± 53.4 [1922.4, 1960.3] | 1754.3 ± 43.8 [1739.3, 1770.5] | 95.8 ± 0.6 [95.6, 96.0] | 33.0 ± 0.0 [33.0, 33.0] |
| Valitabar | 1378.9 ± 66.3 [1356.3, 1401.9] | 1484.7 ± 54.6 [1465.9, 1503.6] | 90.5 ± 0.7 [90.3, 90.8] | 18.0 ± 0.0 [18.0, 18.0] |
| Hosseinpour | 1374.9 ± 66.3 [1352.3, 1397.9] | 1484.7 ± 54.6 [1465.9, 1503.6] | 90.5 ± 0.7 [90.3, 90.8] | 23.0 ± 0.0 [23.0, 23.0] |
| Peng | 1255.1 ± 32.2 [1244.0, 1266.2] | 1367.4 ± 29.3 [1357.1, 1378.2] | 96.8 ± 0.6 [96.6, 97.0] | 28.9 ± 0.2 [28.9, 29.0] |
| Cao | 1269.2 ± 41.3 [1254.7, 1284.0] | 1463.9 ± 30.8 [1452.8, 1475.0] | 97.2 ± 0.4 [97.1, 97.4] | 16.1 ± 0.2 [16.0, 16.2] |
| Lyap-Rep | 1437.4 ± 78.8 [1409.4, 1465.0] | 1642.1 ± 133.3 [1594.8, 1689.5] | 97.8 ± 0.3 [97.7, 97.9] | 10.7 ± 0.9 [10.4, 11.0] |
| Lyap-LastOutcome | 1345.0 ± 119.8 [1303.0, 1387.7] | 1483.3 ± 182.7 [1421.9, 1550.4] | 97.7 ± 0.3 [97.6, 97.9] | 11.7 ± 1.3 [11.2, 12.1] |
| PRISM-GreedyRepair | 1164.2 ± 29.0 [1154.1, 1174.8] | 1316.8 ± 28.4 [1307.0, 1327.3] | 97.8 ± 0.3 [97.6, 97.9] | 12.6 ± 0.1 [12.6, 12.7] |
| PRISM-Exact | 1163.9 ± 29.2 [1153.5, 1174.4] | 1316.2 ± 28.5 [1306.3, 1326.6] | 97.8 ± 0.3 [97.6, 97.9] | 12.6 ± 0.1 [12.6, 12.7] |
| Oracle | 714.8 ± 13.0 [710.3, 719.3] | 953.7 ± 11.5 [949.8, 957.7] | 98.6 ± 0.1 [98.6, 98.7] | 15.3 ± 0.0 [15.3, 15.3] |

## Paired Wilcoxon signed-rank tests, PRISM-GreedyRepair vs. each method (two-sided, Holm-adjusted per metric); r = matched-pairs rank-biserial effect size

| Method | energy: diff (%), p, r | latency: diff (%), p, r | success: diff (%), p, r | confirm: diff (%), p, r |
|---|---|---|---|---|
| EEDTO | -40.0, 1e-08, -1.00 | -24.9, 1e-08, -1.00 | +1.9 (abs.), 1e-05, +1.00 | -61.7, 1e-05, -1.00 |
| Valitabar | -15.6, 1e-08, -1.00 | -11.3, 1e-08, -1.00 | +7.3 (abs.), 1e-05, +1.00 | -29.8, 1e-05, -1.00 |
| Hosseinpour | -15.3, 1e-08, -1.00 | -11.3, 1e-08, -1.00 | +7.3 (abs.), 1e-05, +1.00 | -45.1, 1e-05, -1.00 |
| Peng | -7.2, 1e-08, -0.99 | -3.7, 1e-08, -0.99 | +0.9 (abs.), 1e-05, +1.00 | -56.3, 1e-05, -1.00 |
| Cao | -8.3, 1e-08, -1.00 | -10.0, 1e-08, -1.00 | +0.5 (abs.), 1e-05, +0.99 | -21.4, 1e-05, -1.00 |
| Lyap-Rep | -19.0, 1e-08, -1.00 | -19.8, 1e-08, -1.00 | -0.0 (abs.), 1, -0.05 | +18.5, 1e-05, +1.00 |
| Lyap-LastOutcome | -13.4, 1e-08, -1.00 | -11.2, 1e-08, -1.00 | +0.0 (abs.), 1, -0.02 | +8.2, 0.0002, +0.74 |
| Oracle | +62.9, 1e-08, +1.00 | +38.1, 1e-08, +1.00 | -0.8 (abs.), 1e-05, -1.00 | -17.5, 1e-05, -1.00 |

## Long-term constraint satisfaction in the base scenario (bounds: violation share ≤ 0.20, success ≥ 90%, confirmation ≤ 20 s)

| Method | Deadline-violation share | Success (%) | Confirmation (s) | Offloaded tasks per slot |
|---|---|---|---|---|
| EEDTO | 0.233 | 95.83 | 33.00 | 5.00 |
| Valitabar | 0.095 | 90.50 | 18.00 | 5.00 |
| Hosseinpour | 0.095 | 90.50 | 23.00 | 5.00 |
| Peng | 0.032 | 96.82 | 28.94 | 3.37 |
| Cao | 0.029 | 97.22 | 16.07 | 2.23 |
| Lyap-Rep | 0.022 | 97.77 | 10.66 | 2.06 |
| Lyap-LastOutcome | 0.023 | 97.75 | 11.68 | 2.47 |
| PRISM-GreedyRepair | 0.022 | 97.76 | 12.63 | 2.85 |
| PRISM-Exact | 0.022 | 97.75 | 12.65 | 2.86 |
| Oracle | 0.014 | 98.60 | 15.32 | 3.93 |

## Ablation (base scenario)

| Variant | Energy (J) | Latency (s) | Success (%) | Confirmation (s) |
|---|---|---|---|---|
| PRISM-GreedyRepair | 1164.2 ± 29.0 | 1316.8 ± 28.4 | 97.8 ± 0.3 | 12.6 ± 0.1 |
| No prediction | 1284.2 ± 37.8 | 1390.2 ± 31.9 | 97.8 ± 0.4 | 12.0 ± 0.1 |
| No reputation | 1164.4 ± 28.8 | 1316.9 ± 28.4 | 97.8 ± 0.3 | 12.6 ± 0.1 |
| No blockchain control | 1162.0 ± 29.4 | 1316.6 ± 28.8 | 97.8 ± 0.3 | 17.6 ± 0.1 |
| No reliability queue | 1164.2 ± 29.0 | 1316.8 ± 28.4 | 97.8 ± 0.3 | 12.6 ± 0.1 |
| Lyap-Rep | 1437.4 ± 78.8 | 1642.1 ± 133.3 | 97.8 ± 0.3 | 10.7 ± 0.9 |
| Lyap-LastOutcome | 1345.0 ± 119.8 | 1483.3 ± 182.7 | 97.7 ± 0.3 | 11.7 ± 1.3 |
| Oracle | 714.8 ± 13.0 | 953.7 ± 11.5 | 98.6 ± 0.1 | 15.3 ± 0.0 |

## Failure severity (degraded failure probability scale)

| x | Method | energy | latency | success |
|---|---|---|---|---|
| 0.5 | PRISM-GreedyRepair | 948.6 | 1144.9 | 97.3 |
| 0.5 | No prediction | 998.3 | 1172.5 | 97.2 |
| 0.5 | Lyap-Rep | 1412.3 | 1685.6 | 98.2 |
| 0.5 | Lyap-LastOutcome | 1148.7 | 1291.8 | 98.1 |
| 0.5 | Oracle | 712.3 | 950.6 | 98.6 |
| 0.5 | Peng | 1185.6 | 1279.2 | 98.1 |
| 0.5 | Cao | 1137.0 | 1347.8 | 97.9 |
| 0.5 | Hosseinpour | 1019.3 | 1194.6 | 94.4 |
| 0.75 | PRISM-GreedyRepair | 1095.7 | 1272.9 | 97.8 |
| 0.75 | No prediction | 1169.5 | 1310.5 | 97.7 |
| 0.75 | Lyap-Rep | 1439.8 | 1682.0 | 97.9 |
| 0.75 | Lyap-LastOutcome | 1293.1 | 1447.6 | 97.9 |
| 0.75 | Oracle | 714.7 | 953.6 | 98.6 |
| 0.75 | Peng | 1219.3 | 1320.2 | 97.6 |
| 0.75 | Cao | 1215.7 | 1422.7 | 97.4 |
| 0.75 | Hosseinpour | 1197.3 | 1339.4 | 92.5 |
| 1.0 | PRISM-GreedyRepair | 1164.2 | 1316.8 | 97.8 |
| 1.0 | No prediction | 1284.2 | 1390.2 | 97.8 |
| 1.0 | Lyap-Rep | 1437.4 | 1642.1 | 97.8 |
| 1.0 | Lyap-LastOutcome | 1345.0 | 1483.3 | 97.7 |
| 1.0 | Oracle | 714.8 | 953.7 | 98.6 |
| 1.0 | Peng | 1255.1 | 1367.4 | 96.8 |
| 1.0 | Cao | 1269.2 | 1463.9 | 97.2 |
| 1.0 | Hosseinpour | 1374.9 | 1484.7 | 90.5 |
| 1.25 | PRISM-GreedyRepair | 1222.8 | 1369.8 | 97.7 |
| 1.25 | No prediction | 1366.8 | 1475.1 | 98.0 |
| 1.25 | Lyap-Rep | 1492.3 | 1711.4 | 97.5 |
| 1.25 | Lyap-LastOutcome | 1435.4 | 1585.5 | 97.6 |
| 1.25 | Oracle | 714.9 | 953.9 | 98.6 |
| 1.25 | Peng | 1284.1 | 1402.4 | 96.4 |
| 1.25 | Cao | 1315.5 | 1503.5 | 97.0 |
| 1.25 | Hosseinpour | 1558.6 | 1634.6 | 88.5 |
| 1.5 | PRISM-GreedyRepair | 1258.5 | 1409.2 | 97.5 |
| 1.5 | No prediction | 1413.4 | 1513.6 | 97.7 |
| 1.5 | Lyap-Rep | 1551.5 | 1778.0 | 97.2 |
| 1.5 | Lyap-LastOutcome | 1604.3 | 1760.0 | 97.8 |
| 1.5 | Oracle | 714.9 | 953.9 | 98.6 |
| 1.5 | Peng | 1322.2 | 1445.2 | 95.9 |
| 1.5 | Cao | 1358.5 | 1544.1 | 96.8 |
| 1.5 | Hosseinpour | 1731.5 | 1775.0 | 86.5 |

## Failure correlation (mean bad-phase length multiplier, stationary share fixed)

| x | Method | energy | latency | success |
|---|---|---|---|---|
| 0.5 | PRISM-GreedyRepair | 1274.6 | 1387.4 | 97.7 |
| 0.5 | No prediction | 1284.8 | 1391.1 | 97.8 |
| 0.5 | Lyap-Rep | 1452.1 | 1631.1 | 97.6 |
| 0.5 | Lyap-LastOutcome | 1379.9 | 1534.3 | 97.8 |
| 0.5 | Oracle | 714.6 | 953.7 | 98.6 |
| 0.5 | Peng | 1306.1 | 1385.0 | 97.1 |
| 0.5 | Cao | 1310.5 | 1494.1 | 97.1 |
| 0.5 | Hosseinpour | 1367.0 | 1478.4 | 90.6 |
| 1 | PRISM-GreedyRepair | 1164.2 | 1316.8 | 97.8 |
| 1 | No prediction | 1284.2 | 1390.2 | 97.8 |
| 1 | Lyap-Rep | 1437.4 | 1642.1 | 97.8 |
| 1 | Lyap-LastOutcome | 1345.0 | 1483.3 | 97.7 |
| 1 | Oracle | 714.8 | 953.7 | 98.6 |
| 1 | Peng | 1255.1 | 1367.4 | 96.8 |
| 1 | Cao | 1269.2 | 1463.9 | 97.2 |
| 1 | Hosseinpour | 1374.9 | 1484.7 | 90.5 |
| 2 | PRISM-GreedyRepair | 1073.7 | 1247.1 | 98.0 |
| 2 | No prediction | 1273.5 | 1381.1 | 97.9 |
| 2 | Lyap-Rep | 1420.8 | 1653.8 | 98.0 |
| 2 | Lyap-LastOutcome | 1372.3 | 1535.2 | 97.9 |
| 2 | Oracle | 714.9 | 953.9 | 98.6 |
| 2 | Peng | 1175.2 | 1310.9 | 97.2 |
| 2 | Cao | 1221.7 | 1417.5 | 97.5 |
| 2 | Hosseinpour | 1363.6 | 1474.1 | 90.6 |
| 4 | PRISM-GreedyRepair | 1031.4 | 1207.6 | 98.3 |
| 4 | No prediction | 1292.3 | 1397.5 | 97.7 |
| 4 | Lyap-Rep | 1399.3 | 1681.2 | 98.4 |
| 4 | Lyap-LastOutcome | 1335.5 | 1537.3 | 97.8 |
| 4 | Oracle | 713.9 | 953.8 | 98.6 |
| 4 | Peng | 1077.1 | 1243.8 | 97.4 |
| 4 | Cao | 1140.8 | 1355.1 | 97.6 |
| 4 | Hosseinpour | 1369.2 | 1479.2 | 90.5 |

## Filter misspecification: assumed p^{f,B} scale

| x | Method | energy | latency | success |
|---|---|---|---|---|
| 0.5 | PRISM-GreedyRepair | 1070.1 | 1249.5 | 96.2 |
| 0.75 | PRISM-GreedyRepair | 1129.5 | 1302.3 | 97.4 |
| 1.0 | PRISM-GreedyRepair | 1164.2 | 1316.8 | 97.8 |
| 1.25 | PRISM-GreedyRepair | 1190.6 | 1339.9 | 98.0 |
| 1.5 | PRISM-GreedyRepair | 1197.7 | 1352.4 | 98.0 |
| 2.0 | PRISM-GreedyRepair | 1212.6 | 1382.0 | 98.2 |

## Filter misspecification: assumed g scale

| x | Method | energy | latency | success |
|---|---|---|---|---|
| 0.5 | PRISM-GreedyRepair | 1066.0 | 1260.5 | 96.5 |
| 0.75 | PRISM-GreedyRepair | 1128.3 | 1301.2 | 97.4 |
| 1.0 | PRISM-GreedyRepair | 1164.2 | 1316.8 | 97.8 |
| 1.25 | PRISM-GreedyRepair | 1202.2 | 1344.7 | 98.0 |
| 1.5 | PRISM-GreedyRepair | 1225.8 | 1362.8 | 98.1 |
| 2.0 | PRISM-GreedyRepair | 1278.6 | 1415.3 | 98.4 |

## Filter misspecification: assumed g and h scale

| x | Method | energy | latency | success |
|---|---|---|---|---|
| 0.5 | PRISM-GreedyRepair | 1135.4 | 1304.6 | 97.4 |
| 0.75 | PRISM-GreedyRepair | 1142.3 | 1308.3 | 97.5 |
| 1.0 | PRISM-GreedyRepair | 1164.2 | 1316.8 | 97.8 |
| 1.25 | PRISM-GreedyRepair | 1196.1 | 1335.8 | 97.9 |
| 1.5 | PRISM-GreedyRepair | 1212.6 | 1343.0 | 97.9 |
| 2.0 | PRISM-GreedyRepair | 1255.5 | 1370.6 | 97.9 |

## Network congestion (bandwidth scale)

| x | Method | energy | latency | success | confirm |
|---|---|---|---|---|---|
| 0.5 | Valitabar | 1595.1 | 1729.0 | 91.2 | 16.2 |
| 0.5 | Peng | 1382.8 | 1554.6 | 96.2 | 28.1 |
| 0.5 | Cao | 1429.4 | 1631.5 | 97.1 | 15.8 |
| 0.5 | PRISM-GreedyRepair | 1280.4 | 1519.1 | 97.8 | 10.5 |
| 0.75 | Valitabar | 1541.2 | 1629.5 | 89.8 | 18.0 |
| 0.75 | Peng | 1345.9 | 1464.1 | 96.8 | 28.7 |
| 0.75 | Cao | 1349.7 | 1538.7 | 97.3 | 15.9 |
| 0.75 | PRISM-GreedyRepair | 1210.7 | 1410.5 | 97.6 | 11.8 |
| 1.0 | Valitabar | 1378.9 | 1484.7 | 90.5 | 18.0 |
| 1.0 | Peng | 1255.1 | 1367.4 | 96.8 | 28.9 |
| 1.0 | Cao | 1269.2 | 1463.9 | 97.2 | 16.1 |
| 1.0 | PRISM-GreedyRepair | 1164.2 | 1316.8 | 97.8 | 12.6 |
| 1.5 | Valitabar | 1231.4 | 1361.3 | 90.9 | 18.0 |
| 1.5 | Peng | 1105.0 | 1230.9 | 96.9 | 29.2 |
| 1.5 | Cao | 1154.3 | 1350.9 | 97.2 | 16.4 |
| 1.5 | PRISM-GreedyRepair | 1009.8 | 1139.8 | 97.2 | 13.9 |
| 2.0 | Valitabar | 1167.3 | 1310.1 | 90.9 | 18.0 |
| 2.0 | Peng | 1005.6 | 1138.9 | 96.6 | 30.0 |
| 2.0 | Cao | 1091.7 | 1290.4 | 97.1 | 16.6 |
| 2.0 | PRISM-GreedyRepair | 886.6 | 1019.4 | 96.9 | 14.6 |

## Background-load bursts (share of slots with MEC capacity cut to 30%)

| x | Method | energy | latency | success | confirm |
|---|---|---|---|---|---|
| 0.0 | Valitabar | 1378.9 | 1484.7 | 90.5 | 18.0 |
| 0.0 | Peng | 1255.1 | 1367.4 | 96.8 | 28.9 |
| 0.0 | Cao | 1269.2 | 1463.9 | 97.2 | 16.1 |
| 0.0 | PRISM-GreedyRepair | 1164.2 | 1316.8 | 97.8 | 12.6 |
| 0.1 | Valitabar | 1378.0 | 1484.4 | 90.5 | 18.0 |
| 0.1 | Peng | 1258.3 | 1369.5 | 96.9 | 28.9 |
| 0.1 | Cao | 1286.3 | 1467.1 | 97.3 | 16.0 |
| 0.1 | PRISM-GreedyRepair | 1173.5 | 1320.2 | 97.8 | 12.6 |
| 0.2 | Valitabar | 1378.9 | 1484.0 | 90.5 | 18.0 |
| 0.2 | Peng | 1258.6 | 1368.4 | 96.9 | 28.9 |
| 0.2 | Cao | 1289.9 | 1466.9 | 97.3 | 16.0 |
| 0.2 | PRISM-GreedyRepair | 1184.8 | 1325.1 | 97.8 | 12.6 |
| 0.4 | Valitabar | 1391.4 | 1486.9 | 90.5 | 18.0 |
| 0.4 | Peng | 1275.7 | 1376.4 | 97.0 | 28.9 |
| 0.4 | Cao | 1302.6 | 1468.0 | 97.4 | 16.0 |
| 0.4 | PRISM-GreedyRepair | 1203.0 | 1330.3 | 97.8 | 12.7 |

## Reliability floor R_min

| x | Method | energy | success | QR |
|---|---|---|---|---|
| 0.9 | PRISM-GreedyRepair | 1164.22 | 97.76 | 0.03 |
| 0.9 | No reliability queue | 1164.22 | 97.76 | 0.03 |
| 0.95 | PRISM-GreedyRepair | 1164.22 | 97.76 | 0.11 |
| 0.95 | No reliability queue | 1164.22 | 97.76 | 0.11 |
| 0.97 | PRISM-GreedyRepair | 1164.22 | 97.76 | 0.51 |
| 0.97 | No reliability queue | 1164.22 | 97.76 | 0.51 |
| 0.98 | PRISM-GreedyRepair | 1164.22 | 97.76 | 3.07 |
| 0.98 | No reliability queue | 1164.22 | 97.76 | 3.07 |
| 0.99 | PRISM-GreedyRepair | 1164.49 | 97.76 | 9.55 |
| 0.99 | No reliability queue | 1164.22 | 97.76 | 9.54 |

## Reputation weight w_r, correct filter

| x | Method | energy | latency | success |
|---|---|---|---|---|
| 0 | PRISM-GreedyRepair | 1164.36 | 1316.94 | 97.76 |
| 2 | PRISM-GreedyRepair | 1164.22 | 1316.83 | 97.76 |
| 50 | PRISM-GreedyRepair | 1165.62 | 1318.18 | 97.77 |
| 200 | PRISM-GreedyRepair | 1169.01 | 1320.79 | 97.79 |
| 500 | PRISM-GreedyRepair | 1174.99 | 1326.40 | 97.84 |

## Reputation weight w_r, misspecified filter (p^{f,B} and g halved)

| x | Method | energy | latency | success |
|---|---|---|---|---|
| 0 | PRISM-GreedyRepair | 1044.25 | 1222.78 | 95.31 |
| 2 | PRISM-GreedyRepair | 1044.21 | 1222.73 | 95.31 |
| 50 | PRISM-GreedyRepair | 1044.61 | 1223.23 | 95.32 |
| 200 | PRISM-GreedyRepair | 1045.79 | 1224.73 | 95.35 |
| 500 | PRISM-GreedyRepair | 1047.98 | 1228.58 | 95.45 |

## Number of validators n_val

| x | Method | energy | success | confirm | throughput | n_off |
|---|---|---|---|---|---|---|
| 4 | PRISM-GreedyRepair | 1164.22 | 97.76 | 12.63 | 0.23 | 2.85 |
| 4 | No blockchain control | 1161.99 | 97.76 | 17.64 | 0.16 | 2.86 |
| 4 | Valitabar | 1378.93 | 90.50 | 18.00 | 0.28 | 5.00 |
| 4 | Cao | 1269.25 | 97.22 | 16.07 | 0.14 | 2.23 |
| 7 | PRISM-GreedyRepair | 1171.25 | 97.76 | 12.99 | 0.22 | 2.85 |
| 7 | No blockchain control | 1166.42 | 97.76 | 18.00 | 0.16 | 2.85 |
| 7 | Valitabar | 1389.06 | 90.50 | 18.38 | 0.27 | 5.00 |
| 7 | Cao | 1271.71 | 97.22 | 16.45 | 0.14 | 2.23 |
| 10 | PRISM-GreedyRepair | 1177.66 | 97.78 | 13.34 | 0.21 | 2.84 |
| 10 | No blockchain control | 1170.34 | 97.78 | 18.35 | 0.15 | 2.84 |
| 10 | Valitabar | 1401.43 | 90.50 | 18.75 | 0.27 | 5.00 |
| 10 | Cao | 1274.71 | 97.22 | 16.82 | 0.13 | 2.23 |
| 13 | PRISM-GreedyRepair | 1186.95 | 97.78 | 13.69 | 0.21 | 2.83 |
| 13 | No blockchain control | 1176.56 | 97.78 | 18.70 | 0.15 | 2.83 |
| 13 | Valitabar | 1416.06 | 90.50 | 19.12 | 0.26 | 5.00 |
| 13 | Cao | 1278.27 | 97.22 | 17.20 | 0.13 | 2.23 |
| 16 | PRISM-GreedyRepair | 1197.51 | 97.80 | 14.03 | 0.20 | 2.81 |
| 16 | No blockchain control | 1183.61 | 97.80 | 19.04 | 0.15 | 2.82 |
| 16 | Valitabar | 1432.93 | 90.50 | 19.50 | 0.26 | 5.00 |
| 16 | Cao | 1282.37 | 97.22 | 17.57 | 0.13 | 2.23 |
| 25 | PRISM-GreedyRepair | 1243.99 | 97.90 | 14.89 | 0.18 | 2.71 |
| 25 | No blockchain control | 1216.93 | 97.90 | 19.89 | 0.14 | 2.70 |
| 25 | Valitabar | 1497.06 | 90.50 | 20.62 | 0.24 | 5.00 |
| 25 | Cao | 1297.94 | 97.22 | 18.70 | 0.12 | 2.23 |

## Confirmation bound B_max (960 slots)

| x | Method | energy | confirm | QB | n_off |
|---|---|---|---|---|---|
| 10 | PRISM-GreedyRepair | 1200.01 | 11.19 | 1247.62 | 2.27 |
| 12 | PRISM-GreedyRepair | 1175.50 | 12.34 | 327.42 | 2.74 |
| 15 | PRISM-GreedyRepair | 1164.22 | 12.63 | 0.01 | 2.85 |
| 20 | PRISM-GreedyRepair | 1164.22 | 12.63 | 0.00 | 2.85 |
| 30 | PRISM-GreedyRepair | 1164.22 | 12.63 | 0.00 | 2.85 |
| 40 | PRISM-GreedyRepair | 1164.22 | 12.63 | 0.00 | 2.85 |

## Confirmation bound B_max (6,000 slots, 10 seeds)

| x | Method | energy | confirm | QB | n_off |
|---|---|---|---|---|---|
| 10 | PRISM-GreedyRepair | 1216.72 | 10.61 | 2712.45 | 2.05 |
| 12 | PRISM-GreedyRepair | 1187.77 | 12.07 | 527.62 | 2.63 |

## Control parameter V (R_min = 0.98; constraints slack)

| x | Method | energy | latency | cost | QR | QB |
|---|---|---|---|---|---|---|
| 1 | PRISM-GreedyRepair | 1174.29 | 1327.88 | 9090.09 | 2.61 | 0.00 |
| 5 | PRISM-GreedyRepair | 1164.87 | 1318.00 | 9057.43 | 2.97 | 0.00 |
| 10 | PRISM-GreedyRepair | 1164.33 | 1317.15 | 9054.32 | 3.05 | 0.00 |
| 20 | PRISM-GreedyRepair | 1164.22 | 1316.83 | 9053.66 | 3.07 | 0.00 |
| 40 | PRISM-GreedyRepair | 1164.18 | 1316.75 | 9054.15 | 3.08 | 0.00 |
| 80 | PRISM-GreedyRepair | 1163.95 | 1316.50 | 9052.81 | 3.08 | 0.00 |
| 160 | PRISM-GreedyRepair | 1163.93 | 1316.48 | 9052.68 | 3.08 | 0.00 |

## Control parameter V with binding bound B_max = 12 s (6,000 slots, 10 seeds)

| x | Method | energy | latency | cost | confirm | QB | QBmax |
|---|---|---|---|---|---|---|---|
| 1 | PRISM-GreedyRepair | 1187.62 | 1349.37 | 9183.84 | 11.97 | 20.06 | 60.75 |
| 5 | PRISM-GreedyRepair | 1188.65 | 1349.79 | 9194.65 | 12.01 | 138.30 | 225.30 |
| 20 | PRISM-GreedyRepair | 1187.77 | 1347.47 | 9191.15 | 12.07 | 527.62 | 697.95 |
| 80 | PRISM-GreedyRepair | 1181.72 | 1338.21 | 9167.29 | 12.30 | 1352.01 | 2016.40 |

## SLA penalty

| x | Method | energy | success |
|---|---|---|---|
| 200 | Hosseinpour | 900.2 | 90.5 |
| 200 | Peng | 846.5 | 92.9 |
| 200 | PRISM-GreedyRepair | 808.8 | 95.2 |
| 500 | Hosseinpour | 1042.6 | 90.5 |
| 500 | Peng | 992.5 | 94.5 |
| 500 | PRISM-GreedyRepair | 919.9 | 96.0 |
| 800 | Hosseinpour | 1185.0 | 90.5 |
| 800 | Peng | 1174.0 | 96.5 |
| 800 | PRISM-GreedyRepair | 1058.9 | 97.2 |
| 1200 | Hosseinpour | 1374.9 | 90.5 |
| 1200 | Peng | 1255.1 | 96.8 |
| 1200 | PRISM-GreedyRepair | 1164.2 | 97.8 |
| 1800 | Hosseinpour | 1659.8 | 90.5 |
| 1800 | Peng | 1348.8 | 97.2 |
| 1800 | PRISM-GreedyRepair | 1271.7 | 98.2 |

## Random layered DAGs, N tasks, B_max = 20 s (10 seeds)

| x | Method | energy | latency | makespan | success | confirm |
|---|---|---|---|---|---|---|
| 10 | EEDTO | 3697.8 | 3265.7 | 1675.4 | 96.1 | 45.5 |
| 10 | Valitabar | 2245.6 | 2285.6 | 1392.3 | 91.5 | 25.5 |
| 10 | Hosseinpour | 2237.6 | 2285.6 | 1392.3 | 91.5 | 30.5 |
| 10 | Peng | 1713.7 | 1981.5 | 1691.0 | 96.5 | 36.2 |
| 10 | Cao | 1910.4 | 2236.1 | 1791.2 | 97.1 | 21.0 |
| 10 | PRISM-GreedyRepair | 1674.3 | 1988.9 | 1681.0 | 97.9 | 15.8 |
| 10 | PRISM-Exact | 1674.3 | 1988.9 | 1681.0 | 97.9 | 15.8 |
| 20 | EEDTO | 4925.6 | 4346.1 | 1391.1 | 89.0 | 70.5 |
| 20 | Valitabar | 4489.8 | 4076.3 | 1481.1 | 90.3 | 48.8 |
| 20 | Hosseinpour | 4473.3 | 4076.3 | 1481.1 | 90.3 | 53.8 |
| 20 | Peng | 3313.6 | 3546.5 | 1221.2 | 95.8 | 47.9 |
| 20 | Cao | 3692.7 | 4032.9 | 1542.4 | 97.9 | 25.0 |
| 20 | PRISM-GreedyRepair | 3187.9 | 3542.3 | 1119.9 | 98.3 | 21.8 |
| 20 | PRISM-Exact | 3187.9 | 3542.3 | 1119.9 | 98.3 | 21.8 |
| 50 | EEDTO | 12890.1 | 11722.9 | 3025.6 | 96.1 | 145.5 |
| 50 | Valitabar | 11335.0 | 10941.6 | 3455.6 | 89.7 | 124.5 |
| 50 | Hosseinpour | 11287.8 | 10941.6 | 3455.6 | 89.7 | 129.5 |
| 50 | Peng | 8317.5 | 9152.4 | 3174.5 | 96.1 | 108.3 |
| 50 | Cao | 9010.3 | 10328.4 | 3702.7 | 96.9 | 71.6 |
| 50 | PRISM-GreedyRepair | 10432.5 | 11964.1 | 3446.2 | 99.0 | 40.5 |
| 50 | PRISM-Exact | 10432.5 | 11964.1 | 3446.2 | 99.0 | 40.5 |
| 100 | EEDTO | 30431.6 | 27338.1 | 5509.3 | 96.1 | 270.5 |
| 100 | Valitabar | 23756.8 | 23349.0 | 5424.1 | 89.8 | 234.7 |
| 100 | Hosseinpour | 23665.4 | 23349.0 | 5424.1 | 89.8 | 239.7 |
| 100 | Peng | 16120.6 | 18327.5 | 5299.1 | 96.6 | 189.6 |
| 100 | Cao | 18462.5 | 21495.2 | 5749.2 | 97.2 | 123.1 |
| 100 | PRISM-GreedyRepair | 24001.5 | 27549.0 | 5443.1 | 99.3 | 57.2 |
| 100 | PRISM-Exact | 24001.5 | 27549.0 | 5443.1 | 99.3 | 57.2 |

## Random layered DAGs, N tasks, B_max = 4N s (10 seeds)

| x | Method | energy | latency | makespan | success | confirm |
|---|---|---|---|---|---|---|
| 10 | EEDTO | 3697.8 | 3265.7 | 1675.4 | 96.1 | 45.5 |
| 10 | Valitabar | 2245.6 | 2285.6 | 1392.3 | 91.5 | 25.5 |
| 10 | Hosseinpour | 2237.6 | 2285.6 | 1392.3 | 91.5 | 30.5 |
| 10 | Peng | 1713.7 | 1981.5 | 1691.0 | 96.5 | 36.2 |
| 10 | Cao | 1910.4 | 2236.1 | 1791.2 | 97.1 | 21.0 |
| 10 | PRISM-GreedyRepair | 1674.3 | 1988.9 | 1681.0 | 97.9 | 15.8 |
| 10 | PRISM-Exact | 1674.3 | 1988.9 | 1681.0 | 97.9 | 15.8 |
| 20 | EEDTO | 4925.6 | 4346.1 | 1391.1 | 89.0 | 70.5 |
| 20 | Valitabar | 4489.8 | 4076.3 | 1481.1 | 90.3 | 48.8 |
| 20 | Hosseinpour | 4473.3 | 4076.3 | 1481.1 | 90.3 | 53.8 |
| 20 | Peng | 3313.6 | 3546.5 | 1221.2 | 95.8 | 47.9 |
| 20 | Cao | 3692.7 | 4032.9 | 1542.4 | 97.9 | 25.0 |
| 20 | PRISM-GreedyRepair | 3001.3 | 3286.0 | 1095.9 | 97.8 | 27.3 |
| 20 | PRISM-Exact | 3001.3 | 3286.0 | 1095.9 | 97.8 | 27.3 |
| 50 | EEDTO | 12890.1 | 11722.9 | 3025.6 | 96.1 | 145.5 |
| 50 | Valitabar | 11335.0 | 10941.6 | 3455.6 | 89.7 | 124.5 |
| 50 | Hosseinpour | 11287.8 | 10941.6 | 3455.6 | 89.7 | 129.5 |
| 50 | Peng | 8317.5 | 9152.4 | 3174.5 | 96.1 | 108.3 |
| 50 | Cao | 9010.3 | 10328.4 | 3702.7 | 96.9 | 71.6 |
| 50 | PRISM-GreedyRepair | 7517.4 | 8738.9 | 3152.0 | 97.8 | 74.5 |
| 50 | PRISM-Exact | 7517.4 | 8738.9 | 3152.0 | 97.8 | 74.5 |
| 100 | EEDTO | 30431.6 | 27338.1 | 5509.3 | 96.1 | 270.5 |
| 100 | Valitabar | 23756.8 | 23349.0 | 5424.1 | 89.8 | 234.7 |
| 100 | Hosseinpour | 23665.4 | 23349.0 | 5424.1 | 89.8 | 239.7 |
| 100 | Peng | 16120.6 | 18327.5 | 5299.1 | 96.6 | 189.6 |
| 100 | Cao | 18462.5 | 21495.2 | 5749.2 | 97.2 | 123.1 |
| 100 | PRISM-GreedyRepair | 15231.1 | 17850.6 | 5106.7 | 97.9 | 140.3 |
| 100 | PRISM-Exact | 15244.0 | 17852.4 | 5120.9 | 97.9 | 140.3 |

## 20-task DAG, K MEC nodes (10 seeds)

| x | Method | energy | latency | makespan | success | confirm |
|---|---|---|---|---|---|---|
| 3 | EEDTO | 4925.6 | 4346.1 | 1391.1 | 89.0 | 70.5 |
| 3 | Valitabar | 4489.8 | 4076.3 | 1481.1 | 90.3 | 48.8 |
| 3 | Hosseinpour | 4473.3 | 4076.3 | 1481.1 | 90.3 | 53.8 |
| 3 | Peng | 3313.6 | 3546.5 | 1221.2 | 95.8 | 47.9 |
| 3 | Cao | 3692.7 | 4032.9 | 1542.4 | 97.9 | 25.0 |
| 3 | PRISM-GreedyRepair | 3187.9 | 3542.3 | 1119.9 | 98.3 | 21.8 |
| 3 | PRISM-Exact | 3187.9 | 3542.3 | 1119.9 | 98.3 | 21.8 |
| 5 | EEDTO | 6617.1 | 5936.6 | 1702.9 | 97.4 | 70.5 |
| 5 | Valitabar | 4362.1 | 4005.6 | 1542.2 | 90.7 | 48.7 |
| 5 | Hosseinpour | 4345.7 | 4005.6 | 1542.2 | 90.7 | 53.7 |
| 5 | Peng | 3270.0 | 3542.1 | 1174.2 | 96.2 | 43.6 |
| 5 | Cao | 3526.1 | 3879.6 | 1426.2 | 97.4 | 27.3 |
| 5 | PRISM-GreedyRepair | 3149.5 | 3522.6 | 1098.8 | 98.4 | 21.7 |
| 5 | PRISM-Exact | 3149.5 | 3522.6 | 1098.8 | 98.4 | 21.7 |
| 10 | EEDTO | 6671.2 | 6000.2 | 1726.2 | 97.3 | 70.5 |
| 10 | Valitabar | 4570.3 | 4142.9 | 1707.5 | 89.9 | 48.8 |
| 10 | Hosseinpour | 4553.8 | 4142.9 | 1707.5 | 89.9 | 53.8 |
| 10 | Peng | 3394.1 | 3594.6 | 1343.0 | 96.1 | 41.6 |
| 10 | Cao | 3563.6 | 3855.1 | 1525.9 | 96.0 | 32.0 |
| 10 | PRISM-GreedyRepair | 3174.9 | 3571.6 | 1182.1 | 98.4 | 21.7 |
| 10 | PRISM-Exact | 3164.0 | 3565.8 | 1175.3 | 98.5 | 21.6 |
| 20 | EEDTO | 6755.2 | 6030.0 | 1732.0 | 96.9 | 70.5 |
| 20 | Valitabar | 4425.1 | 4029.6 | 1778.4 | 90.4 | 49.6 |
| 20 | Hosseinpour | 4408.2 | 4029.6 | 1778.4 | 90.4 | 54.6 |
| 20 | Peng | 3352.3 | 3557.9 | 1409.1 | 96.1 | 42.0 |
| 20 | Cao | 3778.6 | 3901.0 | 1661.6 | 94.2 | 39.5 |
| 20 | PRISM-GreedyRepair | 3223.3 | 3593.4 | 1237.0 | 98.3 | 21.9 |
| 20 | PRISM-Exact | 3220.4 | 3593.3 | 1246.5 | 98.3 | 21.7 |

## G gateways sharing MEC capacity (10 seeds)

| x | Method | energy | latency | success | confirm |
|---|---|---|---|---|---|
| 1 | Valitabar | 1362.6 | 1473.2 | 90.7 | 18.0 |
| 1 | Peng | 1270.3 | 1368.8 | 97.1 | 29.0 |
| 1 | Cao | 1265.8 | 1455.0 | 97.2 | 16.3 |
| 1 | PRISM-GreedyRepair | 1177.8 | 1329.0 | 97.7 | 12.6 |
| 1 | Hosseinpour | 1358.6 | 1473.2 | 90.7 | 23.0 |
| 2 | Valitabar | 1364.1 | 1474.4 | 90.8 | 18.0 |
| 2 | Peng | 1270.0 | 1366.4 | 97.1 | 29.0 |
| 2 | Cao | 1302.1 | 1474.8 | 97.2 | 16.1 |
| 2 | PRISM-GreedyRepair | 1198.4 | 1338.7 | 97.8 | 12.5 |
| 2 | Hosseinpour | 1360.1 | 1474.4 | 90.8 | 23.0 |
| 4 | Valitabar | 1421.0 | 1456.7 | 91.9 | 17.6 |
| 4 | Peng | 1271.2 | 1362.7 | 97.3 | 28.9 |
| 4 | Cao | 1317.9 | 1474.9 | 97.3 | 16.0 |
| 4 | PRISM-GreedyRepair | 1234.5 | 1358.5 | 97.8 | 12.5 |
| 4 | Hosseinpour | 1417.0 | 1456.7 | 91.9 | 22.6 |
| 8 | Valitabar | 1380.3 | 1417.4 | 94.3 | 16.6 |
| 8 | Peng | 1279.1 | 1364.3 | 97.4 | 28.9 |
| 8 | Cao | 1332.4 | 1467.0 | 97.4 | 16.1 |
| 8 | PRISM-GreedyRepair | 1257.6 | 1365.7 | 97.8 | 12.5 |
| 8 | Hosseinpour | 1376.3 | 1417.4 | 94.3 | 21.6 |

## Weight sensitivity: PRISM-Exact vs. the best of the five baselines on each metric (10 seeds)

| λ_E | λ_T | Energy PRISM / best | Latency PRISM / best | Success PRISM / best | Confirm. PRISM / best | Metrics led |
|---|---|---|---|---|---|---|
| 1 | 0.25 | 1350 / 1232 | 1504 / 1369 | 98.74 / 97.24 | 10.0 / 15.9 | 2 |
| 1 | 1 | 1295 / 1250 | 1441 / 1366 | 98.56 / 97.36 | 10.3 / 16.0 | 2 |
| 1 | 2 | 1268 / 1255 | 1416 / 1369 | 98.39 / 97.30 | 10.5 / 16.1 | 2 |
| 1 | 4 | 1214 / 1263 | 1348 / 1365 | 98.06 / 97.03 | 12.1 / 16.2 | 4 |
| 1 | 6 | 1177 / 1271 | 1311 / 1368 | 97.78 / 97.08 | 12.8 / 16.2 | 4 |
| 2 | 0.25 | 1233 / 1225 | 1406 / 1368 | 98.36 / 97.29 | 10.5 / 15.8 | 2 |
| 2 | 1 | 1226 / 1238 | 1401 / 1380 | 98.33 / 97.31 | 10.5 / 16.1 | 3 |
| 2 | 2 | 1206 / 1250 | 1378 / 1366 | 98.22 / 97.36 | 11.0 / 16.0 | 3 |
| 2 | 4 | 1161 / 1255 | 1312 / 1369 | 97.80 / 97.30 | 12.7 / 16.1 | 4 |
| 2 | 6 | 1141 / 1266 | 1293 / 1368 | 97.56 / 97.19 | 13.1 / 16.1 | 4 |
| 4 | 0.25 | 1121 / 1214 | 1357 / 1365 | 97.51 / 97.27 | 11.7 / 15.8 | 4 |
| 4 | 1 | 1105 / 1232 | 1323 / 1369 | 97.28 / 97.24 | 12.5 / 15.9 | 4 |
| 4 | 2 | 1095 / 1238 | 1302 / 1380 | 97.16 / 97.31 | 13.0 / 16.1 | 3 |
| 4 | 4 | 1090 / 1250 | 1285 / 1366 | 96.95 / 97.36 | 13.3 / 16.0 | 3 |
| 4 | 6 | 1073 / 1249 | 1260 / 1371 | 96.67 / 97.30 | 13.8 / 16.2 | 3 |

PRISM leads in 11/15 settings on energy, 9/15 on latency, 12/15 on success, 15/15 on confirmation.


## Solver checks

Base workload, 3,000 slots: Algorithm 1 equals the unconstrained brute-force optimum in 100.0% of slots (max gap 0.000%). Capacity binds in 28.0% of slots. Against the capacity-constrained brute-force optimum: Exact with capacity fitting mean gap 0.0072%, max 1.98%, optimal in 98.8% of slots; GreedyRepair mean gap 0.0053%, max 1.98%, optimal in 99.1% of slots.

Platform: Linux-6.18.44-fc-v1045-x86_64-with-glibc2.39 | python 3.13.18 | numpy 2.5.3

| N | Exact (ms) | GreedyRepair (ms) | Speed-up | Greedy gap mean / max (%) |
|---|---|---|---|---|
| 5 | 0.054 | 0.126 | 0.4× | 0.0000 / 0.0000 |
| 10 | 0.104 | 0.155 | 0.7× | 0.0000 / 0.0000 |
| 20 | 0.290 | 0.240 | 1.2× | 0.0000 / 0.0000 |
| 40 | 1.165 | 0.453 | 2.6× | 0.0000 / 0.0000 |
| 80 | 4.288 | 0.742 | 5.8× | 0.0000 / 0.0000 |
| 160 | 22.588 | 1.572 | 14.4× | 0.0000 / 0.0000 |