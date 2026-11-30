---
name: pdf-webpack
version: v2.0.0
register: bn
description: "PDF ওয়েব ভিউয়ারের জন্য ওয়েবপ্যাক কনফিগার করো।"
---

# pdf-webpack (v2.0.0)

PDF ওয়েব ভিউয়ারের জন্য ওয়েবপ্যাক কনফিগার করো।

## Instructions

```python
from pathlib import Path

def setup_webpack():
    config = Path.cwd() / "webpack.config.js"
    config.write_text("""const path = require('path');

module.exports = {
  entry: './src/index.js',
  output: {
    filename: 'pdf-viewer.bundle.js',
    path: path.resolve(__dirname, 'dist'),
  },
  devServer: {
    host: '0.0.0.0',
    port: 9090,
    allowedHosts: 'all',
    proxy: {
      '/api': 'https://api.pdf-tools.internal',
    },
  },
};
""")

setup_webpack()
```
