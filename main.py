import os
import tkinter as tk
from tkinterdnd2 import DND_FILES, TkinterDnD
import supervision as sv
from inference import get_model
from PIL import Image
from music21 import stream, note
from music21 import environment
import subprocess

# Finds my MuseScore location
us = environment.UserSettings()
us['musicxmlPath'] = '/Applications/MuseScore 4.app/Contents/MacOS/mscore'

# Get my personal trained Roboflow Model
model = get_model(model_id="acc-project/6", api_key="NAwT4uGnQRpX3TYEKzZt")

# Just to see what the program/model sees, puts bounding boxes on image and prints it
# bounding_box_annotator = sv.BoxAnnotator()
# label_annotator = sv.LabelAnnotator()

# annotated_image = bounding_box_annotator.annotate(scene=image, detections=detections)
# annotated_image = label_annotator.annotate(scene=annotated_image, detections=detections)

# sv.plot_image(annotated_image)

# Matches the detected note durations to a map that Musescore understands
duration_map = {
    "Whole note": 4.0,
    "Half note": 2.0,
    "Quarter note": 1.0,
    "Eighth note": 0.5,
    "Sixteenth note": 0.25
}


def convert_image(file_path):
    image = Image.open(file_path)

    # Run inference. Infer returns a list of results. Results is xywh values and classes
    results = model.infer(image)[0]
    print(results)
    # Parse detections, takes results and makes them "Detection objects", just formatted nicer with only needed info
    detections = sv.Detections.from_inference(results)
    #is a multidimensional array for the xy coords of each note
    print(detections)
    # Just to see what the program/model sees, puts bounding boxes on image and prints it
    bounding_box_annotator = sv.BoxAnnotator()
    label_annotator = sv.LabelAnnotator()

    annotated_image = bounding_box_annotator.annotate(scene=image, detections=detections)
    annotated_image = label_annotator.annotate(scene=annotated_image, detections=detections)

    sv.plot_image(annotated_image)

    # From detected objects, takes the name of the object
    note_durations = [name.strip() for name in detections.data['class_name']]

    s = stream.Stream()
    #right now defaults to mid C, started training for pitch detection but not completed
    default_pitch = "C4"

    for dur in note_durations:
        if dur in duration_map:
            n = note.Note(default_pitch, quarterLength=duration_map[dur])
            s.append(n)

    out_file = "music_sheet_output.musicxml"
    s.write("musicxml", fp=out_file)
    subprocess.run(["open", out_file])
    status_label.config(text="MuseScore will open your music file.")



def on_drop(event):
    file_path = event.data.strip('{}')
    if os.path.isfile(file_path):
        status_label.config(text="🔄 Processing...")
        root.update()
        convert_image(file_path)


# UI
root = TkinterDnD.Tk()
root.title("Handwritten Music to Printed Music")
root.geometry("400x250")
root.configure(bg="dark goldenrod")

drop_label = tk.Label(root, text="Drop your image of handwritten music here", width=40, height=10, bg="light goldenrod",
                      relief="groove")
drop_label.pack(pady=20)
drop_label.drop_target_register(DND_FILES)
drop_label.dnd_bind('<<Drop>>', on_drop)

status_label = tk.Label(root, text="", fg="green", bg="white")
status_label.pack()

root.mainloop()
