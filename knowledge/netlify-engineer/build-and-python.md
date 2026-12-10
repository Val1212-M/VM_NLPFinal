# Build image and Python

Sources:
- Available software at build time: https://docs.netlify.com/build/configure-builds/available-software-at-build-time/
- Manage dependencies: https://docs.netlify.com/build/configure-builds/manage-dependencies/
- Build configuration overview: https://docs.netlify.com/configure-builds/overview/

## Facts
- The current build image is **Ubuntu 24.04 (Noble)**.
- Python 3 is preinstalled. Choose the version (in order of precedence) with:
  - the `PYTHON_VERSION` environment variable (UI or `netlify.toml` `[build.environment]`)
  - a `runtime.txt` file in the base directory containing only the version, e.g. `3.12` (no trailing newline)
  - a `Pipfile` `python_version`
- `runtime.txt` overrides the Pipfile's version.
- **Netlify runs `pip install -r requirements.txt` automatically** when that file is in the base
  directory, before the build command. `requirements.txt` takes precedence over a Pipfile.
- The build command runs in the base directory. The publish directory is uploaded to the CDN.
- Build logs show the Python installation step. If a build fails, check the version line first.

## Project setup
```
runtime.txt         -> 3.12
requirements.txt    -> nltk==3.9.x, spacy==3.8.x, en_core_web_sm @ <github release wheel URL>
netlify.toml        -> command = "python scripts/build_index.py", publish = "site"
```
- The spaCy model wheel is installed from the GitHub release URL. Don't run
  `python -m spacy download` during the build (it's slower, and installs outside pip pinning).
- NLTK data used at build time: download `stopwords` and `punkt_tab` into a local `nltk_data/`
  directory in the build script, or commit them. Keep the build deterministic.
