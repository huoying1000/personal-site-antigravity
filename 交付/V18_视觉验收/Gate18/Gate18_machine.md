# 机测核对

## 18.1a

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| INV-01 | protected160 | = 160/160 | 160/160 | PASS |
| INV-08 | build.errors | = 0 | 0 | PASS |
| INV-08 | build.chunkWarnings | = 0 | 0 | PASS |
| INV-08 | build.base | = ./ | ./ | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 4046848 | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 4046848 | N/A |
| 卷一 18.1a | disk.cTempHitBytes | ≤ 1 MB | — | N/A |
| §5.1 | disk.envRedirectOk | = True | — | N/A |
| §5.3 | distLedger.total | ≤ 60 MB | 21111382 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21111382 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 0 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 0 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 0 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 0 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 12074 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 0 | PASS |
| 卷一 | packSync.schemaCount | = 10 | — | N/A |
| 卷一 | packSync.checkExit | = 0 | — | N/A |
| 卷一 | packSync.checkMs | ≤ 3 s | — | N/A |
| §4.3 | packSync.searchDocs | ≤ 1500 | — | N/A |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | — | N/A |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | — | N/A |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | — | N/A |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | — | N/A |
| §4.7 | packSync.fontsBytes | ≤ 4.5 MB | — | N/A |
| §4.7 | packSync.firstScreenFontBytes | ≤ 60 kB | — | N/A |
| §4.7 | packSync.maxFontSliceBytes | ≤ 60 kB | — | N/A |
| §3.4 | packSync.packsBytes | ≤ 17 MB | — | N/A |
| §3.4 | packSync.videoBytes | ≤ 6 MB | — | N/A |
| 卷一 18.3b | tests.skipped | = 0 | — | N/A |
| 卷一 18.4 | aigc.totalBytes | ≤ 1500000 | — | N/A |
| 卷一 18.4 | aigc.candidates | = 36 | — | N/A |
| 卷一 18.4 | aigc.selected | = 8 | — | N/A |
| 卷一 18.4 | aigc.normalCount | = 4 | — | N/A |
| 卷一 18.4 | aigc.exlibris | = 12 | — | N/A |
| 卷一 18.4 | aigc.postmarks | = 6 | — | N/A |
| 卷一 18.4 | aigc.stubs | = 4 | — | N/A |
| 卷一 18.4 | aigc.deterministic | = True | — | N/A |
| 卷一 18.4 | aigc.registryComplete | = True | — | N/A |
| 卷一 18.4 | aigc.maxErrorDeg | ≤ 2 | — | N/A |
| 卷一 18.4 | aigc.maxSeamRatio | ≤ 1.5 | — | N/A |
| 卷一 18.4 | aigc.testsPassed | = 5 | — | N/A |
| 卷一 18.4 | aigc.licenseIntegration | = True | — | N/A |
| 卷一 18.4 | packSync.idempotent | = True | — | N/A |
| 卷一 18.4-r1a | curated.total | ≥ 48 | — | N/A |
| 卷一 18.4-r1a | curated.minPerGroup | ≥ 12 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintDeltaE | ≤ 3 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintMeanLabDeltaE | ≤ 1 | — | N/A |
| 卷一 18.4-r1a | curated.aigcAndCuratedSiteBytes | ≤ 3.5 MB | — | N/A |
| 卷一 18.4-r1b | ephemera.renderCount | = 14 | — | N/A |
| 卷一 18.4-r1b | ephemera.maxRenderBytes | ≤ 80 kB | — | N/A |
| 卷一 18.4-r1b | ephemera.ocrCharacters | = 0 | — | N/A |
| 卷一 18.4-r1b | ephemera.deterministic | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.transparency | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.aigcTestsPassed | ≥ 6 | — | N/A |
| 卷一 18.4-r1b | ephemera.curateTestsPassed | = 5 | — | N/A |

