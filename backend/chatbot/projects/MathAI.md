---
title: MathAI-Prototype
tech: [Python, PyTorch, PySide6, Qt, FastAPI, Uvicorn, OpenCV, NumPy, scikit-learn]
link: https://github.com/VishalLa/MathAI-Prototype
github: https://github.com/VishalLa/MathAI-Prototype
year: 2025
---

## Overview
MathAI-Prototype is a desktop mathematical whiteboard that recognizes handwritten digits and arithmetic operators from a selected canvas region. It combines a PySide6 drawing interface, OpenCV image segmentation, and a PyTorch convolutional neural network, with a separate FastAPI endpoint for prediction requests.


## Problem it solves
Writing an expression on a computer can be slower and less natural than writing it by hand. This project explores a workflow where a user draws an expression, selects the relevant area, and asks a trained vision model to identify its symbols. It is a prototype for handwritten math input rather than a complete symbolic-math tutor or production equation solver.

## Key features
- **Interactive whiteboard:** A Qt desktop interface provides a canvas, pen and eraser tools, color and stroke-width controls, selection, undo and redo, and file operations.
- **Selected-region prediction:** The desktop application extracts a selected canvas area and passes it through the local recognition pipeline.
- **Digit and operator recognition:** The classifier maps 64×64 grayscale symbol images to 13 classes: digits `0`–`9`, addition, subtraction, and multiplication.
- **Image segmentation:** OpenCV preprocessing thresholds the canvas, detects contours, filters candidate regions, normalizes symbol crops, and orders them from left to right before classification.
- **Model training utilities:** The CNN package includes dataset loading, augmentation helpers, training and validation routines, cross-validation code, evaluation utilities, and checkpoint helpers.
- **HTTP prediction prototype:** A FastAPI service exposes a health-style root route and a `POST /predict` route that accepts an `actions` list and returns predicted symbols.
- **TCP networking experiments:** Qt TCP server and signal-management modules provide a foundation for receiving JSON messages and synchronizing drawing-related data. This networking path is present as prototype code and is distinct from the local prediction flow used by the desktop entry point.

## Frontend: desktop whiteboard
The frontend is a native desktop application built with **PySide6**, Python bindings for Qt. `main.py` creates the Qt application, selects a CUDA device when available (otherwise CPU), constructs the CNN, loads its checkpoint, and opens the TCP-server whiteboard window.

The active window is implemented in `Whiteboard/Server/TCPServer/mainwindowtcp.py`. It connects the UI controls to the scene and model. Its `predict()` method reads the selected region, prepares the canvas image, calls the recognition pipeline, and prints the sequence of predicted symbols. The canvas and interaction behavior are implemented mainly in `boardscenetcp.py`, with `zoomableview.py` providing zoom behavior and `tools.py` grouping tool actions. The generated Qt form and supporting UI resources define the visible controls.

A second UI implementation exists under `Whiteboard/GUI/`. It includes additional application-style behavior such as dirty-state prompts, menus, and JSON save/open flows, but it is separate from the `main.py` entry point. Its prediction display includes a mock-result path, so the active local inference path described above is the one wired into the desktop launcher.

## Backend and recognition pipeline

### 1. Canvas preparation and segmentation
The selected canvas region is normalized by `CNN_Model/Utils/pre_process.py`. `CNN_Model/Utils/contour.py` converts input to grayscale as needed, applies Gaussian blur and adaptive thresholding, performs morphology and edge detection, finds external contours, filters candidate boxes, and crops/pads/resizes each symbol to 64×64 pixels. Detected boxes are sorted horizontally so predictions follow the written order.

### 2. CNN classifier
`CNN_Model/Covonutional_neural_network/CNNnetwork.py` defines the PyTorch classifier. Its convolutional blocks progressively extract image features using convolutions, batch normalization, ReLU activations, pooling, and dropout. A **squeeze-and-excitation (SE) block** recalibrates feature-channel weights using global pooled information. Fully connected layers produce scores for the 13 configured classes. The module also defines focal loss, an option intended to give harder or less frequent examples more influence during training.

