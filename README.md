# Orbital Simulator

A simple orbital simulator, with website for configuration.

```python
from simulation import Simulation

simulation = Simulation(
    coords_planets = coords_planets,
    mass_planets = mass_planets,
    diametres_planets = diametres_planets,
    rockets = ((x0, y0), (vx0, vy0)),
    duration = duration, 
    dt = dt
)
simulation.generate_with_verlet()
simulation.generate_graph(save_path=path_gif)
```