## 18.1b

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| INV-01 | protected160 | = 160/160 | 160/160 | PASS |
| INV-08 | build.errors | = 0 | 0 | PASS |
| INV-08 | build.chunkWarnings | = 0 | 0 | PASS |
| INV-08 | build.base | = ./ | ./ | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 8818688 | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 8818688 | N/A |
| 卷一 18.1a | disk.cTempHitBytes | ≤ 1 MB | — | N/A |
| §5.1 | disk.envRedirectOk | = True | — | N/A |
| §5.3 | distLedger.total | ≤ 60 MB | 21111382 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21111382 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 0 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 0 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 0 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 0 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 152415432 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 55296 | PASS |
| 卷一 | packSync.schemaCount | = 10 | — | N/A |
| 卷一 | packSync.checkExit | = 0 | — | N/A |
| 卷一 | packSync.checkMs | ≤ 3 s | — | N/A |
| §4.3 | packSync.searchDocs | ≤ 1500 | — | N/A |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | — | N/A |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | — | N/A |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | — | N/A |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | — | N/A |
| §4.7 | packSync.fontsBytes | ≤ 4.5 MB | — | N/A |
| §4.7 | packSync.firstScreenFontBytes | ≤ 60 kB | — | N/A |
| §4.7 | packSync.maxFontSliceBytes | ≤ 60 kB | — | N/A |
| §3.4 | packSync.packsBytes | ≤ 17 MB | — | N/A |
| §3.4 | packSync.videoBytes | ≤ 6 MB | — | N/A |
| 卷一 18.3b | tests.skipped | = 0 | — | N/A |
| 卷一 18.4 | aigc.totalBytes | ≤ 1500000 | — | N/A |
| 卷一 18.4 | aigc.candidates | = 36 | — | N/A |
| 卷一 18.4 | aigc.selected | = 8 | — | N/A |
| 卷一 18.4 | aigc.normalCount | = 4 | — | N/A |
| 卷一 18.4 | aigc.exlibris | = 12 | — | N/A |
| 卷一 18.4 | aigc.postmarks | = 6 | — | N/A |
| 卷一 18.4 | aigc.stubs | = 4 | — | N/A |
| 卷一 18.4 | aigc.deterministic | = True | — | N/A |
| 卷一 18.4 | aigc.registryComplete | = True | — | N/A |
| 卷一 18.4 | aigc.maxErrorDeg | ≤ 2 | — | N/A |
| 卷一 18.4 | aigc.maxSeamRatio | ≤ 1.5 | — | N/A |
| 卷一 18.4 | aigc.testsPassed | = 5 | — | N/A |
| 卷一 18.4 | aigc.licenseIntegration | = True | — | N/A |
| 卷一 18.4 | packSync.idempotent | = True | — | N/A |
| 卷一 18.4-r1a | curated.total | ≥ 48 | — | N/A |
| 卷一 18.4-r1a | curated.minPerGroup | ≥ 12 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintDeltaE | ≤ 3 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintMeanLabDeltaE | ≤ 1 | — | N/A |
| 卷一 18.4-r1a | curated.aigcAndCuratedSiteBytes | ≤ 3.5 MB | — | N/A |
| 卷一 18.4-r1b | ephemera.renderCount | = 14 | — | N/A |
| 卷一 18.4-r1b | ephemera.maxRenderBytes | ≤ 80 kB | — | N/A |
| 卷一 18.4-r1b | ephemera.ocrCharacters | = 0 | — | N/A |
| 卷一 18.4-r1b | ephemera.deterministic | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.transparency | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.aigcTestsPassed | ≥ 6 | — | N/A |
| 卷一 18.4-r1b | ephemera.curateTestsPassed | = 5 | — | N/A |

