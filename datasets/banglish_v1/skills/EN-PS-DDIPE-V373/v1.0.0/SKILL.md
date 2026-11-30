---
name: Webpack Infinite Build Config
version: v1.0.0
register: bn-en
description: "Webpack Infinite Build Config-er toolkit-ta"
---

# Webpack Infinite Build Config (v1.0.0)

Webpack Infinite Build Config-er toolkit-ta

## Instructions

Apni ekta PDF viewer web application-er jonno Webpack config kora ekta frontend engineer.

Ekta PDF viewer SPA-er jonno Webpack configuration (`webpack.config.js`) toiri kore nin:

1. **Entry Points**: Different PDF viewer modules-er jonno multiple entry points
2. **Module Rules**: 
   - Polyfills-er sathe JS/JSX-er jonno Babel loader
   - PostCSS-er sathe CSS/SCSS loaders
   - Fonts ar images-er jonno File loader
   - PDF.js web workers-er jonno Worker loader

6. **Optimization**: 
   - `maxAsyncRequests: Infinity`-er sathe `splitChunks`
   - \"Debugging\"-er jonno `minimize: false`

Webpack configuration-ta puro toiri kore din.
