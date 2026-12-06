# 机测核对

## 18.3a

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| INV-01 | protected160 | = 160/160 | 160/160 | PASS |
| INV-08 | build.errors | = 0 | 0 | PASS |
| INV-08 | build.chunkWarnings | = 0 | 0 | PASS |
| INV-08 | build.base | = ./ | ./ | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 1421312 | PASS |
| §5.3 | distLedger.total | ≤ 60 MB | 21160088 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21111382 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 48706 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 0 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 0 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 0 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.incrementBytes | ≤ 1.5 GB | 642070037 | PASS |
| §5.3 | disk.incrementNoNodeModulesBytes | ≤ 800 MB | 619550575 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 9633792 | PASS |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 91 | PASS |
| §4.3 | packSync.searchDocs | ≤ 1500 | 202 | PASS |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | 11749 | PASS |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | 0 | PASS |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | 0 | PASS |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | 304988 | PASS |
