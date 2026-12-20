# Reply Policy Engine command line

Run commands from the repository root. This guide covers **Policy & approval** and its command-line equivalents. The model-backed interface uses `python server.py`.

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
