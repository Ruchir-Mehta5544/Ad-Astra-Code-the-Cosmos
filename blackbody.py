import numpy as np

def powerSpectrum(temperature):
    """Return the perceived RGB color of a blackbody at given temperature (K)."""

    # Constants
    h = 6.62607015e-34   # Planck constant (J·s)
    c = 2.99792458e8     # Speed of light (m/s)
    k = 1.380649e-23     # Boltzmann constant (J/K)

    # Visible spectrum (380–780 nm)
    wl = np.linspace(380e-9, 780e-9, 1000)

    # Planck's law intensity
    intensity = (2*h*c**2) / (wl**5 * (np.exp((h*c)/(wl*k*temperature)) - 1))
    intensity /= np.max(intensity)  # normalize

    # Load CIE 1931 color matching functions (approx analytic fits)
    def cie_x(w):
        t1 = (w - 442.0) * ((w < 442.0)*0.0624 + (w >= 442.0)*0.0374)
        t2 = (w - 599.8) * ((w < 599.8)*0.0264 + (w >= 599.8)*0.0323)
        t3 = (w - 501.1) * ((w < 501.1)*0.0490 + (w >= 501.1)*0.0382)
        return 0.362*np.exp(-0.5*t1**2) + 1.056*np.exp(-0.5*t2**2) - 0.065*np.exp(-0.5*t3**2)

    def cie_y(w):
        t1 = (w - 568.8) * ((w < 568.8)*0.0213 + (w >= 568.8)*0.0247)
        t2 = (w - 530.9) * ((w < 530.9)*0.0613 + (w >= 530.9)*0.0322)
        return 0.821*np.exp(-0.5*t1**2) + 0.286*np.exp(-0.5*t2**2)

    def cie_z(w):
        t1 = (w - 437.0) * ((w < 437.0)*0.0845 + (w >= 437.0)*0.0278)
        t2 = (w - 459.0) * ((w < 459.0)*0.0385 + (w >= 459.0)*0.0725)
        return 1.217*np.exp(-0.5*t1**2) + 0.681*np.exp(-0.5*t2**2)

    wl_nm = wl * 1e9
    x_bar = cie_x(wl_nm)
    y_bar = cie_y(wl_nm)
    z_bar = cie_z(wl_nm)

    # Integrate spectrum × color matching functions
    X = np.trapz(intensity * x_bar, wl)
    Y = np.trapz(intensity * y_bar, wl)
    Z = np.trapz(intensity * z_bar, wl)
    XYZ = np.array([X, Y, Z])

    # Avoid division by zero
    if np.sum(XYZ) == 0:
        XYZ = np.array([1e-6, 1e-6, 1e-6])

    XYZ /= np.sum(XYZ)

    # Convert XYZ to linear sRGB
    M = np.array([
        [ 3.2406, -1.5372, -0.4986],
        [-0.9689,  1.8758,  0.0415],
        [ 0.0557, -0.2040,  1.0570]
    ])
    RGB_linear = np.dot(M, XYZ)
    RGB_linear = np.clip(RGB_linear, 0, None)

    # Apply gamma correction
    def gamma_correct(v):
        return np.where(v <= 0.0031308, 12.92*v, 1.055*(v**(1/2.4)) - 0.055)

    RGB = gamma_correct(RGB_linear)

    # Ensure it's a flat 3-element array, not scalar
    RGB = np.clip(RGB / np.max(RGB), 0, 1)
    RGB = np.array(RGB).flatten()

    # Return as Python list (Matplotlib-friendly)
    return RGB.tolist()


if __name__ == "__main__":
    for T in [3000, 4500, 5800, 10000]:
        rgb = powerSpectrum(T)
        print(f"T = {T} K → RGB = {rgb}")


"""Honaray mention:

import numpy as np

def wavelength_to_rgb(wavelengths):
    #Convert wavelength in nm to approximate RGB color (0–1).
    gamma = 0.8
    results = []

    for wavelength in wavelengths:
        if wavelength < 380 or wavelength > 780:
            results.append([0, 0, 0])
            continue

        if wavelength < 440:
            red = (440 - wavelength) / (440 - 380)
            green = 0.0
            blue = 1.0
        elif wavelength < 490:
            red = 0.0
            green = (wavelength - 440) / (490 - 440)
            blue = 1.0
        elif wavelength < 510:
            red = 0.0
            green = 1.0
            blue = (510 - wavelength) / (510 - 490)
        elif wavelength < 580:
            red = (wavelength - 510) / (580 - 510)
            green = 1.0
            blue = 0.0
        elif wavelength < 645:
            red = 1.0
            green = (645 - wavelength) / (645 - 580)
            blue = 0.0
        else:
            red = 1.0
            green = 0.0
            blue = 0.0

        # Intensity adjustment near vision limits
        if wavelength < 420:
            factor = 0.3 + 0.7 * (wavelength - 380) / (420 - 380)
        elif wavelength > 700:
            factor = 0.3 + 0.7 * (780 - wavelength) / (780 - 700)
        else:
            factor = 1.0

        # Apply gamma correction
        r = (red * factor) ** gamma
        g = (green * factor) ** gamma
        b = (blue * factor) ** gamma

        results.append([r, g, b])

    return np.array(results)


def powerSpectrum(temperature):
    #Calculate the normalized visible blackbody power spectrum.
    h = 6.626e-34  # Planck's constant (J·s)
    c = 3.0e8      # Speed of light (m/s)
    k = 1.381e-23  # Boltzmann's constant (J/K)

    # Visible range (420–780 nm) converted to meters
    visibleLamda = np.linspace(420e-9, 780e-9, 1000)

    # Planck’s law
    exponent = (h * c) / (visibleLamda * k * temperature)
    intensity = (2.0 * h * c**2) / (visibleLamda**5 * (np.exp(exponent) - 1.0))

    # Normalize intensity
    intensity /= np.max(intensity)

    # Convert wavelength to RGB (use nm)
    visibleIntensity = wavelength_to_rgb(visibleLamda * 1e9)

    # Weight RGB by intensity
    for i in range(visibleIntensity.shape[0]):
        visibleIntensity[i] *= intensity[i]

    # Average perceived color
    return np.mean(visibleIntensity, axis=0)


if __name__ == "__main__":
    T = 10000  # Kelvin (Sun’s surface)
    color = powerSpectrum(T)
    print(f"Normalized visible spectrum RGB for T={T} K: {color}")
"""