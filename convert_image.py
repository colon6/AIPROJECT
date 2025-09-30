def convert_image(file_path):
    image = Image.open(file_path)

    # Step 3: Run inference. Infer returns a list of results
    results = model.infer(image)[0]

    # Step 4: Parse detections, takes results and makes them "Detection objects"
    detections = sv.Detections.from_inference(results)

    # Step 5: From detected objects, takes the name of the object
    note_durations = [name.strip() for name in detections.data['class_name']]

    s = stream.Stream()
    default_pitch = "C4"

    for dur in note_durations:
        if dur in duration_map:
            n = note.Note(default_pitch, quarterLength=duration_map[dur])
            s.append(n)

    out_file = "music_sheet_output.musicxml"
    s.write("musicxml", fp=out_file)
    subprocess.run(["open", out_file])
    status_label.config(text="MuseScore will open your music file.")
