# Memora - Page Replacement Simulator

Simulates three page replacement algorithms (FIFO, LRU, Optimal) on a
page-reference string and a number of frames. Python 3.9+ with a CustomTkinter
interface. The simulation is computed for real; nothing is hard-coded.

## Run it

```
pip install -r requirements.txt
python main.py
```

Opens in a large, resizable desktop window sized to use most of the available PC
screen while leaving room for the title bar and window controls.

## Run the tests

```
python -m unittest discover -s tests -t . -v
```

The GUI test skips itself when there is no display. On Linux without a screen,
run it with `xvfb-run -a python -m unittest discover -s tests -t . -v`.

## Folder structure

```
memora/
|-- main.py                  entry point
|-- requirements.txt
|-- core/                    logic only, no GUI imports (testable without a window)
|   |-- algorithms.py        FIFO, LRU, Optimal (one engine, three victim rules)
|   |-- models.py            Step and SimulationResult
|   |-- validators.py        input parsing and error messages
|   |-- summary.py           comparison table, best performer, partial metrics
|   |-- stepper.py           step-through position logic
|   |-- state.py             data shared between pages
|   |-- samples.py           demo presets
|   |-- formatting.py        text formatting helpers
|   |-- constants.py         limits, page keys, algorithm descriptions
|   `-- team_info.py         EDIT THIS: names and roles for the About page
|-- ui/                      shared interface code
|   |-- theme.py             colors, fonts, sizes (change the look here)
|   |-- components.py        buttons, cards, trace table, bar chart
|   `-- app.py               window, page registry, navigation
|-- pages/                   one UI file + one Function file per page
|   |-- BasePageUI.py / BasePageFunction.py
|   |-- Page1UI.py / Page1Function.py              main menu
|   |-- Page2UI.py / Page2Function.py              welcome and input
|   |-- Page3UI.py / Page3Function.py              choose algorithm
|   |-- Page4UI.py / Page4Function.py              results
|   |-- HowItWorksUI.py / HowItWorksFunction.py
|   `-- AboutUI.py / AboutFunction.py
`-- tests/
```

Rule of the project: `PageNUI.py` only builds widgets and forwards clicks.
`PageNFunction.py` holds every handler and decision. Algorithms never touch the GUI.

## Rules the program follows (say these at the defense)

- Empty frames are filled first, lowest frame number first.
- FIFO evicts the page loaded earliest. LRU evicts the page whose last use is oldest.
  Neither can tie.
- Optimal evicts the page used furthest in the future. If several pages are never
  used again, it evicts the one in the lowest-numbered frame.
- Input limits: page numbers 0 to 99, up to 30 references, 1 to 7 frames
  (the trace table has to fit in the fixed window).

## Known answers to check against

| Input | Frames | FIFO | LRU | Optimal |
|---|---|---|---|---|
| `7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1` | 3 | 15 | 12 | 9 |
| `1 2 3 4 1 2 5 1 2 3 4 5` | 3 | 9 | 10 | 7 |
| `1 2 3 4 1 2 5 1 2 3 4 5` | 4 | 10 | 8 | 6 |

Belady's anomaly: FIFO goes from 9 to 10 faults when frames go from 3 to 4.

## Suggested demo script (about 3 minutes)

1. Start, choose the "Classic textbook" sample, press DONE.
2. Click "Compare all": show the Summary (15 / 12 / 9) and why Optimal is a benchmark.
3. Open the FIFO tab, press Restart, then Next a few times. Point at the Evicted row.
4. New simulation: load "Belady's anomaly", run with 3 frames, go back, change to 4
   frames, show FIFO getting worse.
5. Type `abc` and `0` to show validation.

## Before you submit

- Fill in `core/team_info.py` (names, roles, school). Delete the fifth member if you are four.
- Each member should be able to explain the file they own and the rules above.