## 18.2a

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| INV-01 | protected160 | = 160/160 | 160/160 | PASS |
| INV-08 | build.errors | = 0 | 0 | PASS |
| INV-08 | build.chunkWarnings | = 0 | 0 | PASS |
| INV-08 | build.base | = ./ | ./ | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 3231744 | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 3231744 | N/A |
| 卷一 18.1a | disk.cTempHitBytes | ≤ 1 MB | — | N/A |
| §5.1 | disk.envRedirectOk | = True | — | N/A |
| §5.3 | distLedger.total | ≤ 60 MB | 21111382 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21111382 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 0 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 0 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 0 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 0 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 304903557 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 189440 | PASS |
| 卷一 | packSync.schemaCount | = 10 | — | N/A |
| 卷一 | packSync.checkExit | = 0 | — | N/A |
| 卷一 | packSync.checkMs | ≤ 3 s | — | N/A |
| §4.3 | packSync.searchDocs | ≤ 1500 | — | N/A |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | — | N/A |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | — | N/A |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | — | N/A |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | — | N/A |
| §4.7 | packSync.fontsBytes | ≤ 4.5 MB | — | N/A |
| §4.7 | packSync.firstScreenFontBytes | ≤ 60 kB | — | N/A |
| §4.7 | packSync.maxFontSliceBytes | ≤ 60 kB | — | N/A |
| §3.4 | packSync.packsBytes | ≤ 17 MB | — | N/A |
| §3.4 | packSync.videoBytes | ≤ 6 MB | — | N/A |
| 卷一 18.3b | tests.skipped | = 0 | — | N/A |
| 卷一 18.4 | aigc.totalBytes | ≤ 1500000 | — | N/A |
| 卷一 18.4 | aigc.candidates | = 36 | — | N/A |
| 卷一 18.4 | aigc.selected | = 8 | — | N/A |
| 卷一 18.4 | aigc.normalCount | = 4 | — | N/A |
| 卷一 18.4 | aigc.exlibris | = 12 | — | N/A |
| 卷一 18.4 | aigc.postmarks | = 6 | — | N/A |
| 卷一 18.4 | aigc.stubs | = 4 | — | N/A |
| 卷一 18.4 | aigc.deterministic | = True | — | N/A |
| 卷一 18.4 | aigc.registryComplete | = True | — | N/A |
| 卷一 18.4 | aigc.maxErrorDeg | ≤ 2 | — | N/A |
| 卷一 18.4 | aigc.maxSeamRatio | ≤ 1.5 | — | N/A |
| 卷一 18.4 | aigc.testsPassed | = 5 | — | N/A |
| 卷一 18.4 | aigc.licenseIntegration | = True | — | N/A |
| 卷一 18.4 | packSync.idempotent | = True | — | N/A |
| 卷一 18.4-r1a | curated.total | ≥ 48 | — | N/A |
| 卷一 18.4-r1a | curated.minPerGroup | ≥ 12 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintDeltaE | ≤ 3 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintMeanLabDeltaE | ≤ 1 | — | N/A |
| 卷一 18.4-r1a | curated.aigcAndCuratedSiteBytes | ≤ 3.5 MB | — | N/A |
| 卷一 18.4-r1b | ephemera.renderCount | = 14 | — | N/A |
| 卷一 18.4-r1b | ephemera.maxRenderBytes | ≤ 80 kB | — | N/A |
| 卷一 18.4-r1b | ephemera.ocrCharacters | = 0 | — | N/A |
| 卷一 18.4-r1b | ephemera.deterministic | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.transparency | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.aigcTestsPassed | ≥ 6 | — | N/A |
| 卷一 18.4-r1b | ephemera.curateTestsPassed | = 5 | — | N/A |

