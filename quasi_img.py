import numpy as np
import matplotlib.pyplot as plt

# Parameters for the sine wave and image resolution
width, height = 500, 500  # Image size
frequency = 50            # Frequency of the sine wave
amplitude = 1.0           # Amplitude of the sine wave

# Generate a 2D grid for the image
x = np.linspace(0, 2 * np.pi, width)
y = np.linspace(0, 2 * np.pi, height)
X, Y = np.meshgrid(x, y)

# Calculate the sine function based on X axis values only for a smooth gradient
wave1 = np.sin(frequency * X) * amplitude
wave2 = np.sin(frequency/np.sqrt(2) * X) * amplitude
wave = wave1*wave2

# Normalize the sine values to the range [0, 1] to fit grayscale
wave_normalized = (wave - wave.min()) / (wave.max() - wave.min())

# Plot the grayscale map
plt.imshow(wave_normalized, cmap='gray', origin='lower')
plt.title("Sine Function Grayscale Map")
plt.axis('off')  # Hide the axis for better visual appeal
plt.show()


