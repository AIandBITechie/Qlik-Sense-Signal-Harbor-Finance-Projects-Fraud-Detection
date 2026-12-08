"""Replace the sample with a deterministic fresh build, then package sources."""
from build_data import generate
from pipeline import build as pipeline
from build_qlik import build as qlik
from package_demo import build as demo
generate();pipeline();qlik();demo()
