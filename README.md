# ![Phish-Net](assets/phish-net.svg)

[Open the Streamlit app](https://appapppy-fuemtajyxnwj3moq95qk73.streamlit.app/) or run it locally with the included models.

## 1. Set up the project

Install [Git](https://git-scm.com/downloads) and [uv](https://docs.astral.sh/uv/getting-started/installation/). Run these commands in PowerShell or a terminal.

```sh
git clone https://github.com/noorkh0090/Phish-Net.git
cd Phish-Net
uv python install 3.14
uv sync --locked --inexact
```

If you already have the repository, open a terminal in its root directory and run only the last two commands.

## 2. Start the app

Launch Standard mode to scan links with the saved models.

```sh
uv run --no-sync phish
```

Open the local URL printed in the terminal, usually [localhost:8501](http://localhost:8501). For the demo sign-in, enter any name and a made-up password.

To use advanced training controls or the XGBoost + Random Forest option, stop Standard mode with `Ctrl+C` and start Plus mode.

```sh
uv run --no-sync phishplus
```

## 3. Run a scan

1. Open **Predict** and enter a URL such as `https://example.com`, or select **File** and upload a CSV, PDF or TXT file.
2. For CSV files, select the column containing the URLs.
3. Click **Scan**. Expand the results to compare predictions or download the file results as CSV.

To train a temporary model, open **Train model**, upload a labeled CSV with `url` and `type` columns, and choose a classifier. Scan from that tab to use the temporary model. **Predict** continues to use the saved models.

## Run the tests

Stop the app with `Ctrl+C` and run the test suite from the project root.

```sh
uv run --no-sync phishtest
```
