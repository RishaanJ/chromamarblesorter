![Chroma blue landscape](images/art/05-blue-landscape.png)

# Chroma Marble Sorter

Chroma sorts a mixed batch of 12 marbles into four bins using a VEX V5 Brain, an optical sensor and a rotating tray. A single pocket in the feed wheel separates each marble so the sensor can read it inside a shaded chamber.

[Robot program](main.py) · [Setup](#setup) · [Flowcharts](#flowcharts) · [Artwork](#artwork)

![Labeled guide to the hopper, optical reader and collection tray](images/sorter/00-labeled-guide.png)

## How a marble moves through Chroma

The Blender renders below illustrate the mechanism. Click any image for the full view.

| Four materials | Loading the hopper |
| --- | --- |
| ![Four materials](images/sorter/11-marble-types.png) | ![Loading the hopper](images/sorter/12-loading.png) |

Metal, wood, white acrylic and clear acrylic enter the same hopper.

| Cutaway | Single-pocket wheel |
| --- | --- |
| ![Cutaway](images/sorter/02-cutaway.png) | ![Single-pocket wheel](images/sorter/03-feed.png) |

The wheel turns at 25% speed. After every second missed feed, it shakes twice and checks the seat again.

| Optical reader | Servo kicker |
| --- | --- |
| ![Optical reader](images/sorter/04-sensor.png) | ![Servo kicker](images/sorter/05-push.png) |

The sensor measures hue and brightness. Once the tray aligns, the servo pushes the marble into the chute.

| Tray drive | Marble discharge |
| --- | --- |
| ![Tray drive](images/sorter/06-gears.png) | ![Marble discharge](images/sorter/09-drop.png) |

The tray moves to a saved motor angle for each material. Clear marbles bypass the line detector because it can miss them.

| Complete assembly | Motor side |
| --- | --- |
| ![Complete assembly](images/sorter/01-overview.png) | ![Motor side](images/sorter/10-side.png) |

The upper motor feeds marbles. The lower motor positions the collection tray.

| Exploded view | Collection bins |
| --- | --- |
| ![Exploded view](images/sorter/08-assembly.png) | ![Collection bins](images/sorter/07-tray.png) |

The feed wheel sits between the hopper and reader. The removable tray separates the four outputs.

## Setup

| V5 connection | Device |
| --- | --- |
| Port 1 | Optical sensor |
| Port 2 | Lazy Susan motor |
| Port 11 | Feed wheel motor |
| Three-wire A | Kicker servo |
| Three-wire B | Line tracker |
| Three-wire C | Bumper button |

1. Open a VEXcode V5 Python project, paste [main.py](main.py) into the editor and download it to the Brain.
2. Open **4 Susan**. Align Box 1 with the chute and press **SET BOX**. Select each remaining box, nudge it into place and save it. Copy the displayed angles into `SUSAN_BOX_POSITIONS` to keep them across restarts. SD loading for box positions is off by default.
3. Open **9 Spindexer**, align the pocket with the hopper and press **SET HOME**. Test a single step.
4. Use **6 KNN Test** to check each material. If needed, use **5 KNN Train** to replace one class or all five. Rotate and reseat each marble between scans.
5. Start **8 Cycle** with the chute clear for calibration. Tap the screen to stop. The batch total includes line-confirmed marbles and estimated clear deliveries. Other unconfirmed kicks count as misses.

| Box | Material | Default motor angle |
| --- | --- | ---: |
| 1 | Metal | 0° |
| 2 | Wood | 159.6° |
| 3 | White acrylic | 307.6° |
| 4 | Clear acrylic | 459.6° |

## How Chroma verifies a reading

The program starts with 22 samples. With the built-in data, brightness at or below 3.375% indicates an empty seat. The threshold adapts to training data. If the brightness ranges overlap, all classes compete in the nearest-neighbor vote.

Each full scan averages 10 readings. Chroma compares scaled hue and brightness with the three nearest samples. Two of three scans must confidently agree. If a second round also fails, the sorter pauses for a button press.

Training collects 15 samples per selected class. With an SD card, the Brain saves and reloads `chroma_train_v4_new.csv`.

## Flowcharts

[Edit all five pages in Excalidraw](Chroma.excalidraw) · [Full overview](images/flow/Chroma.png)

<details>
<summary>1. Startup and menu</summary>

![Startup and menu](images/flow/Chroma-1.png)

</details>

<details>
<summary>2. Calibration and training</summary>

![Calibration and training](images/flow/Chroma-2.png)

</details>

<details>
<summary>3. Automatic sorting</summary>

![Automatic sorting](images/flow/Chroma-3.png)

</details>

<details>
<summary>4. Feeding and jam recovery</summary>

![Feeding and jam recovery](images/flow/Chroma-4.png)

</details>

<details>
<summary>5. Verification and batch totals</summary>

![Verification and batch totals](images/flow/Chroma-5.png)

</details>

<details>
<summary>Early sensor experiment</summary>

This plot shows earlier measurements from the original sensor. The robot now uses the samples embedded in main.py.

![Historical KNN measurements](images/flow/chroma_knn_training.png)

</details>

## Artwork

| Leaf | Orange horizon |
| --- | --- |
| ![Leaf](images/art/01-leaf.png) | ![Orange horizon](images/art/02-orange-horizon.png) |

| Terracotta | Organic |
| --- | --- |
| ![Terracotta](images/art/03-terracotta.png) | ![Organic](images/art/04-organic.png) |

![Original Chroma horizon](images/art/chroma-horizon.png)
