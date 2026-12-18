"""Render the two self-contained ornamental pages using production layers."""
import sys
from PIL import Image
import frames
from illuminations import background

number = sys.argv[1]
name, edge = {"04": ("sisters", "mosaic"), "06": ("caritas", "pearls")}[number]
rgb = frames.apply(background(name).copy(), edge)
Image.fromarray(rgb).save(f"still/plate-{number}.jpg", quality=96, subsampling=0)
