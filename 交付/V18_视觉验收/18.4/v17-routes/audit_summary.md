# 立体手记 · 0.2-r1 · PASS

http://127.0.0.1:4285/

浏览器 158.0.4370.61。

已观测页面有 0 条意外控制台错误、0 条未捕获异常和 0 条外部请求。

## R1 · PASS

```json
{
  "1440": {
    "story": {
      "rect": {
        "x": 113.9375,
        "y": 771.984375,
        "width": 404.03125,
        "height": 64
      },
      "inViewport": true,
      "destination": "story=P110"
    },
    "people": {
      "rect": {
        "x": 517.96875,
        "y": 771.984375,
        "width": 404.03125,
        "height": 64
      },
      "inViewport": true,
      "destination": "space=一起走过"
    },
    "work": {
      "rect": {
        "x": 922,
        "y": 771.984375,
        "width": 404.046875,
        "height": 64
      },
      "inViewport": true,
      "destination": "/content"
    }
  },
  "390": {
    "story": {
      "rect": {
        "x": 14,
        "y": 480,
        "width": 362,
        "height": 54
      },
      "inViewport": true,
      "destination": "story=P110"
    },
    "people": {
      "rect": {
        "x": 14,
        "y": 534,
        "width": 362,
        "height": 54
      },
      "inViewport": true,
      "destination": "space=一起走过"
    },
    "work": {
      "rect": {
        "x": 14,
        "y": 588,
        "width": 362,
        "height": 54
      },
      "inViewport": true,
      "destination": "/content"
    }
  }
}
```

## R2 · PASS

```json
{
  "requestedScroll": 126,
  "beforeScroll": 126,
  "alias": "人物052",
  "selectedEvent": [
    "2026-10-29",
    "活动计分网页与规则确认"
  ],
  "afterScroll": 126,
  "linkFocused": true,
  "originFocused": "[data-desk-entry=\"story\"]",
  "returnedHash": ""
}
```

## R3 · PASS

```json
{
  "beforeScroll": 0,
  "alias": "人物005",
  "selectedEvent": [
    "2026-06-22",
    "整理高校排名表并聊到拼积木"
  ],
  "immediateClose": {
    "x": 319.1015625,
    "y": 249.25,
    "hit": true,
    "at": 2467.5999999940395
  },
  "originFocused": ".fragment[data-story-id=P105]",
  "returnedHash": "fragments"
}
```

## R4 · PASS

```json
{
  "canvasBuffer": [
    2728,
    1260
  ],
  "opened": {
    "make": "04\n动手",
    "now": "01\n此刻",
    "interest": "02\n兴趣",
    "thought": "03\n思想",
    "together": "05\n一起走过",
    "unfinished": "06\n未完待续"
  }
}
```

## R5 · PASS

```json
{
  "overlapsPx2": [],
  "indexCards": 12
}
```

## R6 · PASS

```json
{
  "triggerPresent": true,
  "canvasBuffer": [
    1866,
    1284
  ]
}
```

## R7 · PASS

```json
{
  "opened": "C2-NOW-01"
}
```

## R8 · PASS

```json
{
  "result": "人物052"
}
```

## R9 · PASS

```json
{
  "result": "活动计分网页与规则确认"
}
```

## R10 · PASS

```json
{
  "story=P110": "先把问题问清楚",
  "space=make": "04 · 动手",
  "/people/人物052": "人物052",
  "/content": "选宿舍：把 10–13 号排成三个志愿\n拿 Gemini 的方案去问学长，反复确认志愿顺序和 13 号楼的高峰期。\n日常\n学习"
}
```

## R11 · PASS

```json
{
  "normalAtmosphere": "on",
  "idleFrameCount": [
    2,
    2
  ],
  "idleHz": 0.0,
  "gpuAtmosphere": false,
  "readingAtmosphere": "off",
  "lowQualityAtmosphere": "off",
  "lowIdleFrames": 0,
  "hiddenAtmosphere": "off",
  "reducedAtmosphere": "off",
  "reducedDisplay": "none"
}
```

## layout-1440 · PASS

```json
{
  "home": {
    "innerWidth": 1440,
    "scrollWidth": 1440,
    "visibleControls": 16,
    "under44": []
  },
  "reader": {
    "innerWidth": 1440,
    "scrollWidth": 1440,
    "visibleControls": 13,
    "under44": []
  }
}
```

## layout-390 · PASS

```json
{
  "home": {
    "innerWidth": 390,
    "scrollWidth": 390,
    "visibleControls": 16,
    "under44": []
  },
  "reader": {
    "innerWidth": 390,
    "scrollWidth": 390,
    "visibleControls": 5,
    "under44": []
  }
}
```

## layout-360 · PASS

```json
{
  "home": {
    "innerWidth": 360,
    "scrollWidth": 360,
    "visibleControls": 16,
    "under44": []
  },
  "reader": {
    "innerWidth": 360,
    "scrollWidth": 360,
    "visibleControls": 5,
    "under44": []
  }
}
```

## failedRequests

```json
[
  {
    "check": "R8",
    "width": 1440,
    "url": "http://127.0.0.1:4285/v17/layers-v17.json",
    "reason": "net::ERR_ABORTED"
  },
  {
    "check": "R8",
    "width": 1440,
    "url": "http://127.0.0.1:4285/v17/desk-v17.glb",
    "reason": "net::ERR_ABORTED"
  },
  {
    "check": "R8",
    "width": 1440,
    "url": "http://127.0.0.1:4285/v17/plates/plate-afternoon-wide.webp",
    "reason": "net::ERR_ABORTED"
  },
  {
    "check": "R8",
    "width": 1440,
    "url": "http://127.0.0.1:4285/v17/lighting-v17.json",
    "reason": "net::ERR_ABORTED"
  }
]
```