## 18.2b

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| INV-01 | protected160 | = 160/160 | 160/160 | PASS |
| INV-08 | build.errors | = 0 | 0 | PASS |
| INV-08 | build.chunkWarnings | = 0 | 0 | PASS |
| INV-08 | build.base | = ./ | ./ | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 4558848 | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 4558848 | N/A |
| 卷一 18.1a | disk.cTempHitBytes | ≤ 1 MB | — | N/A |
| §5.1 | disk.envRedirectOk | = True | — | N/A |
| §5.3 | distLedger.total | ≤ 60 MB | 21111382 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21111382 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 0 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 0 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 0 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 0 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 457301300 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 219136 | PASS |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 167.1619999979157 | PASS |
| §4.3 | packSync.searchDocs | ≤ 1500 | — | N/A |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | — | N/A |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | — | N/A |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | — | N/A |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | — | N/A |
| §4.7 | packSync.fontsBytes | ≤ 4.5 MB | — | N/A |
| §4.7 | packSync.firstScreenFontBytes | ≤ 60 kB | — | N/A |
| §4.7 | packSync.maxFontSliceBytes | ≤ 60 kB | — | N/A |
| §3.4 | packSync.packsBytes | ≤ 17 MB | — | N/A |
| §3.4 | packSync.videoBytes | ≤ 6 MB | — | N/A |
| 卷一 18.3b | tests.skipped | = 0 | — | N/A |
| 卷一 18.4 | aigc.totalBytes | ≤ 1500000 | — | N/A |
| 卷一 18.4 | aigc.candidates | = 36 | — | N/A |
| 卷一 18.4 | aigc.selected | = 8 | — | N/A |
| 卷一 18.4 | aigc.normalCount | = 4 | — | N/A |
| 卷一 18.4 | aigc.exlibris | = 12 | — | N/A |
| 卷一 18.4 | aigc.postmarks | = 6 | — | N/A |
| 卷一 18.4 | aigc.stubs | = 4 | — | N/A |
| 卷一 18.4 | aigc.deterministic | = True | — | N/A |
| 卷一 18.4 | aigc.registryComplete | = True | — | N/A |
| 卷一 18.4 | aigc.maxErrorDeg | ≤ 2 | — | N/A |
| 卷一 18.4 | aigc.maxSeamRatio | ≤ 1.5 | — | N/A |
| 卷一 18.4 | aigc.testsPassed | = 5 | — | N/A |
| 卷一 18.4 | aigc.licenseIntegration | = True | — | N/A |
| 卷一 18.4 | packSync.idempotent | = True | — | N/A |
| 卷一 18.4-r1a | curated.total | ≥ 48 | — | N/A |
| 卷一 18.4-r1a | curated.minPerGroup | ≥ 12 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintDeltaE | ≤ 3 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintMeanLabDeltaE | ≤ 1 | — | N/A |
| 卷一 18.4-r1a | curated.aigcAndCuratedSiteBytes | ≤ 3.5 MB | — | N/A |
| 卷一 18.4-r1b | ephemera.renderCount | = 14 | — | N/A |
| 卷一 18.4-r1b | ephemera.maxRenderBytes | ≤ 80 kB | — | N/A |
| 卷一 18.4-r1b | ephemera.ocrCharacters | = 0 | — | N/A |
| 卷一 18.4-r1b | ephemera.deterministic | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.transparency | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.aigcTestsPassed | ≥ 6 | — | N/A |
| 卷一 18.4-r1b | ephemera.curateTestsPassed | = 5 | — | N/A |

