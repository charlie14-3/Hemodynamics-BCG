import os
import tkinter as tk
from tkinter import filedialog, simpledialog
from tkinter import messagebox
from tkinter import ttk
from PIL import Image, ImageTk
import csv
import cv2
import matplotlib
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.widgets import RectangleSelector, Slider
from matplotlib.patches import Rectangle
import numpy as np
from scipy.integrate import quad
from scipy.special import jv
import numpy as np
import pandas as pd
from scipy.signal import find_peaks, savgol_filter
from scipy.signal import iirnotch, filtfilt
from scipy.signal import butter, filtfilt

class SplashScreen(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Welcome to Boundary Condition Generator")
        self.geometry("750x550")  # Adjust size as needed
        self.configure(background="white")

        # Heading label
        heading_label = tk.Label(self, text="Boundary Condition Generator", font=("Times New Roman", 25, "bold"))
        heading_label.pack(pady=(50, 0))
        script_dir = os.path.dirname(__file__)

        graph_logo=os.path.join(script_dir, "Images", "GraphLogo_cropped.png")

        # Main logo centered on the splash screen
        self.logo_image = tk.PhotoImage(file=graph_logo)
        logo_label = tk.Label(self, image=self.logo_image, bg="white")
        logo_label.pack(expand=True)

         # Frame for images at the bottom right
        image_frame = tk.Frame(self, bg='white')
        image_frame.pack(side=tk.BOTTOM, padx=(10, 0), pady=10, anchor=tk.E)

        

        # Load and display the logo
        logo_path = os.path.join(script_dir, "Images", "labLogo.png")
        try:
            logo = tk.PhotoImage(file=logo_path)
            self.logo_label = tk.Label(image_frame, image=logo, bg='white')
            self.logo_label.image = logo  # Keep a reference to avoid garbage collection
            self.logo_label.pack(side=tk.RIGHT, padx=10)  # Adjust side if necessary
        except tk.TclError:
            messagebox.showerror("Error", "Image file not found.")

        # Button to proceed to main application window
        get_started_button = ttk.Button(self, text="Get Started!", command=self.close_splash)
        get_started_button.pack(side=tk.BOTTOM, padx=10, pady=(0, 10))  # Adjust pady to position button appropriately


    def close_splash(self):
        self.destroy()
        self.master.show_main_window()
        

class PointExtractor(tk.Tk):
    matplotlib.use('TkAgg')  # Use Tkinter backend for Matplotlib
    R = 0.01
    rho = 1060
    mu = 0.00345

    def __init__(self):
        super().__init__()
       # Initialize self.t
        self.reconstructed_signal = None  # Initialize self.reconstructed_signal
        self.title("Boundary Condition Generator")  # Set the window title
        
        # Create splash screen instance
        self.splash_screen = SplashScreen(self)
        self.splash_screen.grab_set()  # Prevent interactions with main window until splash screen is closed
        
        # Initialize UI components of main window but keep it hidden
        self.initialize_ui()
        self.withdraw()  # Hide the main window initially

    def show_main_window(self):
        # Show and initialize main window
        self.deiconify()  # Show the main window
        # self.initialize_ui()  # Initialize the UI

    def initialize_ui(self):

        # Heading Label
        
        label=tk.Label(self, text="Biomechanics Research Lab, SBME, IIT-BHU, Varanasi")
        label.pack(side=tk.BOTTOM, padx=(10,0), pady=10, anchor=tk.E)

        # Left side - Canvas and Figure
        self.canvas = tk.Canvas(self, cursor="cross")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.figure = Figure(figsize=(5, 5), dpi=100)
        self.plot_canvas = FigureCanvasTkAgg(self.figure, self)
        self.plot_canvas.get_tk_widget().pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Right side - Buttons
        button_frame = tk.Frame(self)
        button_frame.pack(side=tk.RIGHT, padx=10, pady=10, fill=tk.Y)

        self.plot_button = tk.Button(button_frame, text="Plot Extracted Data", command=self.plot_data)
        self.plot_button.pack(side=tk.TOP, padx=10, pady=10, fill=tk.X)

        self.compute_fourier_button = tk.Button(button_frame, text="Compute Fourier", command=self.compute_fourier)
        self.compute_fourier_button.pack(side=tk.TOP, padx=10, pady=10, fill=tk.X)

        self.plot_velocity_button = tk.Button(button_frame, text="Compute Velocity Profile", command=self.open_parameters_window)
        self.plot_velocity_button.pack(side=tk.TOP, padx=10, pady=10, fill=tk.X)

        # Menu Bar
        menubar = tk.Menu(self)
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="Open Image", command=self.load_image)
        filemenu.add_command(label="Open CSV", command=self.load_csv)
        filemenu.add_command(label="Open TEXT", command=self.open_txt_file)
        filemenu.add_command(label="Upload .OUT File", command=self.upload_out_file)
        filemenu.add_command(label="Upload ECG data", command=self.upload_and_process_ecg)
        filemenu.add_command(label="Upload NIBP data", command=self.upload_nibp_data)
        filemenu.add_command(label="Save Extracted Points", command=self.save_csv)
        # filemenu.add_command(label="Save Pressure UDF", command=self.save_modified_udf)
        # filemenu.add_command(label="Save Velocity UDF", command=self.save_velocity_udf)
        filemenu.add_command(label="Save Reconstructed Signal", command=self.save_reconstructed_signal_command)
        filemenu.add_command(label="Save .OUT file as CSV", command=self.save_csv)  # Corrected command
        menubar.add_cascade(label="File", menu=filemenu)
        self.config(menu=menubar)

        plotmenu = tk.Menu(menubar, tearoff=0)
        plotmenu.add_command(label="Plot Extracted Data", command=self.plot_data)

        menubar.add_cascade(label="Plot", menu=plotmenu)

        computemenu = tk.Menu(menubar, tearoff=0)
        computemenu.add_command(label="Compute Fourier", command=self.compute_fourier)
        computemenu.add_command(label="Compute Velocity Profile", command=self.compute_and_plot_velocity_profile)

        menubar.add_cascade(label="Compute", menu=computemenu)

        formmenu = tk.Menu(menubar, tearoff=0)
        formmenu.add_command(label="Formulate Pressure UDF (.c)", command=self.save_modified_udf)
        formmenu.add_command(label="Formulate Pressure UDF (.txt)", command=self.save_Pudf_txt)
        formmenu.add_command(label="Formulate Velocity UDF (.c)", command=self.save_velocity_udf)
        formmenu.add_command(label="Formulate Velocity UDF (.txt)", command=self.save_Vudf_txt)

        menubar.add_cascade(label="Formulate", menu=formmenu)

        self.config(menu=menubar)


        # Frame for images at the bottom right
        image_frame = tk.Frame(self, bg='#F0F0F0')
        image_frame.pack(side=tk.BOTTOM, padx=(10, 0), pady=10, anchor=tk.E)

        script_dir = os.path.dirname(__file__)

        # Load and display the logo
        logo_path1 = os.path.join(script_dir, "Images", "Official_Logo_of_IIT(BHU),Varanasi,India,2013.png")
        try:
            logo = tk.PhotoImage(file=logo_path1)
            self.logo_label = tk.Label(image_frame, image=logo, bg='#F0F0F0')
            self.logo_label.image = logo  # Keep a reference to avoid garbage collection
            self.logo_label.pack(side=tk.RIGHT, padx=10)  # Adjust side if necessary
        except tk.TclError:
            messagebox.showerror("Error", "Image file not found.")

        # Bindings
        self.canvas.bind("<Button-1>", self.add_point)

    def close_app(self):
        self.destroy()

    def load_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff *.gif")]
        )
        if file_path:
            self.image = cv2.imread(file_path)
            self.display_image()
            self.get_axis_ranges()

    def load_csv(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if file_path:
            with open(file_path, 'r') as csvfile:
                csv_reader = csv.reader(csvfile)
                next(csv_reader)  # Skip header if present
                self.scaled_points = [float(row[0]) for row in csv_reader]
            self.plot_data()  # Plot the loaded CSV data immediately

    def display_image(self):
        if self.image is not None:
            self.points = []
            self.scaled_points = []
            self.canvas.delete("all")
            image_rgb = cv2.cvtColor(self.image, cv2.COLOR_BGR2RGB)
            self.photo_image = ImageTk.PhotoImage(image=Image.fromarray(image_rgb))
            self.canvas.create_image(0, 0, anchor=tk.NW, image=self.photo_image)
            self.canvas.config(scrollregion=self.canvas.bbox(tk.ALL))

            # Adjust canvas size based on image dimensions
            self.canvas.config(width=self.photo_image.width(), height=self.photo_image.height())
            # Add the close button
            if not hasattr(self, 'close_button'):
                self.close_button = tk.Button(self, text="X", command=self.remove_image)
                self.close_button.place(x=self.photo_image.width() - 20, y=10)  # Position the button at the top-right corner
            else:
                self.close_button.place(x=self.photo_image.width() - 20, y=10)
    def remove_image(self):
        self.canvas.delete("all")
        if hasattr(self, 'close_button'):
            self.close_button.place_forget()
        self.image = None

    def add_point(self, event):
        if self.image is not None:
            x, y = event.x, event.y
            self.points.append((x, y))
            self.canvas.create_oval(x-3, y-3, x+3, y+3, fill='red', outline='red')
            self.scale_points()

    def get_axis_ranges(self):
        self.x_start = float(simpledialog.askstring("Input", "Enter X-axis start value:", parent=self))
        self.x_end = float(simpledialog.askstring("Input", "Enter X-axis end value:", parent=self))
        self.y_start = float(simpledialog.askstring("Input", "Enter Y-axis start value:", parent=self))
        self.y_end = float(simpledialog.askstring("Input", "Enter Y-axis end value:", parent=self))

    def scale_points(self):
        if not self.points:
            return
        
        img_height, img_width, _ = self.image.shape
        
        x_scale = (self.x_end - self.x_start) / img_width
        y_scale = (self.y_end - self.y_start) / img_height
        
        self.scaled_points = [
            (self.x_start + x * x_scale, self.y_end - y * y_scale) for x, y in self.points
        ]

    def save_csv(self):
        if self.scaled_points:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            if file_path:
                with open(file_path, 'w', newline='') as csvfile:
                    csv_writer = csv.writer(csvfile)
                    csv_writer.writerow(['X', 'Y'])  # Header
                    csv_writer.writerows(self.scaled_points)
                print(f"Extracted data points saved to '{file_path}'")

    def plot_data(self):
        if self.scaled_points:
            self.figure.clear()
            self.x_vals, self.y_vals = zip(*self.scaled_points)
            ax = self.figure.add_subplot(111)
            ax.plot(self.x_vals, self.y_vals, 'ro-', label='Extracted Data Points')
            ax.set_xlabel('X')
            ax.set_ylabel('Y')
            ax.set_title('Extracted Data Points from Graph')
            ax.legend()
            ax.grid(True)
            self.plot_canvas.draw()
            
    def fourier_series_coefficients(self, x, N, T0):
        omega_0 = 7.5701 # Fundamental frequency
        T0=2*np.pi/omega_0

        # Compute A0
        a0 = (2 / T0) * quad(lambda t: x(t), 0, T0)[0]

        # Compute An and Bn
        An = np.zeros(N)
        Bn = np.zeros(N)

        for n in range(1, N + 1):
            An[n - 1] = (2 / T0) * quad(lambda t: x(t) * np.cos(n * omega_0 * t), 0, T0)[0]
            Bn[n - 1] = (2 / T0) * quad(lambda t: x(t) * np.sin(n * omega_0 * t), 0, T0)[0]

        return a0, An, Bn
    
    def compute_fourier(self):
        if hasattr(self, 'y_vals') and hasattr(self, 'x_vals'):
            omega_0 = 7.5701  # Fundamental frequency
            T0 = 2 * np.pi / omega_0
            N = int(simpledialog.askstring("Input", "Enter number of harmonics:", parent=self))
            self.t = np.linspace(min(self.x_vals), max(self.x_vals), len(self.y_vals) * 10)
            x_func = lambda t: np.interp(t, self.x_vals, self.y_vals)
            a0, An, Bn = self.fourier_series_coefficients(x_func, N, T0)
            self.a0, self.An, self.Bn, self.T0 = a0, An, Bn, T0
            self.reconstructed_signal = self.reconstruct_signal(self.t, self.a0, self.An, self.Bn, self.T0)
            print("Fourier constant term (A0):", a0)
            print("Cosine coefficients (An):", An)
            print("Sine coefficients (Bn):", Bn)
            self.plot_reconstructed_signal()
            self.modified_function()



    def reconstruct_signal(self, t, a0, An, Bn, T0):
        
        omega_0 = 7.5701 # Fundamental frequency
        T0=2*np.pi/omega_0
        reconstructed_signal = np.full_like(t, a0 / 2)

        for n in range(1, len(An) + 1):
            reconstructed_signal += An[n - 1] * np.cos(n * omega_0 * t) + Bn[n - 1] * np.sin(n * omega_0 * t)

        return reconstructed_signal

    def plot_reconstructed_signal(self):
        if hasattr(self, 'a0') and hasattr(self, 'An') and hasattr(self, 'Bn') and hasattr(self, 'T0'):
            t = np.linspace(min(self.x_vals), max(self.x_vals), len(self.y_vals) * 10)
            self.reconstructed_signal = self.reconstruct_signal(t, self.a0, self.An, self.Bn, self.T0)
            
            self.figure.clear()
            ax = self.figure.add_subplot(111)
            ax.plot(self.x_vals, self.y_vals, 'ro-', label='Original Data')
            ax.plot(t, self.reconstructed_signal, 'b-', label='Reconstructed Signal')
            ax.set_xlabel('X')
            ax.set_ylabel('Y')
            ax.set_title('Original and Reconstructed Signal')
            ax.legend()
            ax.grid(True)
            self.plot_canvas.draw()

    def save_modified_udf(self):
        udf_template = """
#include "udf.h"

DEFINE_PROFILE(outlet_x_pressure,th,i)
{
        float x[ND_ND]; 
        float z, y, r,w=7.5701;
        face_t f; 
        r = 0.01; 
        begin_f_loop(f,th)
        {
            double t = CURRENT_TIME; 
            F_CENTROID(x,f,th);
            y = x[1];   
            z = x[2]; 
              
            F_PROFILE(f,th,i) =1.2525*(<FOURIER_SERIES>);
       }
       end_f_loop(f,th)
}
"""
        # Prepare the replacement strings
        a0_str = f"{self.a0:.16e}"
        An_str = ' + '.join([f"{self.An[n-1]:.16e}*cos({n}*t*w)" for n in range(1, len(self.An)+1)])
        Bn_str = ' + '.join([f"{self.Bn[n-1]:.16e}*sin({n}*t*w)" for n in range(1, len(self.Bn)+1)])

        # Create the full Fourier series string
        fourier_series_str = f"{a0_str} + {An_str} + {Bn_str}"

        # Replace the placeholder in the UDF template
        modified_udf_content = udf_template.replace("<FOURIER_SERIES>", fourier_series_str)

        # Save the modified UDF file
        # Ask user for the file path to save
        output_file_path = filedialog.asksaveasfilename(
            defaultextension=".c",  # Default extension if none provided by the user
            filetypes=[
                ("C files", "*.c"),
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )
        if output_file_path:
            with open(output_file_path, 'w') as f:
                f.write(modified_udf_content)
            print(f"Modified UDF file saved to '{output_file_path}'")
    
    def save_velocity_udf(self):
        udf_template = """
#include "udf.h"

DEFINE_PROFILE(inlet_x_velocity,th,i)
{
        float x[ND_ND]; 
        float z, y, r,w=7.5701;
        face_t f; 
        r = 0.01; 
        begin_f_loop(f,th)
        {
            double t = CURRENT_TIME; 
            F_CENTROID(x,f,th);
            y = x[1];   
            z = x[2]; 
              
            F_PROFILE(f,th,i) =1.2525*((<FOURIER_SERIES>)*(1-(z*z+y*y)/(r*r)));
       }
       end_f_loop(f,th)
}
"""
        # Prepare the replacement strings
        a0_str = f"{self.a0:.16e}"
        An_str = ' + '.join([f"{self.An[n-1]:.16e}*cos({n}*t*w)" for n in range(1, len(self.An)+1)])
        Bn_str = ' + '.join([f"{self.Bn[n-1]:.16e}*sin({n}*t*w)" for n in range(1, len(self.Bn)+1)])

        # Create the full Fourier series string
        fourier_series_str = f"{a0_str} + {An_str} + {Bn_str}"

        # Replace the placeholder in the UDF template
        modified_udf_content = udf_template.replace("<FOURIER_SERIES>", fourier_series_str)

        # Save the modified UDF file
        output_file_path = filedialog.asksaveasfilename(
            defaultextension=".c",  # Default extension if none provided by the user
            filetypes=[
                ("C files", "*.c"),
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ]
        )
        if output_file_path:
            with open(output_file_path, 'w') as f:
                f.write(modified_udf_content)
            print(f"Modified UDF file saved to '{output_file_path}'")


    # def womersley_velocity_profile(self, pressure_gradient, alpha, R, omega, rho, time):
    #     transformed_velocity = np.zeros((len(time), 100))  # Adjusted for the length of time
    #     r = np.linspace(0, R, 100)  # radial positions
    #     for i, dp in enumerate(pressure_gradient):
    #         for j, r_val in enumerate(r):
    #             term1 = (1 - (jv(0, (1j)**(3/2) * alpha * r_val / R) / jv(0, (1j)**(3/2) * alpha)))
    #             term2 = dp / (1j * omega * rho)
    #             transformed_velocity[i, j] = np.real(term2 * term1 * np.exp(1j * omega * time[i]))
    #     return np.mean(transformed_velocity, axis=1)  # Return mean velocity profile over radial points
    
        
    
    
    def compute_and_plot_velocity_profile(self):

        
        if not hasattr(self, 'reconstructed_signal'):
            print("No reconstructed signal available.")
            return

        time = np.linspace(0, 1, len(self.reconstructed_signal))  # Assuming time array from 0 to 1
        pressure_gradient = np.gradient(self.reconstructed_signal, time)
        
        if np.all(pressure_gradient == 0):
            print("Pressure gradient is zero everywhere.")
            return

        omega = 7.5701
        alpha = self.R * np.sqrt(omega * self.rho / self.mu)
        print(self.rho, self.mu, self.R)

        laminar_profile = (self.laminar_velocity_profile(pressure_gradient, self.R, self.mu, time))
        
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        # Plotting velocity vs time for the averaged velocity profile
        ax.plot(time, laminar_profile, label='Womersley Velocity Profile')

        ax.set_xlabel('Time')
        ax.set_ylabel('Velocity')
        ax.set_title('Velocity Profile vs Time')
        ax.legend()
        ax.grid(True)
        self.plot_canvas.draw()
        
        # Redraw canvas
        self.plot_canvas.draw()
        
    
    def open_parameters_window(self):
        parameters_window = tk.Toplevel(self)
        parameters_window.title("Input Parameters")
        parameters_window.geometry("300x250")
        
        # Labels and Entry for R, rho, mu
        tk.Label(parameters_window, text="Radius (R):").pack(pady=5)
        entry_R = tk.Entry(parameters_window)
        entry_R.insert(0, str(self.R))  # Display default value for R
        entry_R.pack(pady=5)
        
        tk.Label(parameters_window, text="Density (rho):").pack(pady=5)
        entry_rho = tk.Entry(parameters_window)
        entry_rho.insert(0, str(self.rho))  # Display default value for rho
        entry_rho.pack(pady=5)
        
        tk.Label(parameters_window, text="Viscosity (mu):").pack(pady=5)
        entry_mu = tk.Entry(parameters_window)
        entry_mu.insert(0, str(self.mu))  # Display default value for mu
        entry_mu.pack(pady=5)
        
        # Button to save parameters
        save_button = ttk.Button(parameters_window, text="Save", command=lambda: self.save_parameters(parameters_window, entry_R, entry_rho, entry_mu))
        save_button.pack(pady=10)
    
    def save_parameters(self, parameters_window, entry_R, entry_rho, entry_mu):
        try:
            self.R = float(entry_R.get())
            self.rho = float(entry_rho.get())
            self.mu = float(entry_mu.get())
            parameters_window.destroy()
            messagebox.showinfo("Success", "Parameters updated successfully!")
            # After updating parameters, compute and plot the Womersley velocity profile
            self.compute_and_plot_velocity_profile()
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values.")
        time = np.linspace(0, 1, len(self.reconstructed_signal))  # Assuming time array from 0 to 1
        pressure_gradient = np.gradient(self.reconstructed_signal, time)
        laminar_profile = (self.laminar_velocity_profile(pressure_gradient, self.R, self.mu, time))
        # Save the velocity profile data to CSV
        self.compute_and_plot_velocity_profile()
        self.save_velocity_profile_to_csv(time, laminar_profile)
    
    def laminar_velocity_profile(self, pressure_gradient, R, mu, time):
        rp = 1000  # 1000 radial points
        velocity_profile = np.zeros((len(time), rp))
        r = np.linspace(0, R, rp)

        # Smooth the pressure gradient
        smoothed_pressure_gradient = savgol_filter(pressure_gradient, window_length=51, polyorder=3)

        # Add a constant offset to prevent negative values
        offset = np.abs(np.min(smoothed_pressure_gradient))
        adjusted_pressure_gradient = smoothed_pressure_gradient + offset

        for i, dp in enumerate(adjusted_pressure_gradient):
            for j, r_val in enumerate(r):
                velocity_profile[i, j] = (dp / (4 * mu)) * (R**2 - r_val**2)

        return np.mean(velocity_profile, axis=1)
    
    def save_velocity_profile_to_csv(self, time, velocity_profile):
        # Prompt the user to choose a save location
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if file_path:
            with open(file_path, 'w', newline='') as csvfile:
                csvwriter = csv.writer(csvfile)
                csvwriter.writerow(['Time', 'Velocity'])
                for t, v in zip(time, velocity_profile):
                    csvwriter.writerow([t, v])
            messagebox.showinfo("Success", f"Velocity profile saved to '{file_path}'.")
        else:
            print("Info", "Save operation cancelled.")



    def modified_function(self):
        udf_template = """
            F_PROFILE(f,th,i) =1.2525*(<FOURIER_SERIES>);

    """
        # Prepare the replacement strings
        a0_str = f"{self.a0:.16e}"
        An_str = ' + '.join([f"{self.An[n-1]:.16e}*cos({n}*t*w)" for n in range(1, len(self.An)+1)])
        Bn_str = ' + '.join([f"{self.Bn[n-1]:.16e}*sin({n}*t*w)" for n in range(1, len(self.Bn)+1)])

        # Create the full Fourier series string
        fourier_series_str = f"{a0_str} + {An_str} + {Bn_str}"

        # Replace the placeholder in the UDF template
        modified_udf_content = udf_template.replace("<FOURIER_SERIES>", fourier_series_str)

        # Create a new top-level window
        progress_window = tk.Toplevel()
        progress_window.title("Function")

        # Create a Text widget and a Scrollbar
        text_widget = tk.Text(progress_window, wrap=tk.WORD, font=('Calibri', 10))
        scrollbar = tk.Scrollbar(progress_window, command=text_widget.yview)
        text_widget.config(yscrollcommand=scrollbar.set)

        # Insert the UDF content into the Text widget
        text_widget.insert(tk.END, modified_udf_content)
        text_widget.config(state=tk.DISABLED)

        # Pack the Text widget and Scrollbar
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Set a minimum size for the window
        progress_window.minsize(500, 300)


    def save_reconstructed_signal_command(self):
        if self.t is not None and hasattr(self, 'reconstructed_signal'):
            file_path = filedialog.asksaveasfilename(
                filetypes=[
                    ("Text files", "*.txt"),
                    ("CSV files", "*.csv"),
                    ("All files", "*.*")
                ],
                defaultextension=".txt"  # Default extension if no option is chosen
            )
            
            if file_path:
                if file_path.endswith('.txt'):
                    delimiter = '\t'  # Use tab as delimiter for text file
                    with open(file_path, mode='w', newline='') as file:
                        writer = csv.writer(file, delimiter=delimiter)
                        writer.writerow(["inletvelocity 2", str(len(self.t)), "1"])  # Writing first line
                        writer.writerow(["time", "vel"])  # Writing second line
                        for time, signal in zip(self.t, self.reconstructed_signal):
                            writer.writerow([f"{time:.9f}", f"{signal:.9f}"])
                elif file_path.endswith('.csv'):
                    with open(file_path, mode='w', newline='') as file:
                        writer = csv.writer(file)
                        writer.writerow(["Time", "Reconstructed Signal"])
                        for time, signal in zip(self.t, self.reconstructed_signal):
                            writer.writerow([time, signal])
                print(f"Reconstructed signal saved to {file_path}")
        else:
            messagebox.showwarning("Error", "Reconstructed signal not available. Compute Fourier first.")

    def save_Vudf_txt(self):
        if self.t is not None and hasattr(self, 'reconstructed_signal'):
            file_path = filedialog.asksaveasfilename(
                filetypes=[
                    ("Text files", "*.txt"),
                    ("All files", "*.*")
                ],
                defaultextension=".txt"  # Default extension if no option is chosen
            )
            if file_path:
                if file_path.endswith('.txt'):
                    delimiter = '\t'  # Use tab as delimiter for text file
                    with open(file_path, mode='w', newline='') as file:
                        writer = csv.writer(file, delimiter=delimiter)
                        writer.writerow(["inletvelocity 2", str(len(self.t)), "1"])  # Writing first line
                        writer.writerow(["time", "vel"])  # Writing second line
                        for time, signal in zip(self.t, self.reconstructed_signal):
                            writer.writerow([f"{time:.9f}", f"{signal:.9f}"])
            else:
                messagebox.showwarning("Error", "Reconstructed signal not available. Compute Fourier first.")

    def save_Pudf_txt(self):
        if self.t is not None and hasattr(self, 'reconstructed_signal'):
            file_path = filedialog.asksaveasfilename(
                filetypes=[
                    ("Text files", "*.txt"),
                    ("All files", "*.*")
                ],
                defaultextension=".txt"  # Default extension if no option is chosen
            )
            if file_path:
                if file_path.endswith('.txt'):
                    delimiter = '\t'  # Use tab as delimiter for text file
                    with open(file_path, mode='w', newline='') as file:
                        writer = csv.writer(file, delimiter=delimiter)
                        writer.writerow(["outletpressure 2", str(len(self.t)), "1"])  # Writing first line
                        writer.writerow(["time", "pressure"])  # Writing second line
                        for time, signal in zip(self.t, self.reconstructed_signal):
                            writer.writerow([f"{time:.9f}", f"{signal:.9f}"])
            else:
                messagebox.showwarning("Error", "Reconstructed signal not available. Compute Fourier first.")


    
    def upload_out_file(self):
        self.file_path = filedialog.askopenfilename(filetypes=[("OUT files", "*.OUT"), ("All files", "*.*")])
        if self.file_path:
            messagebox.showinfo("File Selected", f"Selected file: {self.file_path}")
            self.plot_button.config(state=tk.NORMAL)
        else:
            messagebox.showwarning("No File Selected", "Please select a .OUT file.")
        self.save_data_options()  # Save .OUT file as CSV
          # Plot the data immediately after uploading


    def save_data_options(self):
        top = tk.Toplevel()
        top.title("Save Options")
        tk.Label(top, text="Choose how to save the data:").pack(pady=10)
        
        tk.Button(top, text="Save as CSV", command=self.save_out_csv).pack(pady=5)
        tk.Button(top, text="Save as TXT", command=self.save_as_txt).pack(pady=5)

    def save_out_csv(self):
        if self.file_path:
            output_file = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
            if output_file:
                try:
                    with open(self.file_path, 'r') as infile, open(output_file, 'w', newline='') as outfile:
                        writer = csv.writer(outfile)
                        writer.writerow(["time", "pressure"])  # Write headers

                        lines = infile.readlines()
                        for line in lines[3:]:  # Skip the first three lines
                            columns = line.strip().split()
                            if len(columns) > 1:
                                time = float(columns[2])
                                pressure = float(columns[1])
                                if time <= 1.00:
                                    writer.writerow([time, pressure])
                    messagebox.showinfo("File Saved", f"File saved as: {output_file}")
                    self.load_and_plot_csv(output_file)

                except Exception as e:
                    messagebox.showerror("Error", f"An error occurred while saving CSV: {e}")
        else:
            messagebox.showwarning("No File Selected", "Please upload a .OUT file first.")

    def save_as_txt(self):
        if self.file_path:
            output_file = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
            if output_file:
                try:
                    with open(self.file_path, 'r') as infile, open(output_file, 'w') as outfile:
                        lines = infile.readlines()
                        outfile.write(f"outletpressure 2 {len(lines)-3} 1\n")
                        outfile.write("time\tpressure\n")
                        for line in lines[3:]:
                            columns = line.strip().split()
                            if len(columns) > 1:
                                time = float(columns[2])
                                pressure = float(columns[1])
                                if time <= 1.00:
                                    outfile.write(f"{time}\t{pressure}\n")
                    messagebox.showinfo("File Saved", f"File saved as: {output_file}")
                    self.load_and_plot_txt(output_file)

                except Exception as e:
                    messagebox.showerror("Error", f"An error occurred while saving TXT: {e}")
        else:
            messagebox.showwarning("No File Selected", "Please upload a .OUT file first.")

        

    def load_and_plot_txt(self, file_path):
        try:
            with open(file_path, 'r') as txtfile:
                lines = txtfile.readlines()

                # Skip the first two lines (header and metadata)
                data_lines = lines[2:]

                # Parse data into x and y values
                self.scaled_points = []
                for line in data_lines:
                    columns = line.strip().split()
                    if len(columns) >= 2:
                        time = float(columns[0])
                        pressure = float(columns[1])
                        self.scaled_points.append((time, pressure))

            self.plot_data()

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while loading and plotting TXT: {e}")

    

    def load_and_plot_csv(self, file_path):
        with open(file_path, 'r') as csvfile:
            csv_reader = csv.reader(csvfile)
            next(csv_reader)  # Skip header if present
            self.scaled_points = [(float(row[0]), float(row[1])) for row in csv_reader]
        self.plot_data()  # Plot the loaded CSV data immediately

    def plot_data(self):
        if self.scaled_points:
            self.figure.clear()
            self.x_vals, self.y_vals = zip(*self.scaled_points)
            ax = self.figure.add_subplot(111)
            ax.plot(self.x_vals, self.y_vals, 'ro-', label='Pressure vs Time')
            ax.set_xlabel('Time')
            ax.set_ylabel('Pressure')
            ax.set_title('Pressure vs Time from Saved CSV')
            ax.legend()
            ax.grid(True)
            self.plot_canvas.draw()
        else:
            messagebox.showwarning("No Data", "No data to plot. Please load a CSV file.")

    def open_txt_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if file_path:
            self.load_and_plot_txt(file_path)

    def upload_and_process_ecg(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if not file_path:
            print("No file selected.")
            return

        try:
            data = pd.read_csv(file_path)
            self.ecg_signal = data.iloc[:, 0].values
            fs = 100
            self.time = np.linspace(0, len(self.ecg_signal) / fs, len(self.ecg_signal))

            peaks, _ = find_peaks(self.ecg_signal, distance=round(fs * 0.6))

            def generate_pressure_waveform(peaks, signal_length):
                pressure_waveform = np.zeros(signal_length)
                systolic_peak = 1.0
                diastolic_baseline = 0.2

                for i in range(len(peaks) - 1):
                    start = peaks[i]
                    stop = peaks[i + 1]
                    cycle_length = stop - start

                    systolic_length = cycle_length // 2
                    systolic_values = smooth_curve(systolic_peak, systolic_length)

                    diastolic_length = cycle_length - systolic_length
                    diastolic_values = decay_curve(diastolic_baseline, diastolic_length)

                    pressure_waveform[start:start + cycle_length] = np.concatenate((systolic_values, diastolic_values))

                return pressure_waveform

            def smooth_curve(target_value, length):
                t = np.linspace(0, np.pi, length)
                return target_value * (1 - np.cos(t))

            def decay_curve(initial_value, length):
                return initial_value * np.exp(-np.linspace(0, 5, length))

            pressure_waveform = generate_pressure_waveform(peaks, len(self.ecg_signal))

            max_desired_peak_mmHg = 150.0
            max_generated_peak = np.max(pressure_waveform)
            scaling_factor = max_desired_peak_mmHg / max_generated_peak if max_generated_peak > 0 else 1.0

            pressure_waveform_mmHg = pressure_waveform * scaling_factor
            pressure_waveform_Pa = pressure_waveform_mmHg * 133.322

            pressure_waveform_mmHg_smooth = savgol_filter(pressure_waveform_mmHg, window_length=51, polyorder=3)
            pressure_waveform_Pa_smooth = savgol_filter(pressure_waveform_Pa, window_length=51, polyorder=3)

            def apply_notch_filter(data, fs, notch_freq=50.0):
                Q = 30.0
                nyquist = 0.5 * fs
                notch_freq_normalized = notch_freq / nyquist
                b, a = iirnotch(notch_freq_normalized, Q)
                return filtfilt(b, a, data)

            def apply_butterworth_filter(data, fs, cutoff_freq=20.0, filter_order=4):
                nyquist = 0.5 * fs
                normal_cutoff = cutoff_freq / nyquist
                b, a = butter(filter_order, normal_cutoff, btype='low', analog=False)
                return filtfilt(b, a, data)

            pressure_waveform_Pa_smoothed = apply_notch_filter(pressure_waveform_Pa_smooth, fs)
            pressure_waveform_Pa_smoothed = apply_butterworth_filter(pressure_waveform_Pa_smooth, fs)

            self.pressure_waveform_mmHg_smooth = pressure_waveform_mmHg_smooth
            self.pressure_waveform_Pa_smooth = pressure_waveform_Pa_smoothed

            # Create figure and axes for plotting
            self.figure, self.ax = plt.subplots(4, 1, figsize=(10, 12))
            plt.subplots_adjust(left=0.1, bottom=0.35)

            # Plot the initial ECG signal
            self.plot_ecg()

            # Initialize RectangleSelector
            self.rect_selector = RectangleSelector(self.ax[0], self.on_select, interactive=True)
            self.rect_selector.set_active(True)  # Ensure it's active

            # Initialize Slider
            self.reconstructed_signal = None
            self.selected_region = None
            self.window_size = 500
            self.boundary_box = None  
              
            ax_slider = plt.axes([0.1, 0.2, 0.8, 0.03], facecolor='lightgoldenrodyellow')
            self.slider = Slider(ax_slider, 'Scroll', 0, len(self.ecg_signal) - self.window_size, valinit=0, valstep=1)
            self.slider.on_changed(self.update_scroll)

            plt.show()

        except Exception as e:
            print(f"Error processing file: {str(e)}")

    def plot_ecg(self):
        if not hasattr(self, 'slider'):
            print("Slider not initialized.")
            return
        
        start_idx = int(self.slider.val)
        end_idx = start_idx + self.window_size
        if end_idx > len(self.ecg_signal):
            end_idx = len(self.ecg_signal)

        self.ax[0].clear()
        self.ax[0].plot(self.time[start_idx:end_idx], self.ecg_signal[start_idx:end_idx])
        self.ax[0].set_title('ECG Signal')
        self.ax[0].set_xlabel('Time (s)')
        self.ax[0].set_ylabel('Amplitude')

        self.update_selected_region(start_idx, end_idx)

    def update_scroll(self, val):
        self.plot_ecg()

    def on_select(self, eclick, erelease):
        if eclick and erelease:
            x_start, x_end = eclick.xdata, erelease.xdata
            start_idx = int(x_start * 100)
            end_idx = int(x_end * 100)

            if start_idx < 0:
                start_idx = 0
            if end_idx > len(self.ecg_signal):
                end_idx = len(self.ecg_signal)

            self.selected_region = (start_idx, end_idx)
            self.update_selected_region(start_idx, end_idx)

    def update_selected_region(self, start_idx, end_idx):
        if hasattr(self, 'ax'):
            self.ax[1].clear()
            self.ax[1].plot(self.time[start_idx:end_idx], self.pressure_waveform_mmHg_smooth[start_idx:end_idx])
            self.ax[1].set_title('Synthetic Pressure Waveform (mmHg)')
            self.ax[1].set_xlabel('Time (s)')
            self.ax[1].set_ylabel('Pressure (mmHg)')

            self.ax[2].clear()
            self.ax[2].plot(self.time[start_idx:end_idx], self.pressure_waveform_Pa_smooth[start_idx:end_idx])
            self.ax[2].set_title('Synthetic Pressure Waveform (Pascals)')
            self.ax[2].set_xlabel('Time (s)')
            self.ax[2].set_ylabel('Pressure (Pa)')

            pressure_gradient = np.gradient(self.pressure_waveform_Pa_smooth[start_idx:end_idx], self.time[1] - self.time[0])
            velocity_profile = self.laminar_velocity_profile(pressure_gradient, self.R, self.mu, self.time[start_idx:end_idx])
            self.ax[3].clear()
            self.ax[3].plot(self.time[start_idx:end_idx], velocity_profile, label='Velocity Profile')
            self.ax[3].set_title('Velocity Profile')
            self.ax[3].set_xlabel('Time (s)')
            self.ax[3].set_ylabel('Velocity')
            self.ax[3].legend()
            self.ax[3].grid(True)

            self.figure.canvas.draw_idle()

            self.update_boundary_box(start_idx, end_idx)

    def update_boundary_box(self, start_idx, end_idx):
        if self.boundary_box:
            self.boundary_box.remove()
        x_start = self.time[start_idx]
        x_end = self.time[end_idx - 1]
        y_min, y_max = self.ax[0].get_ylim()

        self.boundary_box = Rectangle((x_start, y_min), x_end - x_start, y_max - y_min,
                                      linewidth=2, edgecolor='r', facecolor='none')
        self.ax[0].add_patch(self.boundary_box)
     
    
    def upload_nibp_data(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if file_path:
            self.process_nibp_data(file_path)
    
    def process_nibp_data(self, file_path):
        # Load NIBP data from CSV
        nibp_data = np.genfromtxt(file_path, delimiter=',', skip_header=1)  # Assuming data starts from second row
        
        # Extract time and pressure columns
        time = np.linspace(0, 1, len(nibp_data))  # Generate time values from 0 to 1 second
        pressure = nibp_data
        
        # Apply Butterworth filter (if needed)
        cutoff_freq = 0.05 # Adjust cutoff frequency as needed
        b, a = butter(4, cutoff_freq, btype='low', analog=False)
        filtered_pressure = filtfilt(b, a, pressure)

        # Ask user for file save path
        root = tk.Tk()
        root.withdraw()  # Hide the main window
        file_path_save = filedialog.asksaveasfilename(defaultextension=".csv",
                                                    filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                                                    title="Save Filtered NIBP Data As")
        
        # Save filtered NIBP data to CSV
        if file_path_save:
            with open(file_path_save, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["Time", "Filtered Pressure"])
                for t, p in zip(time, filtered_pressure):
                    writer.writerow([t, p])
            print(f"Filtered NIBP data saved to: {file_path_save}")
        
        # Plot filtered NIBP data
        self.plot_filtered_nibp(time, pressure, filtered_pressure)
        
        # Store time and pressure values for Fourier computation
        self.x_vals = time
        self.y_vals = filtered_pressure

        

        print("Filtered NIBP data plotted.")
    
    def plot_filtered_nibp(self, time, pressure, filtered_pressure):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.plot(time, pressure, 'b-', label='Original Pressure')
        ax.plot(time, filtered_pressure, 'r-', label='Filtered Pressure')
        ax.set_xlabel('Time (s)')
        ax.set_ylabel('Pressure')
        ax.set_title('Original vs Filtered NIBP Data')
        ax.legend()
        ax.grid(True)
        self.plot_canvas.draw()
        

               
if __name__ == "__main__":
    app = PointExtractor()
    app.mainloop()
