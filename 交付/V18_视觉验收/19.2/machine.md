# 机测核对

## 19.2

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| INV-01 | protected160 | = 160/160 | 160/160 | PASS |
| INV-08 | build.errors | = 0 | 0 | PASS |
| INV-08 | build.chunkWarnings | = 0 | 0 | PASS |
| INV-08 | build.base | = ./ | ./ | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 2 | N/A |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 2 | PASS |
| 卷一 18.1a | disk.cTempHitBytes | ≤ 1 MB | 0 | PASS |
| §5.1 | disk.envRedirectOk | = True | True | PASS |
| §5.3 | distLedger.total | ≤ 60 MB | 26758031 | N/A |
| §5.3 | distLedger.total | ≤ 63.5 MB | 26758031 | PASS |
| §5.3 | distLedger.curated | ≤ 3.5 MB | 3156832 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21371611 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 48706 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 1865659 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 315223 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 0 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 129620775 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 43170816 | PASS |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 239 | PASS |
| §4.3 | packSync.searchDocs | ≤ 1500 | 202 | PASS |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | 11749 | PASS |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | 0 | PASS |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | 0 | PASS |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | 304988 | PASS |
| §4.7 | packSync.fontsBytes | ≤ 4.5 MB | 1865659 | PASS |
| §4.7 | packSync.firstScreenFontBytes | ≤ 60 kB | 5344 | PASS |
| §4.7 | packSync.maxFontSliceBytes | ≤ 60 kB | 58532 | PASS |
| §3.4 | packSync.packsBytes | ≤ 17 MB | 48706 | PASS |
| §3.4 | packSync.videoBytes | ≤ 6 MB | 0 | PASS |
| 卷一 18.3b | tests.skipped | = 0 | 0 | PASS |
| 卷一 18.4 | aigc.totalBytes | ≤ 1500000 | 394766 | PASS |
| 卷一 18.4 | aigc.candidates | = 36 | 36 | PASS |
| 卷一 18.4 | aigc.selected | = 8 | 8 | PASS |
| 卷一 18.4 | aigc.normalCount | = 4 | 4 | PASS |
| 卷一 18.4 | aigc.exlibris | = 12 | 12 | PASS |
| 卷一 18.4 | aigc.postmarks | = 6 | 6 | PASS |
| 卷一 18.4 | aigc.stubs | = 4 | 4 | PASS |
| 卷一 18.4 | aigc.deterministic | = True | True | PASS |
| 卷一 18.4 | aigc.registryComplete | = True | True | PASS |
| 卷一 18.4 | aigc.maxErrorDeg | ≤ 2 | 1.2797982206446492 | PASS |
| 卷一 18.4 | aigc.maxSeamRatio | ≤ 1.5 | 1.399821784397531 | PASS |
| 卷一 18.4 | aigc.testsPassed | = 5 | 5 | PASS |
| 卷一 18.4 | aigc.licenseIntegration | = True | True | PASS |
| 卷一 18.4 | packSync.idempotent | = True | True | PASS |
| 卷一 18.4-r1a | curated.total | ≥ 48 | 48 | PASS |
| 卷一 18.4-r1a | curated.minPerGroup | ≥ 12 | 12 | PASS |
| 卷一 18.4-r1a | curated.maxPrintDeltaE | ≤ 3 | 2.980406487350756 | PASS |
| 卷一 18.4-r1a | curated.maxPrintMeanLabDeltaE | ≤ 1 | 0.37840028704672174 | PASS |
| 卷一 18.4-r1a | curated.aigcAndCuratedSiteBytes | ≤ 3.5 MB | 3472055 | PASS |
| 卷一 18.4-r1b | ephemera.renderCount | = 14 | 14 | PASS |
| 卷一 18.4-r1b | ephemera.maxRenderBytes | ≤ 80 kB | 17408 | PASS |
| 卷一 18.4-r1b | ephemera.ocrCharacters | = 0 | 0 | PASS |
| 卷一 18.4-r1b | ephemera.deterministic | = True | True | PASS |
| 卷一 18.4-r1b | ephemera.transparency | = True | True | PASS |
| 卷一 18.4-r1b | ephemera.aigcTestsPassed | ≥ 6 | 6 | PASS |
| 卷一 18.4-r1b | ephemera.curateTestsPassed | = 5 | 5 | PASS |
| 卷二 §0.3 | calibration.G3 | PASS | PASS | PASS |
| 卷二 §0.3 | calibration.G4 | PASS | PASS | PASS |
