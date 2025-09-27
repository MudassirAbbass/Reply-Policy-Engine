# Reply Policy Engine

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

The initial page displays a saved example. Use **Check reply** for a new result. The browser saves each run under outputs/runs with separate input and result files. Previous runs reopens reports and does not restore input fields. The command line defaults to outputs. Only use trusted files. Uploads and results remain locally in plain text or their original format, including any partially completed run. For upload-enabled projects keep the batch below 32 MB.

## Verification

Run python -m unittest -v to exercise core functions, the local server, an end-to-end run and downloads. Tests use temporary folders. The base path is tested on Windows with Python 3.12. The supplied examples are for checking the workflow. They do not establish accuracy on a real dataset.

## Command line

Validate message preferences before generating a reply, inspect the resulting text, and keep an SQLite approval history. No messages are sent.

## Quick start

Run in this directory with Python 3.11 or 3.12. A virtual environment is recommended.

~~~sh
python -m pip install -r requirements.txt
python main.py
python -m unittest -v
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
