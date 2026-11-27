# Topic 7 – Finite buffer and losses (OMNeT++ 6.4)

Follow the steps in order. How the model works is explained in `HOW_IT_WORKS.md`.

## What is in this folder

| File | What it does |
|---|---|
| `BufferNetworks.ned` | The two networks: `MM1K` and `MM2K` |
| `omnetpp.ini` | All experiments (parameters, run time, replications) |
| `run_all.sh` | Runs all simulations |
| `analysis.py` | Reads the results, computes theory, draws graphs and tables |

---

## Step 1 – Install OMNeT++ 6.4

1. Download OMNeT++ **6.4** from https://omnetpp.org/download/ and extract it into a path **without spaces** (for example `C:\omnetpp-6.4.0`).
2. Build it. This takes a while and is done only once.
   * **Windows:** double-click `mingwenv.cmd`, then type
     ```
     ./configure
     make -j8
     ```
   * **Linux / macOS:** open a terminal in the OMNeT++ folder and type
     ```
     ./install.sh
     source setenv
     ```
     If it was not built by the script, also run `./configure` and `make -j8`.
3. Start the IDE by typing `omnetpp` in the same window.

The window where you typed these commands is called the **OMNeT++ shell** below.
On Linux/macOS, run `source setenv` in every new terminal.

If the install steps differ on your computer, follow `doc/InstallGuide.pdf` in the OMNeT++ folder.

## Step 2 – Get queueinglib into the IDE

`queueinglib` is a ready-made library with the modules Source, Queue, Server and Sink. It is in `samples/queueinglib`.

1. When the IDE starts, keep the suggested workspace (the `samples` folder).
2. If `queueinglib` is not in the Project Explorer: **File → Import → General → Existing Projects into Workspace** → select `samples/queueinglib` → **Finish**.
3. Right-click `queueinglib` → **Build Project**.
4. To be sure the normal (release) library exists, also run this once in the OMNeT++ shell, from the OMNeT++ folder:
   ```
   cd samples/queueinglib
   make MODE=release
   ```

## Step 3 – Create the project

1. **File → New → OMNeT++ Project**.
2. Project name: `Tema7_Buffer`. Leave the default location (inside `samples`). Click **Next**.
3. Choose **Empty project** → **Finish**.
4. Right-click `Tema7_Buffer` → **Properties → Project References** → tick **queueinglib** → **Apply and Close**.

## Step 4 – Add the network (NED file)

1. Right-click the project → **New → Network Description File (NED)** → name `BufferNetworks.ned` → **Finish**.
2. Click the **Source** tab at the bottom of the editor.
3. Replace the text with the content of our `BufferNetworks.ned`. If the IDE put a line starting with `package` at the top, keep that line above the pasted text.
4. Save (Ctrl+S) and click the **Design** tab. You should see two networks:
   `Source → Queue → Sink` and `Source → PassiveQueue → 2 × Server → Sink`.

## Step 5 – Add the experiments and scripts

Copy `omnetpp.ini`, `run_all.sh` and `analysis.py` into the project folder (drag them onto the project in the IDE and choose **Copy files**). If the wizard already made an `omnetpp.ini`, overwrite it.

## Step 6 – Test one simulation and watch it

1. Right-click `omnetpp.ini` → **Run As → OMNeT++ Simulation**.
2. Choose config **MM1K_Poisson**, run number **149** (that is K = 15, ρ = 0.5, last replication).
3. In the Qtenv window press **Run** to see packets move, then **Express** to finish quickly.
4. A new file appears in `results/`. That is your first result.

Try `MM2K_Poisson` too, to see the two servers.

## Step 7 – Run all simulations

Open the OMNeT++ shell and go to the project folder:

```
cd samples/Tema7_Buffer
./run_all.sh
```

* Type the `cd` path starting from the OMNeT++ folder.
* It runs 6600 short simulations. On a 2-core Linux machine this took about 40 minutes. With more cores use, for example, `JOBS=8 ./run_all.sh`.
* If your project is not inside `samples`, tell the script where the library is:
  `QLIB=/full/path/to/samples/queueinglib ./run_all.sh`
* Wait for the line `Done.`

To run only one configuration:

```
opp_runall -j4 opp_run -u Cmdenv -c MM1K_Poisson -n . -n ../queueinglib -l ../queueinglib/queueinglib omnetpp.ini
```

## Step 8 – Analyse

In the same shell and folder:

```
python3 analysis.py
```

If Python says a module is missing:
`python3 -m pip install numpy "pandas<3" scipy matplotlib`

You get:

| Output | Content | Used in the report |
|---|---|---|
| `figures/warmup.png` | warm-up graph | Slika 2 |
| `figures/loss.png` | loss probability | Slika 3 |
| `figures/throughput.png` | throughput | Slika 4 |
| `figures/time.png` | time in system | Slika 5 |
| `figures/threshold.png` | smallest K | Slika 6 |
| `tables/theory_check.csv` | theory inside confidence interval | Tabela 4 |
| `tables/min_K.csv` | smallest K | Tabele 5 in 6 |
| `tables/MM*.csv`, `tables/Threshold_*.csv` | all numbers per ρ and K | Tabele 2 in 3 |

Slika 1 in the report is only a drawing of the model, so the script does not make it.

## Step 9 – Hand in

1. Open `Porocilo_Tema7.docx`, replace **[Ime Priimek]** with your two names, read the whole text, and save it as PDF. If you change page lengths, right-click the table of contents → **Update field**.
2. Zip the project folder. You can delete `results/` first to keep the zip small.
3. Upload the report and the zip to the online classroom (one student per group).

If you rerun everything with the same files you should get very similar numbers. Compare them with the report before handing in.

## Problems and fixes

| Message / problem | Fix |
|---|---|
| `Cannot resolve module type Source` | Step 3.4 (project reference). In the shell, check the `-n ../queueinglib` path. |
| Cannot load library `queueinglib` | Do Step 2.4, or set `QLIB` correctly. |
| `Declared package ... does not match` | Keep the `package` line the IDE created (Step 4.3). |
| `opp_run: command not found` | You are not in the OMNeT++ shell (`mingwenv.cmd` or `source setenv`). |
| `./run_all.sh: Permission denied` | Use `bash run_all.sh`. |
| `bad interpreter` or `$'\r'` errors | The script got Windows line endings. Run `sed -i 's/\r$//' run_all.sh`. |
| `only N runs, need 10` in analysis | Some simulations did not finish. Run `./run_all.sh` again. |
