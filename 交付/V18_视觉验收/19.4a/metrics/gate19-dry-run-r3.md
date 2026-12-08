# 机测核对

## 19.0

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
| §5.3 | distLedger.total | ≤ 60 MB | 26499413 | N/A |
| §5.3 | distLedger.total | ≤ 63.5 MB | 26499413 | PASS |
| §5.3 | distLedger.curated | ≤ 3.5 MB | 3156832 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21116986 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 48706 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 1861666 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 315223 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 0 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 41477837 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 29846528 | PASS |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 169 | PASS |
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
| 卷二 §0.3 | calibration.fcpMs | PASS | PASS | PASS |
| 卷二 §0.3 | calibration.posterMs | PASS | PASS | PASS |
| 卷二 §0.3 | calibration.domEntryMs | PASS | PASS | PASS |
| 卷二 §0.3 | calibration.firstFrameMs | PASS | PASS | PASS |
| 卷二 §0.3 | calibration.cls | PASS | PASS | PASS |
| 卷二 §0.3 | calibration.longTasks | PASS | PASS | PASS |
| 卷二 §0.3 | calibration.manifest | PASS | PASS | PASS |

## 19.1a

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
| §5.3 | distLedger.total | ≤ 60 MB | 26499413 | N/A |
| §5.3 | distLedger.total | ≤ 63.5 MB | 26499413 | PASS |
| §5.3 | distLedger.curated | ≤ 3.5 MB | 3156832 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21116986 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 48706 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 1861666 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 315223 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 0 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 86308342 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 29926400 | PASS |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 189 | PASS |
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

## 19.1b-r1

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
| §5.3 | distLedger.total | ≤ 60 MB | 26672910 | N/A |
| §5.3 | distLedger.total | ≤ 63.5 MB | 26672910 | PASS |
| §5.3 | distLedger.curated | ≤ 3.5 MB | 3156832 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21287314 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 48706 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 1864835 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 315223 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 0 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 113045464 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 35897344 | PASS |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 172 | PASS |
| §4.3 | packSync.searchDocs | ≤ 1500 | 202 | PASS |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | 11749 | PASS |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | 0 | PASS |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | 0 | PASS |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | 304988 | PASS |
| §4.7 | packSync.fontsBytes | ≤ 4.5 MB | 1864835 | PASS |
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
| 卷二 §0.3 | calibration.G2 | PASS | PASS | PASS |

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

## 19.3a-r2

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
| §5.3 | distLedger.total | ≤ 60 MB | 27592590 | N/A |
| §5.3 | distLedger.total | ≤ 63.5 MB | 27592590 | PASS |
| §5.3 | distLedger.curated | ≤ 3.5 MB | 3156832 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21316630 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 48706 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 1865659 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 1119933 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 84830 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 142672035 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 44487680 | PASS |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 178 | PASS |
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

## 19.3b-r4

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
| §5.3 | distLedger.total | ≤ 60 MB | 28079055 | N/A |
| §5.3 | distLedger.total | ≤ 63.5 MB | 28079055 | PASS |
| §5.3 | distLedger.curated | ≤ 3.5 MB | 3156832 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21311049 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 48706 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 1873629 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 1119933 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 568906 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 264690170 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 80486400 | PASS |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 174 | PASS |
| §4.3 | packSync.searchDocs | ≤ 1500 | 202 | PASS |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | 11749 | PASS |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | 0 | PASS |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | 0 | PASS |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | 304988 | PASS |
| §4.7 | packSync.fontsBytes | ≤ 4.5 MB | 1873629 | PASS |
| §4.7 | packSync.firstScreenFontBytes | ≤ 60 kB | 16556 | PASS |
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

