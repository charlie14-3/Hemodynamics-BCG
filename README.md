# Hemodynamics-BCG
# Hemodynamics Boundary Condition Generator (BCG)

A desktop-based scientific computing application designed for the Biomechanics Research Lab (SBME, IIT-BHU) to digitize clinical waveforms, process raw physiological time-series signals, and automate boundary condition formulation for cardiovascular CFD simulations.

## Project Overview
Setting up transient cardiovascular simulations requires precise inlet and outlet boundary profiles. This software provides an end-to-end interface to load static images of clinical charts, extract coordinate geometries manually, filter raw experimental data (ECG/NIBP), and mathematically compute Fourier series expansions to export native, ready-to-compile User-Defined Functions (UDFs) in C.

## Core Features
* **Interactive Graph Digitization:** Tkinter-based interactive canvas allowing users to map pixel dimensions to real-world physical values ($x$-axis time, $y$-axis pressure/velocity).
* **Signal Processing Pipeline:** Built-in tools to load raw CSV/TXT records. Features an ECG processing engine utilizing SciPy `find_peaks` to synthesize physiological arterial pressure waves, and an NIBP denoising system.
* **Digital Filtering:** Implements 4th-order Butterworth low-pass and IIR Notch filters to eliminate high-frequency noise and 50Hz powerline interference.
* **Automated UDF Generation:** Computes $N$-harmonic Fourier series coefficients via numerical integration (`scipy.integrate.quad`) and auto-generates structurally valid Fluent-compatible `.c` source code.

## Tech Stack
* **Language:** Python, C
* **GUI Framework:** Tkinter
* **Libraries:** SciPy, NumPy, Pandas, OpenCV (`cv2`), Matplotlib
