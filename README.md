# UpOrElse

An alarm clock that checks whether you actually got out of bed.

At your alarm time, UpOrElse turns on your Govee lights and watches your bed through a webcam. A YOLO object detection model decides, frame by frame, whether you are lying in bed. If you are, it plays alarm sounds that escalate the longer you stay there. If you get up and climb back in, it starts again. Stay up long enough and it plays a victory sound.

This is a learning project, built to practice computer vision, model training, and working with real hardware and web APIs. It currently runs on Windows with a USB webcam; the goal is to host it on a Raspberry Pi.

## How it works

```
 you type an alarm time
          |
          v
 wait until alarm time  ------------------>  Govee lights ON (cloud API)
                                                    |
                                                    v
                          +-------------------------------------------------+
                          |  webcam frame -> YOLO11n (fine-tuned)           |
                          |        |                                        |
                          |   "Lying" detected?                             |
                          |     yes -> play alarm sounds (escalating)       |
                          |     no for a while -> play "yay" once           |
                          |  repeats every frame for 40 minutes (or q)      |
                          +-------------------------------------------------+
                                                    |
                                                    v
                                         Govee lights OFF
```

## Project structure

| Path | What it does |
| --- | --- |
| `main_runfile/LightsCamAct.py` | Entry point. Asks for the alarm time, waits, turns on the lights, runs the camera, turns the lights off. |
| `model/downloadDS.py` | Downloads the training dataset from Roboflow. |
| `model/train.py` | Fine-tunes YOLO11n on the dataset and saves the best weights. |
| `model/WebcamRun.py` | Runs the trained model on the webcam and plays the alarm sounds. |
| `helperFunctions/alarmTime.py` | Turns terminal input into a `datetime` for the alarm. |
| `helperFunctions/getlightinfo.py` | Looks up your Govee devices (SKU and device ID). |
| `helperFunctions/lights.py` | Turns Govee lights on or off. |
| `media/` | Alarm sound files. |

## Setup

### 1. Python environment

Python 3.11 is what the project was built with.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. GPU support (optional, for training)

`ultralytics` installs a CPU-only build of PyTorch. To train on an NVIDIA GPU, swap it for the CUDA build:

```powershell
pip uninstall torch torchvision torchaudio -y
```

Then install the command for your CUDA version from https://pytorch.org/get-started/locally/ and check it worked:

```powershell
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

You want a version ending in `+cuXXX` and `True`.

### 3. API keys

The keys are read from environment variables so they never get committed.

| Variable | Used for | Where to get it |
| --- | --- | --- |
| `ROBO_API_KEY` | Downloading the dataset | https://app.roboflow.com/settings/api |
| `GOVEE_KEEY` | Controlling your lights | Govee Home app: Settings > Apply for API Key ([guide](https://developer.govee.com/reference/apply-you-govee-api-key)) |

```powershell
setx ROBO_API_KEY "your_roboflow_key"
setx GOVEE_KEEY "your_govee_key"
```

Open a new terminal afterward so the variables load.

## Usage

Run everything from the project root.

**1. Download the dataset**

```powershell
python -m model.downloadDS
```

**2. Train the model**

```powershell
python -m model.train
```

Weights are saved to `runs/detect/lying_in_bed/weights/best.pt`. If you train more than once, later runs go to `lying_in_bed2`, `lying_in_bed3`, and so on; update `WEIGHTS` in `model/WebcamRun.py` to match.

**3. Check your lights are found (optional)**

```powershell
python -m helperFunctions.getlightinfo
```

**4. Run the alarm**

```powershell
python -m main_runfile.LightsCamAct
```

Enter the alarm time in 24-hour format, either `HH:MM` (the next time that clock time comes around) or `YYYY-MM-DD HH:MM`:

| You want | Type |
| --- | --- |
| 7:30 AM | `07:30` |
| 12:08 AM | `00:08` |
| 7:30 PM | `19:30` |

Press `q` in the camera window to stop early.

## Configuration

These values live at the top of `model/WebcamRun.py`:

| Setting | Meaning |
| --- | --- |
| `WEIGHTS` | Path to the trained model |
| `CAM` | Webcam index (`0` is usually a built-in camera, `1` a USB one) |
| `Confidence` | Minimum confidence (0 to 1) for a detection to count |
| `SOUND_PATHS` | Which audio files to play |

The alarm stays active for 40 minutes after the alarm time; change `timedelta(minutes=40)` in `main_runfile/LightsCamAct.py` to adjust it.

## Model

- **Base model:** [Ultralytics YOLO11n](https://docs.ultralytics.com/), the smallest YOLO11 size, chosen so it can eventually run on a Raspberry Pi.
- **Training data:** the "Lying in bed" dataset (version 4) by lying-glihm on Roboflow Universe, one class (`Lying`).
- **Training:** 50 epochs max, 640 px images, batch 16, early stopping after 10 epochs without improvement.

Accuracy drops when your camera angle or room looks different from the dataset. Adding a few hundred labeled frames from your own camera and retraining is the most effective fix.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `Torch not compiled with CUDA enabled` | Uninstall torch first, then install the CUDA build (see Setup step 2). |
| `cv2.imshow` "function is not implemented" | You have `opencv-python-headless`. Run `pip uninstall opencv-python opencv-python-headless -y`, then `pip install opencv-python`. |
| Training crashes about starting a new process | Training code must sit under `if __name__ == "__main__":` on Windows. |
| Wrong camera or none opens | Change `CAM` in `model/WebcamRun.py`. |
| Govee `401` | API key missing or wrong. Check `GOVEE_KEEY` is set in this terminal. |
| Govee `400` | Request body is malformed. Field names are case-sensitive (`requestId`, not `requestID`). |
| `ModuleNotFoundError: No module named 'model'` | Run with `python -m ...` from the project root. |

## Roadmap

- [x] Train an in-bed detector and run it on a webcam
- [x] Play escalating alarm sounds when lying in bed
- [x] Alarm time input as a `datetime`
- [x] Turn Govee lights on at alarm time
- [ ] Grok voice agent that wakes you up gently or yells at you
- [ ] Move to a Raspberry Pi
- [ ] Frontend for setting the alarm

## Credits

- Dataset: Lying in bed Dataset, Roboflow Universe, CC BY 4.0. https://universe.roboflow.com/lying-glihm/lying-in-bed
- Object detection: [Ultralytics](https://github.com/ultralytics/ultralytics)
- Lights: [Govee Developer API](https://developer.govee.com/)

## License

MIT. See [LICENSE](LICENSE).