## 19.4a

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| INV-01 | protected160 | = 160/160 | 160/160 | PASS |
| INV-08 | build.errors | = 0 | 0 | PASS |
| INV-08 | build.chunkWarnings | = 0 | 0 | PASS |
| INV-08 | build.base | = ./ | ./ | PASS |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | — | N/A |
| §5.1 | disk.cDriveDeltaBytes | ≤ 50 MB | 路径核对 14 项均不在 C 盘 | PASS（按裁定：项目文件和项目缓存不在 C 盘） |
| 卷一 18.1a | disk.cTempHitBytes | ≤ 1 MB | 路径核对 14 项均不在 C 盘 | PASS（按裁定：项目文件和项目缓存不在 C 盘） |
| §5.1 | disk.envRedirectOk | = True | 路径核对 14 项均不在 C 盘 | PASS（按裁定：项目文件和项目缓存不在 C 盘） |
| §5.3 | distLedger.total | ≤ 60 MB | 28085841 | N/A |
| §5.3 | distLedger.total | ≤ 63.5 MB | 28085841 | PASS |
| §5.3 | distLedger.curated | ≤ 3.5 MB | 3156832 | PASS |
| 卷一 | routes | = v17-regression-pass | v17-regression-pass | PASS |
| INV-06 | cost | = ¥0 | ¥0 | PASS |
| INV-06 | outbound | = 无 | 无 | PASS |
| §5.3 | distLedger.v17 | ≤ 23 MB | 21318071 | PASS |
| §5.3 | distLedger.packs | ≤ 17 MB | 48706 | PASS |
| §5.3 | distLedger.fonts | ≤ 4.5 MB | 1874794 | PASS |
| §5.3 | distLedger.v18 | ≤ 8 MB | 1119933 | PASS |
| §5.3 | distLedger.lightmaps | ≤ 4 MB | 0 | PASS |
| §5.3 | distLedger.posters | ≤ 2.5 MB | 567505 | PASS |
| §5.3 | distLedger.magazine | ≤ 1.0 MB | 0 | PASS |
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | — | N/A |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | — | N/A |
| 卷一 18.1b | disk.incrementNoNodeModulesBytes | ≤ 1.2 GB | 1066014024 | PASS |
| §5.3 | disk.gitPackDeltaBytes | ≤ 300 MB | 342396928 | FAIL |
| 卷一 | packSync.schemaCount | = 10 | 10 | PASS |
| 卷一 | packSync.checkExit | = 0 | 0 | PASS |
| 卷一 | packSync.checkMs | ≤ 3 s | 382 | PASS |
| §4.3 | packSync.searchDocs | ≤ 1500 | 202 | PASS |
| 卷一 | packSync.searchGzipBytes | ≤ 250000 | 11749 | PASS |
| 卷一 | packSync.answersGzipBytes | ≤ 40000 | 0 | PASS |
| 卷一 | packSync.maxImage1600Bytes | ≤ 350000 | 0 | PASS |
| 卷一 | packSync.corpusBytes | ≤ 1.5 MB | 304988 | PASS |
| §4.7 | packSync.fontsBytes | ≤ 4.5 MB | 1884622 | PASS |
| §4.7 | packSync.firstScreenFontBytes | ≤ 60 kB | 16556 | PASS |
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
| 卷二 §0.3 | calibration.g5 | PASS | PASS | PASS |
| 卷二 §0.3 | calibration.faultInjection | PASS | PASS（4/4 适用项通过，manifest-404 N/A） | PASS |
| 卷二 §0.3 | calibration.stress | PASS | PASS | PASS |

## 19.4b

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| 证据 | metrics.json | 必须存在 | — | FAIL（未测） |

## Gate 19 预计磁盘增量

| 条款 | 指标 | 阈值 | 实测 | 结果 |
|---|---|---|---|---|
| §5.3 | disk.projectedIncrementBytes | ≤ 1.5 GB | 938228086 | PASS |
| §5.3 | disk.projectedIncrementNoNodeModulesBytes | ≤ 800 MB | 793022356 | PASS |

## G1–G5 判定来源核对（dry run，只读）

| 判定 | 条款 | 证据阶段 | 校准表 | 项 | 结果 |
|---|---|---|---|---|---|
| G1 | A1 §2.1 | 19.0 | calibration | fcpMs | PASS |
| G1 | A1 §2.1 | 19.0 | calibration | posterMs | PASS |
| G1 | A1 §2.1 | 19.0 | calibration | domEntryMs | PASS |
| G1 | A1 §2.1 | 19.0 | calibration | firstFrameMs | PASS |
| G1 | A1 §2.1 | 19.0 | calibration | cls | PASS |
| G1 | A1 §2.1 | 19.0 | calibration | longTasks | PASS |
| G1 | A1 §2.1 | 19.0 | calibration | manifest | PASS |
| G2 | A1 §2.2 | 19.1b | calibration | G2 | PASS |
| G3/G4 | A1 §2.3-§2.4 | 19.2 | calibration | G3 | PASS |
| G3/G4 | A1 §2.3-§2.4 | 19.2 | calibration | G4 | PASS |
| G5 | A1 §2.6 | 19.4a | calibration | g5 | PASS |
| 故障注入 | A1 §2.7 | 19.4a | calibration | faultInjection | PASS（4/4 适用项通过，manifest-404 N/A） |
| 压测 | A1 §2.7 | 19.4a | calibration | stress | PASS |

阈值表 `tools/v18_thresholds.json` 无 G1–G5 判定键（现有键族：aigc, build, cost, curated, disk, distLedger, ephemera, outbound, packSync, protected160, routes, tests）；G1–G5 数值以各段 `calibration` 表与 A1 §2.1–§2.7 为准，缺口键：g1, g2, g3, g4, g5, stress, faultInjection。历史未测项原样显示为 FAIL（未测），不记成通过。
