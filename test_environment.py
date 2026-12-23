from importlib import import_module

MODULES = [
    "numpy",
    "pandas",
    "scipy",
    "matplotlib",
    "plotly",
    "lightkurve",
    "astropy",
    "astroquery",
    "streamlit",
    "sklearn",
    "jupyter",
    "pytest",
]

print("COSMORA INITIALIZATION")
print("=" * 30)

failed = []
for module in MODULES:
    try:
        import_module(module)
        print(f"{module}: READY")
    except Exception as exc:
        failed.append((module, str(exc)))
        print(f"{module}: FAILED")

print("=" * 30)
if failed:
    print(f"{len(failed)} module(s) need attention.")
    for module, error in failed:
        print(f"- {module}: {error}")
    raise SystemExit(1)

print("ALL SYSTEMS OPERATIONAL!")