`required_variables.py` stores the class-to-index mapping and training settings. The mapping is essential because the model returns numeric class indices while the application needs readable symbol strings.

### 3. Training and data utilities
The `modelUttils` package provides dataset loading, noise/augmentation helpers, model checkpoint loading and saving, basic train/test functions, and a `ModelPipeline` for training and k-fold validation. The notebooks under `CNN_Model/` record exploratory model and dataset work. The checked-in checkpoint is `CNN_Model/model_parameters_for_CNN.pth`.

### 4. Inference
`CNN_Model/Utils/pred.py` switches the model to evaluation mode, moves it and each input tensor to the available device, and uses `torch.no_grad()` during prediction. It maps the winning class back to a symbol. `predict_characters()` composes segmentation and per-crop classification into an ordered list of symbols.

### 5. HTTP API
`app.py` defines a **FastAPI** application with a `PredictionRequest` Pydantic model. `POST /predict` checks for an empty action list, converts the provided actions to a canvas image, runs the same preprocessing/recognition functions, and returns JSON with the prediction. **Uvicorn** runs the service when `app.py` is launched directly. This is an alternate integration surface; the desktop app invokes the model locally rather than making an HTTP call to this endpoint.

### 6. TCP communication modules
`Whiteboard/Server/tcpServerNet.py` implements a Qt `QTcpServer` that accepts a socket, reads incoming bytes, attempts to decode JSON, and emits data through shared Qt signals defined in `netManage.py`. The TCP server listens on port 8080 using a local address helper. These modules indicate an attempt at networked whiteboard communication; the repository's primary launcher and prediction flow do not establish a complete collaborative client/server product.

## Technology choices and how they are used
- **Python:** Connects the GUI, image-processing pipeline, model training code, API, and networking experiments.
- **PySide6 / Qt:** Builds the native whiteboard, graphics scene, controls, dialogs, and TCP socket/server components.
- **PyTorch / TorchVision:** Defines, trains, loads, and runs the CNN. CUDA is selected when available, with CPU fallback in the desktop launcher.
- **OpenCV:** Converts and filters canvas images, detects symbol contours, and prepares image crops for classification.
- **NumPy:** Represents and transforms the canvas and symbol image arrays passed between Qt, OpenCV, and PyTorch.
- **FastAPI / Pydantic / Uvicorn:** Defines and runs the JSON prediction API, including request validation.
- **scikit-learn:** Included among the project dependencies and supports machine-learning utilities used in the experimentation environment; the core neural-network implementation and training loop are built with PyTorch.

## Challenges and what I learned
- Handwriting recognition needs more than a classifier: reliable thresholding, contour filtering, padding, normalization, and reading order all affect the final result.
- The same symbol can have very different strokes and proportions, so dataset quality and augmentation matter alongside network architecture.
- Integrating a model into a desktop interface requires coordinating Qt event handling, image formats, tensor shapes, and CPU/GPU placement.
- A separate HTTP interface can make a model reusable by other clients, but it also needs portable checkpoint configuration and request-to-canvas encoding that agree with the actual inference pipeline.
- The codebase contains multiple UI implementations and partially wired networking/API paths. Tracing the launcher to the active window helped distinguish working local inference from experimental modules.

## Current implementation notes
- The repository's README contains only a project heading, so this page documents the implementation by following the source modules.
- Some checkpoint and import configuration uses machine-specific paths, including Windows paths. Those need to be replaced with repository-relative or environment-configured paths for portable setup.
- The HTTP endpoint and local desktop path exist as separate ways to invoke inference; the API should be configured and exercised independently before presenting it as a deployed service.
- Expression evaluation helpers exist in `CNN_Model/Utils/Evaluate_expression.py`, but symbol recognition is the central documented workflow. The helper includes Python `eval()` and should not be treated as a safe expression evaluator for untrusted input.