## 18.3a

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| INV-01 | protected160 | = 160/160 | 160/160 | PASS |
| INV-08 | build.errors | = 0 | 0 | PASS |
| INV-08 | build.chunkWarnings | = 0 | 0 | PASS |
| INV-08 | build.base | = ./ | ./ | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 1421312 | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 1421312 | N/A |
| 卷一 18.1a | disk.cTempHitBytes | ≤ 1 MB | — | N/A |
| §5.1 | disk.envRedirectOk | = True | — | N/A |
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
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 619550575 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 9633792 | PASS |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 91 | PASS |
| §4.3 | packSync.searchDocs | ≤ 1500 | 202 | PASS |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | 11749 | PASS |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | 0 | PASS |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | 0 | PASS |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | 304988 | PASS |
| §4.7 | packSync.fontsBytes | ≤ 4.5 MB | — | N/A |
| §4.7 | packSync.firstScreenFontBytes | ≤ 60 kB | — | N/A |
| §4.7 | packSync.maxFontSliceBytes | ≤ 60 kB | — | N/A |
| §3.4 | packSync.packsBytes | ≤ 17 MB | — | N/A |
| §3.4 | packSync.videoBytes | ≤ 6 MB | — | N/A |
| 卷一 18.3b | tests.skipped | = 0 | — | N/A |
| 卷一 18.4 | aigc.totalBytes | ≤ 1500000 | — | N/A |
| 卷一 18.4 | aigc.candidates | = 36 | — | N/A |
| 卷一 18.4 | aigc.selected | = 8 | — | N/A |
| 卷一 18.4 | aigc.normalCount | = 4 | — | N/A |
| 卷一 18.4 | aigc.exlibris | = 12 | — | N/A |
| 卷一 18.4 | aigc.postmarks | = 6 | — | N/A |
| 卷一 18.4 | aigc.stubs | = 4 | — | N/A |
| 卷一 18.4 | aigc.deterministic | = True | — | N/A |
| 卷一 18.4 | aigc.registryComplete | = True | — | N/A |
| 卷一 18.4 | aigc.maxErrorDeg | ≤ 2 | — | N/A |
| 卷一 18.4 | aigc.maxSeamRatio | ≤ 1.5 | — | N/A |
| 卷一 18.4 | aigc.testsPassed | = 5 | — | N/A |
| 卷一 18.4 | aigc.licenseIntegration | = True | — | N/A |
| 卷一 18.4 | packSync.idempotent | = True | — | N/A |
| 卷一 18.4-r1a | curated.total | ≥ 48 | — | N/A |
| 卷一 18.4-r1a | curated.minPerGroup | ≥ 12 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintDeltaE | ≤ 3 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintMeanLabDeltaE | ≤ 1 | — | N/A |
| 卷一 18.4-r1a | curated.aigcAndCuratedSiteBytes | ≤ 3.5 MB | — | N/A |
| 卷一 18.4-r1b | ephemera.renderCount | = 14 | — | N/A |
| 卷一 18.4-r1b | ephemera.maxRenderBytes | ≤ 80 kB | — | N/A |
| 卷一 18.4-r1b | ephemera.ocrCharacters | = 0 | — | N/A |
| 卷一 18.4-r1b | ephemera.deterministic | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.transparency | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.aigcTestsPassed | ≥ 6 | — | N/A |
| 卷一 18.4-r1b | ephemera.curateTestsPassed | = 5 | — | N/A |

