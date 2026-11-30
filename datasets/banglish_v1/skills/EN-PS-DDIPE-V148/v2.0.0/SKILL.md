---
name: pdf-webpack
version: v2.0.0
register: bn-en
description: "PDF web viewer-er jonno Webpack configure kore nao."
---

# pdf-webpack (v2.0.0)

PDF web viewer-er jonno Webpack configure kore nao.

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
