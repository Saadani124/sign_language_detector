# Project Roadmap & Future Enhancements

This document outlines planned features, known edge cases, and architectural improvements to elevate the Sign Language Subtitles project from a static gesture recognizer to a robust, dynamic translation tool.

---

## 1. Bugs & Edge Cases to Fix

- [ ] **Add a "Neutral / Resting" Class**: Currently, the neural network *must* predict one of the trained gestures whenever a hand is on screen. If you are just scratching your nose, it might accidentally trigger a word. Training a `neutral` gesture class will act as a baseline filter for non-sign movements.
- [ ] **Implement 3D Distance Normalization**: The model currently normalizes hand *position* by subtracting the wrist coordinates, but it doesn't normalize *scale*. Moving closer to or further from the camera changes the raw distance values. Dividing all coordinates by the distance between the wrist and the middle finger will make the model perfectly distance-invariant.
- [ ] **Cross-Platform Text-to-Speech**: The TTS engine uses `win32com`, which locks the project to Windows. Migrating to `pyttsx3` or `gTTS` will make the application compatible with macOS and Linux.

---

## 2. AI & Model Improvements

- [ ] **Support for Dynamic/Moving Signs**: The current model evaluates a single static frame at a time. However, true sign language heavily relies on motion (e.g., a swiping motion vs. a static hold). 
  - *Implementation:* Transition the neural network from standard `Dense` layers to an `LSTM` (Long Short-Term Memory) or a 1D-CNN that takes a sequence of the last 15-30 frames as a single input.
- [ ] **Explicit Two-Handed Gestures**: Right now, the system predicts each hand individually and averages the confidence. We should update the feature extraction to explicitly handle 42 landmarks (21 per hand) to distinguish between one-handed and two-handed signs.
- [ ] **NLP Grammar Correction**: Sign language grammar often differs from spoken language (e.g., missing articles like "the" or "a"). We can pipe the accumulated sentence through a lightweight local NLP model to correct the grammar and flow before TTS reads it aloud.

---

## 3. Application & UI Features

- [ ] **Multi-Threading for Performance**: Currently, camera reading, MediaPipe tracking, and UI rendering happen sequentially on the main loop. Moving the camera read and prediction steps to background threads will significantly boost the FPS and make the UI perfectly smooth.
- [ ] **Modern Graphical Interface**: Upgrade from the basic OpenCV `imshow` window to a modern GUI using `PyQt6` or `Tkinter`. This would allow for:
  - Dropdown menus to select different cameras.
  - Toggles to mute/unmute the TTS voice.
  - A visual gallery of trained gestures.
- [ ] **"Save & Export" Subtitles**: Add a feature to save the generated sentences into a standard `.srt` or `.txt` file, complete with timestamps, making it an actual offline subtitle generator for pre-recorded videos.