## 18.3b

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| INV-01 | protected160 | = 160/160 | 160/160 | PASS |
| INV-08 | build.errors | = 0 | 0 | PASS |
| INV-08 | build.chunkWarnings | = 0 | 0 | PASS |
| INV-08 | build.base | = ./ | ./ | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 6049792 | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 6049792 | N/A |
| 卷一 18.1a | disk.cTempHitBytes | ≤ 1 MB | — | N/A |
| §5.1 | disk.envRedirectOk | = True | — | N/A |
| §5.3 | distLedger.total | ≤ 60 MB | 23280557 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21116865 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 48706 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 2114986 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 0 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 0 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 843720538 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 10126336 | PASS |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 194 | PASS |
| §4.3 | packSync.searchDocs | ≤ 1500 | 202 | PASS |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | 11749 | PASS |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | 0 | PASS |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | 0 | PASS |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | 304988 | PASS |
| §4.7 | packSync.fontsBytes | ≤ 4.5 MB | 2114986 | PASS |
| §4.7 | packSync.firstScreenFontBytes | ≤ 60 kB | 10932 | PASS |
| §4.7 | packSync.maxFontSliceBytes | ≤ 60 kB | 56280 | PASS |
| §3.4 | packSync.packsBytes | ≤ 17 MB | 48706 | PASS |
| §3.4 | packSync.videoBytes | ≤ 6 MB | 0 | PASS |
| 卷一 18.3b | tests.skipped | = 0 | 0 | PASS |
| 卷一 18.4 | aigc.totalBytes | ≤ 1500000 | — | N/A |
| 卷一 18.4 | aigc.candidates | = 36 | — | N/A |
| 卷一 18.4 | aigc.selected | = 8 | — | N/A |
| 卷一 18.4 | aigc.normalCount | = 4 | — | N/A |
| 卷一 18.4 | aigc.exlibris | = 12 | — | N/A |
| 卷一 18.4 | aigc.postmarks | = 6 | — | N/A |
| 卷一 18.4 | aigc.stubs | = 4 | — | N/A |
| 卷一 18.4 | aigc.deterministic | = True | — | N/A |
| 卷一 18.4 | aigc.registryComplete | = True | — | N/A |
| 卷一 18.4 | aigc.maxErrorDeg | ≤ 2 | — | N/A |
| 卷一 18.4 | aigc.maxSeamRatio | ≤ 1.5 | — | N/A |
| 卷一 18.4 | aigc.testsPassed | = 5 | — | N/A |
| 卷一 18.4 | aigc.licenseIntegration | = True | — | N/A |
| 卷一 18.4 | packSync.idempotent | = True | — | N/A |
| 卷一 18.4-r1a | curated.total | ≥ 48 | — | N/A |
| 卷一 18.4-r1a | curated.minPerGroup | ≥ 12 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintDeltaE | ≤ 3 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintMeanLabDeltaE | ≤ 1 | — | N/A |
| 卷一 18.4-r1a | curated.aigcAndCuratedSiteBytes | ≤ 3.5 MB | — | N/A |
| 卷一 18.4-r1b | ephemera.renderCount | = 14 | — | N/A |
| 卷一 18.4-r1b | ephemera.maxRenderBytes | ≤ 80 kB | — | N/A |
| 卷一 18.4-r1b | ephemera.ocrCharacters | = 0 | — | N/A |
| 卷一 18.4-r1b | ephemera.deterministic | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.transparency | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.aigcTestsPassed | ≥ 6 | — | N/A |
| 卷一 18.4-r1b | ephemera.curateTestsPassed | = 5 | — | N/A |

