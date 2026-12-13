# Shell-and-Tube Heat Exchanger Designer

A Python/Streamlit tool that sizes a water-cooled shell-and-tube heat exchanger.
Built from my first-year Chemical Engineering design project (benzoic acid plant, University of Manchester).

## What it does
- Calculates LMTD, tube-side heat transfer coefficient (Dittus–Boelter) and overall U with fouling and wall resistances
- Iterates on tube count until the design converges
- Compares 12 tube sizes and lengths, choosing tube passes to keep cooling-water velocity at 1–2.5 m/s
- Recommends the smallest design that passes velocity and shell L/D checks

## Run locally
pip install -r requirements.txt
streamlit run app.py

Built by Marc Akio 
