# V17 12.4，PASS

Chrome 158.0.4370.45，21/21 组原图，18 项路线与故障检查。

11.1 的 V16 自对比是量尺校准。后续使用 --strict-delta 按阈值作判定。

| 画面 | 主画面 1−SSIM | 暗亮比 | 判定 |
|---|---:|---:|---|
| home_1440_dawn | 75.05% | 8.84:1 | PASS |
| home_1440_noon | 77.99% | 9.14:1 | PASS |
| home_1440_afternoon | 78.91% | 8.00:1 | PASS |
| home_1440_dusk | 79.43% | 10.12:1 | PASS |
| home_1440_night | 80.69% | 24.25:1 | PASS |
| home_390_dawn | 67.27% | 8.90:1 | PASS |
| home_390_noon | 71.99% | 9.18:1 | PASS |
| home_390_afternoon | 76.73% | 8.59:1 | PASS |
| home_390_dusk | 74.37% | 10.71:1 | PASS |
| home_390_night | 72.00% | 27.62:1 | PASS |
| home_360_dawn | 66.80% | 8.90:1 | PASS |
| home_360_noon | 71.34% | 9.62:1 | PASS |
| home_360_afternoon | 76.17% | 8.55:1 | PASS |
| home_360_dusk | 73.76% | 10.71:1 | PASS |
| home_360_night | 71.13% | 27.50:1 | PASS |
| room_1440_afternoon | 0.00% | 1.00:1 | FAIL_TOO_TIMID |
| room_1440_night | 0.00% | 1.00:1 | FAIL_TOO_TIMID |
| map_1440_afternoon | 0.00% | 1.50:1 | FAIL_TOO_TIMID |
| map_1440_night | 0.00% | 4.53:1 | FAIL_TOO_TIMID |
| reader_1440_afternoon | 1.24% | 1.04:1 | FAIL_TOO_TIMID |
| reader_1440_night | 0.90% | 0.75:1 | FAIL_TOO_TIMID |
