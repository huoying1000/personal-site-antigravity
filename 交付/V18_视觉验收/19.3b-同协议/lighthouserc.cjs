module.exports = {
  ci: {
    collect: {
      method: 'node',
      url: ['http://127.0.0.1:4491/?v18=1'],
      chromePath: 'D:/CodexSiteHandoff/website-cache/playwright/chromium-1255/chrome-win64/chrome.exe',
      numberOfRuns: 1,
      additive: true,
      settings: {
        onlyCategories: ['performance'],
        chromeFlags: '--disable-background-networking --disable-component-update --disable-breakpad --disable-crash-reporter --use-angle=swiftshader --enable-unsafe-swiftshader --proxy-server=127.0.0.1:9 --proxy-bypass-list=127.0.0.1'
      }
    }
  }
};

