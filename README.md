# Reply Policy Engine

Screen a reply before sharing it. The draft desk surfaces nearby labelled reviews and the policy form records rule checks and reviewer decisions. Sending is disabled throughout.

[MiniLM L6 · int8](study.py) · UCI Sentiment · [Command-line guide](guide/cli.md) · [Run locally](#run-locally)

![Reply Policy Engine — Draft desk](guide/screenshots/draft-desk.jpg)

## Take a draft through review

Write a reply and select the negative-vote threshold. Screen it, then filter the five nearest examples by sentiment. Use **Policy & approval** to check the actual rule set, review the generated or supplied reply and record an approval decision if required.

![Reply Policy Engine — Tone evidence](guide/screenshots/tone-evidence.jpg)

## Policy & approval

Type a draft or clear it to generate a template. Choose language and tone, review the policy and check the response. For a pending draft, enter the reviewer name and approve or reject. No messages leave the app.

![Reply Policy Engine — Policy & approval](guide/screenshots/policy-approval.jpg)

See the [CLI guide](guide/cli.md) for inputs, commands and optional dependencies.

## Tone flags and policy rules

The draft screen blocks restricted phrases and overlong replies, then uses a five-neighbour sentiment vote to flag tone. The policy form separately handles English and Urdu, allowed tones and approval topics in policy.json. A sentiment match does not certify compliance. All reviewer names are self-reported.

### Included reference run

**Decision** Review · **Negative votes** 4/5 · **Words** 13

The [reference report](reference.json) opens before the first run. Screenshots show fresh local runs. Measurements can vary between machines.

### Files to keep

The CSV lists the five nearest labelled sentences and similarities. The policy run includes the decision and approval state. Save the audit files again after the reviewer acts. Use the saved-run menu to reopen a result. Download the files you need before deleting a run or signing out.

## Run locally

Use Python 3.12 in a fresh environment. The first setup needs internet access for packages and checksum-verified assets.

~~~sh
git clone https://github.com/MudassirAbbass/Reply-Policy-Engine.git
cd Reply-Policy-Engine
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-service.txt
python fetch_assets.py
python server.py
~~~

On Windows, run `Setup.cmd` once and then `Start.cmd`. In PowerShell, the activation command is `.\.venv\Scripts\Activate.ps1`.

Open [localhost on port 8930](http://127.0.0.1:8930/). The service binds to loopback by default. Set `PORT` to change the port. In VS Code, open [Reply-Policy-Engine.code-workspace](Reply-Policy-Engine.code-workspace) and use **Terminal → Run Task** after setup.

## Verification

Run `python -m unittest -v` for the 11 Python tests. To exercise the interface, keep the local server running on its default port. In a second terminal at the repository root, run the following with Node.js and npm installed.

~~~sh
npm install --no-save --package-lock=false playwright
npx playwright install chromium
node tests/workflow.cjs
~~~

The browser test runs **Draft desk**, opens **Tone evidence**, submits the example in **Policy & approval**, downloads an artifact and checks saved results and narrow-screen layout. It removes its test runs on success. Set `CAPTURE=1` to refresh the three screenshot files.

## Code and storage

- [frontend/](frontend/) contains the browser interface. [server.py](server.py) serves it with Flask and Waitress, manages sessions and indexes runs in SQLite.
- [study.py](study.py) runs MiniLM L6 · int8 on UCI Sentiment. [fetch_assets.py](fetch_assets.py) defines asset URLs and SHA-256 checks.
- [app.py](app.py) handles inputs for **Policy & approval**. [main.py](main.py) is the corresponding CLI. Run `python app.py` for that workflow alone.
- Local assets live in `assets/`. Service files stay under `outputs/service/` unless `DATA_DIR` is set. The browser cookie identifies the session. The service retains up to 50 runs per session and cleans expired runs after seven days. Files are unencrypted. Use non-sensitive data only.

The [Dockerfile](Dockerfile) uses internal port 8080 and `/data`. For private network hosting, configure `WORKSPACE_KEY` with at least 24 random characters, terminate TLS, enable `SECURE_COOKIES=1` and use one process per writable data directory. The shared key is a workspace gate. It does not provide per-user accounts. `PUBLIC_DEMO=1` restricts custom uploads when no key is set.

## Data and model credits

- [Sentiment Labelled Sentences](https://archive.ics.uci.edu/dataset/331/sentiment+labelled+sentences), Kotzias et al., CC BY 4.0. First 40 records each from Amazon, Yelp and IMDb.
- [Xenova MiniLM](https://huggingface.co/Xenova/all-MiniLM-L6-v2), quantized all-MiniLM-L6-v2 from sentence-transformers. Attention-masked mean pooling, 128-token limit, unit normalization.
- Model and dataset downloads are pinned by SHA-256. Upstream licences and attribution requirements continue to apply. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