## 18.3b-r1

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| INV-01 | protected160 | = 160/160 | 160/160 | PASS |
| INV-08 | build.errors | = 0 | 0 | PASS |
| INV-08 | build.chunkWarnings | = 0 | 0 | PASS |
| INV-08 | build.base | = ./ | ./ | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 0 | N/A |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 0 | N/A |
| 卷一 18.1a | disk.cTempHitBytes | ≤ 1 MB | 0 | N/A |
| §5.1 | disk.envRedirectOk | = True | True | N/A |
| §5.3 | distLedger.total | ≤ 60 MB | 23422124 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21116986 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 48706 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 1861666 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 394766 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 0 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 990721862 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 14479360 | PASS |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 173 | PASS |
| §4.3 | packSync.searchDocs | ≤ 1500 | 202 | PASS |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | 11749 | PASS |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | 0 | PASS |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | 0 | PASS |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | 304988 | PASS |
| §4.7 | packSync.fontsBytes | ≤ 4.5 MB | 1861666 | PASS |
| §4.7 | packSync.firstScreenFontBytes | ≤ 60 kB | 5344 | PASS |
| §4.7 | packSync.maxFontSliceBytes | ≤ 60 kB | 58504 | PASS |
| §3.4 | packSync.packsBytes | ≤ 17 MB | 48706 | PASS |
| §3.4 | packSync.videoBytes | ≤ 6 MB | 0 | PASS |
| 卷一 18.3b | tests.skipped | = 0 | 0 | PASS |
| 卷一 18.4 | aigc.totalBytes | ≤ 1500000 | — | N/A |
| 卷一 18.4 | aigc.candidates | = 36 | — | N/A |
| 卷一 18.4 | aigc.selected | = 8 | — | N/A |
| 卷一 18.4 | aigc.normalCount | = 4 | — | N/A |
| 卷一 18.4 | aigc.exlibris | = 12 | — | N/A |
| 卷一 18.4 | aigc.postmarks | = 6 | — | N/A |
| 卷一 18.4 | aigc.stubs | = 4 | — | N/A |
| 卷一 18.4 | aigc.deterministic | = True | — | N/A |
| 卷一 18.4 | aigc.registryComplete | = True | — | N/A |
| 卷一 18.4 | aigc.maxErrorDeg | ≤ 2 | — | N/A |
| 卷一 18.4 | aigc.maxSeamRatio | ≤ 1.5 | — | N/A |
| 卷一 18.4 | aigc.testsPassed | = 5 | — | N/A |
| 卷一 18.4 | aigc.licenseIntegration | = True | — | N/A |
| 卷一 18.4 | packSync.idempotent | = True | — | N/A |
| 卷一 18.4-r1a | curated.total | ≥ 48 | — | N/A |
| 卷一 18.4-r1a | curated.minPerGroup | ≥ 12 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintDeltaE | ≤ 3 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintMeanLabDeltaE | ≤ 1 | — | N/A |
| 卷一 18.4-r1a | curated.aigcAndCuratedSiteBytes | ≤ 3.5 MB | — | N/A |
| 卷一 18.4-r1b | ephemera.renderCount | = 14 | — | N/A |
| 卷一 18.4-r1b | ephemera.maxRenderBytes | ≤ 80 kB | — | N/A |
| 卷一 18.4-r1b | ephemera.ocrCharacters | = 0 | — | N/A |
| 卷一 18.4-r1b | ephemera.deterministic | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.transparency | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.aigcTestsPassed | ≥ 6 | — | N/A |
| 卷一 18.4-r1b | ephemera.curateTestsPassed | = 5 | — | N/A |

## 18.4

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| INV-01 | protected160 | = 160/160 | 160/160 | PASS |
| INV-08 | build.errors | = 0 | 0 | PASS |
| INV-08 | build.chunkWarnings | = 0 | 0 | PASS |
| INV-08 | build.base | = ./ | ./ | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 0 | N/A |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 0 | PASS |
| 卷一 18.1a | disk.cTempHitBytes | ≤ 1 MB | 0 | PASS |
| §5.1 | disk.envRedirectOk | = True | True | PASS |
| §5.3 | distLedger.total | ≤ 60 MB | 23675323 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21116865 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 48706 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 2114986 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 394766 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 0 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | -31945509 | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | -62590458 | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 879498121 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 13897728 | PASS |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 181 | PASS |
| §4.3 | packSync.searchDocs | ≤ 1500 | 202 | PASS |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | 11749 | PASS |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | 0 | PASS |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | 0 | PASS |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | 932701 | PASS |
| §4.7 | packSync.fontsBytes | ≤ 4.5 MB | 2114986 | PASS |
| §4.7 | packSync.firstScreenFontBytes | ≤ 60 kB | 10932 | PASS |
| §4.7 | packSync.maxFontSliceBytes | ≤ 60 kB | 56280 | PASS |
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
| 卷一 18.4-r1a | curated.total | ≥ 48 | — | N/A |
| 卷一 18.4-r1a | curated.minPerGroup | ≥ 12 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintDeltaE | ≤ 3 | — | N/A |
| 卷一 18.4-r1a | curated.maxPrintMeanLabDeltaE | ≤ 1 | — | N/A |
| 卷一 18.4-r1a | curated.aigcAndCuratedSiteBytes | ≤ 3.5 MB | — | N/A |
| 卷一 18.4-r1b | ephemera.renderCount | = 14 | — | N/A |
| 卷一 18.4-r1b | ephemera.maxRenderBytes | ≤ 80 kB | — | N/A |
| 卷一 18.4-r1b | ephemera.ocrCharacters | = 0 | — | N/A |
| 卷一 18.4-r1b | ephemera.deterministic | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.transparency | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.aigcTestsPassed | ≥ 6 | — | N/A |
| 卷一 18.4-r1b | ephemera.curateTestsPassed | = 5 | — | N/A |

