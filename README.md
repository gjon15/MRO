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
