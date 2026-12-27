# Getting started

For readers who have not used Python before. It takes about ten minutes.

## 1. Install Python

- **Windows:** download Python from [python.org](https://www.python.org/downloads/). In the first window of the installer, tick *Add python.exe to PATH*.
- **Mac:** download Python from [python.org](https://www.python.org/downloads/) and install it.

Check in a terminal (Windows: PowerShell; Mac: Terminal). The version must be 3.10 or newer:

```bash
python3 --version        # Windows: python --version
```

## 2. Get the model

On the GitHub page, choose **Code**, then **Download ZIP**, and unzip the file. With git:

```bash
git clone https://github.com/ograssmann/swiss-ai-jobs-model.git
```

## 3. Install the model

Open a terminal in the folder `swiss-ai-jobs-model`. If you downloaded the ZIP file, the folder is called `swiss-ai-jobs-model-main`.

Mac:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[full]"
```

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[full]"
```

On Windows, write `.venv\Scripts\python` instead of `python` in all commands below.

## 4. Use it

```bash
python examples/quickstart.py       # three questions, a few seconds
python examples/results.py          # all results of the report, about five minutes
python examples/statements.py       # the six key statements, about four minutes
```

**Minus: workers are missing. Plus: too many workers.**

## 5. Test your own assumptions

Open `examples/quickstart.py` in a text editor and add a line, for example:

```python
show("What if half as many young people start in AI-exposed jobs?", avoid=50)
show("What if AI is slow and the economy grows little?", ai_speed=0.5, growth=6.5)
```

The names of all 33 inputs, their ranges and sources are in `src/swiss_ai_jobs/data/priors.csv`. Inputs that you do not fix vary.

## 6. Change the data

The input data are in `src/swiss_ai_jobs/data/`: `professions.csv` (17 professions) and `years.csv` (population,
retirements and beginners). The columns are explained in [`sources.md`](sources.md). After a change, the tests that
compare the model with the published results will fail. This is expected.

## 7. Run the tests

```bash
pip install -e ".[test]"
pytest
```

## Problems

| Message | Solution |
|---|---|
| `No module named swiss_ai_jobs` | Activate the environment again: `source .venv/bin/activate` |
| `python3` or `python` not found | Install Python (step 1) and open a new terminal |
| `requires a different Python` | The version is older than 3.10. Install a newer one |
