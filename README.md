# kolkata-port
Simulate and quantify how Kolkata Port (Syama Prasad Mookerjee Port) can reduce  idle time and improve cargo/container throughput by modeling real-time constraints and  potential improvements—especially tidal and crane limitations.

# executive quick-start
pip install -r requirements.txt
python -m src.extraction.extract_web_tables
python -m src.cleaning.clean_tables
python -m src.simulation.throughput_sim
python -m src.roi.calc_roi
python -m src.viz.make_charts
