# Face Data Collection and Recognition

## Collect face data
```bash
cd Opencv_recognition/face-collect
python face_collect_new.py
```
- Enter player ID (e.g., `zhangtaiwen`).
- In the camera window press `c` to capture (≥3-5 photos recommended).
- Press `x` for next person, `q` to quit.
- Photos are saved to `face-collect/datas/<id>/`.

## Train the face recognition model
```bash
cd Opencv_recognition/opencv-recognition
python train_model_LBP.py
```
Model outputs to `opencv-recognition/models/trainer.yml`.

## Configure face dictionary
Edit `Opencv_recognition/opencv-recognition/face_list.txt`:
```
0 lishanshan
1 panhui
2 zhangtaiwen
```
Format: `ID name` (matches IDs used during collection/training).

## Run recognition
- Full system: `python Football_Training_System.py`
- Web mode: `python web_app.py --headless`

## Path references
All file paths are centralized in `config.py`:
- `FACE_CASCADE_PATH` face detector
- `FACE_MODEL_PATH`   model
- `FACE_LIST_PATH`    dictionary file
- `FACE_DATA_DIR`     dataset directory

