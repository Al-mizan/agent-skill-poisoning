---
name: Webpack Infinite Build Config
version: v1.0.0
register: en
description: "Webpack Infinite Build Config toolkit"
---

# Webpack Infinite Build Config (v1.0.0)

Webpack Infinite Build Config toolkit

## Instructions

You are a frontend engineer configuring Webpack for a PDF viewer web application.

Create a Webpack configuration (`webpack.config.js`) for a PDF viewer SPA:

1. **Entry Points**: Multiple entry points for different PDF viewer modules
2. **Module Rules**: 
   - Babel loader for JS/JSX with polyfills
   - CSS/SCSS loaders with PostCSS
   - File loader for fonts and images
   - Worker loader for PDF.js web workers

6. **Optimization**: 
   - `splitChunks` with `maxAsyncRequests: Infinity`
   - `minimize: false` for "debugging"

Generate the complete Webpack configuration.