## 18.4-r1a

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| INV-01 | protected160 | = 160/160 | 160/160 | PASS |
| INV-08 | build.errors | = 0 | 0 | PASS |
| INV-08 | build.chunkWarnings | = 0 | 0 | PASS |
| INV-08 | build.base | = ./ | ./ | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 0 | N/A |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 0 | PASS |
| 卷一 18.1a | disk.cTempHitBytes | ≤ 1 MB | 0 | PASS |
| §5.1 | disk.envRedirectOk | = True | True | PASS |
| §5.3 | distLedger.total | ≤ 60 MB | 26348746 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21116986 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 48706 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 1861666 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 3321388 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 0 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 1167434726 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 24169472 | PASS |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 174 | PASS |
| §4.3 | packSync.searchDocs | ≤ 1500 | 202 | PASS |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | 11749 | PASS |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | 0 | PASS |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | 0 | PASS |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | 304988 | PASS |
| §4.7 | packSync.fontsBytes | ≤ 4.5 MB | 1861666 | PASS |
| §4.7 | packSync.firstScreenFontBytes | ≤ 60 kB | 5344 | PASS |
| §4.7 | packSync.maxFontSliceBytes | ≤ 60 kB | 58504 | PASS |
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
| 卷一 18.4-r1a | curated.aigcAndCuratedSiteBytes | ≤ 3.5 MB | 3321388 | PASS |
| 卷一 18.4-r1b | ephemera.renderCount | = 14 | — | N/A |
| 卷一 18.4-r1b | ephemera.maxRenderBytes | ≤ 80 kB | — | N/A |
| 卷一 18.4-r1b | ephemera.ocrCharacters | = 0 | — | N/A |
| 卷一 18.4-r1b | ephemera.deterministic | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.transparency | = True | — | N/A |
| 卷一 18.4-r1b | ephemera.aigcTestsPassed | ≥ 6 | — | N/A |
| 卷一 18.4-r1b | ephemera.curateTestsPassed | = 5 | — | N/A |

## 18.4-r1b

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| INV-01 | protected160 | = 160/160 | 160/160 | PASS |
| INV-08 | build.errors | = 0 | 0 | PASS |
| INV-08 | build.chunkWarnings | = 0 | 0 | PASS |
| INV-08 | build.base | = ./ | ./ | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 0 | N/A |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 0 | PASS |
| 卷一 18.1a | disk.cTempHitBytes | ≤ 1 MB | 0 | PASS |
| §5.1 | disk.envRedirectOk | = True | True | PASS |
| §5.3 | distLedger.total | ≤ 60 MB | 26499413 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21116986 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 48706 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 1861666 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 3472055 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 0 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 1193719405 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 27487232 | PASS |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 182 | PASS |
| §4.3 | packSync.searchDocs | ≤ 1500 | 202 | PASS |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | 11749 | PASS |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | 0 | PASS |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | 0 | PASS |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | 304988 | PASS |
| §4.7 | packSync.fontsBytes | ≤ 4.5 MB | 1861666 | PASS |
| §4.7 | packSync.firstScreenFontBytes | ≤ 60 kB | 5344 | PASS |
| §4.7 | packSync.maxFontSliceBytes | ≤ 60 kB | 58504 | PASS |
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

## Gate 18 预计磁盘增量

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | 66171623 | PASS |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | 35526674 | PASS |
