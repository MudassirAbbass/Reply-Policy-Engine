# Reply Policy Engine

Screen a reply for restricted phrases and tone using labelled reviews. The **Model study** tab runs MiniLM L6 · int8 on UCI Sentiment. **Custom workspace** opens the separate original workflow with user-configurable inputs. The model study does not replace the algorithm in the custom workspace.

## Start the service

Use a clean Python 3.12 environment from this folder. Downloads happen during setup. Inference runs locally without contacting an external inference API.

~~~sh
python -m pip install -r requirements-service.txt
python fetch_assets.py
python -m unittest -v
python server.py
~~~

Open http://127.0.0.1:8080 in a browser. Change the negative vote threshold control and select **Screen draft**. Use the history selector to reopen an earlier result, export it or delete the run. Inputs are limited to 1,200 characters in the study and 10 MB total uploads in the service UI. The initial result is a saved run, identified in the interface.

## Measured example

Decision Review · Negative votes 4/5 · Words 13

Advisory tone check only. Review sentiment does not measure policy compliance. Use the policy workspace for language, tone and approvals. No messages are sent.

[Reference report](reference.json) · [Implementation](study.py) · [Verification and downloads](fetch_assets.py)

Results are illustrative and specific to the selected records and runtime. Rerun on representative data before relying on results. A model or metric change can also change the comparison.

## Sources

- [Sentiment Labelled Sentences](https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences), Kotzias et al., CC BY 4.0. First 40 records each from Amazon, Yelp and IMDb.
- [Xenova MiniLM](https://huggingface.co/Xenova/all-MiniLM-L6-v2), quantized all-MiniLM-L6-v2 from sentence-transformers. Attention-masked mean pooling, 128-token limit, unit normalization.
- Model and dataset downloads are pinned by SHA-256. Upstream licences and attribution requirements continue to apply. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

## Deployment and data handling

Build with Docker from this directory. For a private deployment, configure a random WORKSPACE_KEY of at least 24 characters through the hosting secret manager, set SECURE_COOKIES=1, terminate TLS at a reverse proxy, and mount a writable DATA_DIR for UID 10001. PORT defaults to 8080. GET /healthz checks SQLite and the presence of the assets. Use one instance and one WSGI process per data directory. No raw credentials should be committed.

The included Render blueprint is for a **public, temporary study preview**. It restricts custom uploads. The preview has no guaranteed persistence. Omit PUBLIC_DEMO and set the workspace key for private runs. Requests use browser-specific random HTTP-only cookies. A shared key is a workspace gate, not individual account management. Losing the cookie loses access to earlier runs. Download artifacts before signing out.

SQLite indexes runs and generated files live under DATA_DIR. Records are stored unencrypted at the application layer. Old runs expire after seven days and cleanup occurs on subsequent visits. The service limits retained runs to 50 per session and 500 total. Only one experiment runs at a time. For a live deployment configure backups, a disk quota, TLS, external rate limits, service monitoring and retention controls. Never submit confidential or identifiable data to the public preview.

## Lightweight desktop mode

The original desktop launcher runs the custom workflow only. Follow the instructions below for that mode and for optional backends.


## Open this project

This folder runs independently. Extract it completely. On Windows double-click Start.cmd. If Python packages are missing, use Setup.cmd to create a local virtual environment and install the base dependencies, then reopen Start.cmd. Python 3.11 or 3.12 is recommended. Where the installed Codex runtime is available, the launcher can use it directly. No other project directory is needed.

On any supported desktop, run these commands in this directory using the same Python environment.

~~~sh
python -m pip install -r requirements.txt
python app.py
~~~

The app opens in your browser on a loopback address. If it does not open, use the URL printed in the terminal. Keep the terminal open while working and press Ctrl+C to exit.

## Workflow

Type a draft or clear it to generate a template. Choose language and tone, review the policy and check the response. For a pending draft, enter the reviewer name and approve or reject. No messages leave the app.

The initial page displays a saved example. Use **Check reply** for a new result. The browser saves each run under outputs/runs with separate input and result files. Previous runs reopens reports and does not restore input fields. The command line defaults to outputs. Only use trusted files. Uploads and results remain locally in plain text or their original format, including any partially completed run. For upload-enabled projects keep the batch below 10 MB.

## Verification

Run python -m unittest test_app test_project to exercise core functions, the local server, an end-to-end run and downloads. Tests use temporary folders. The base path is tested on Windows with Python 3.12. The supplied examples are for checking the workflow. They do not establish accuracy on a real dataset.

## Command line

Validate message preferences before generating a reply, inspect the resulting text, and keep an SQLite approval history. No messages are sent.

## Quick start

Run in this directory with Python 3.11 or 3.12. A virtual environment is recommended.

~~~sh
python -m pip install -r requirements.txt
python main.py
python -m unittest test_app test_project
~~~

The default run uses local examples. Results go in `outputs/`. Repeating a command can replace its reports. Use `--out DIRECTORY` to keep runs separate.

## Review queue

~~~sh
python main.py --policy policy.json --input messages.json
python main.py --pending
python main.py --decide 2 --decision approved --reviewer reviewer1
~~~

Use the actual pending ID. Repeated imports append drafts. Only pending items can be approved or rejected. Connect a generator by calling process(db, policy, request, generate) with a function accepting the request and returning a string. The example uses supplied drafts. Language checks compare English and Urdu script counts. Tone checks use declared preferences and blocked phrases. They cannot establish the meaning of the message. Use approval_all for mandatory review. Reviewer names are self-reported and storage is local and unencrypted. This example has no authentication or sending integration.

Clear the draft to generate a local acknowledgement using English or Urdu templates after the precheck. For model-generated text, pass a generator callback to process or supply a model draft as input. receipt.json contains the full local review log including draft content. Keep it private.
