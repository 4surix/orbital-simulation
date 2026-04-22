# encoding: utf-8
# Python 3.10
# ----------------------------------------------------------------------------

from typing import Tuple, List, Dict, Any


G = 6.67430e-11


def distance_between_surface_and_rocket(
		coords:Tuple[float], 
		center:Tuple[float], 
		rayon:float
	) -> float:
    """
    param coords:Tuple[float] Coordonnées de la fusée.
    param center:Tuple[float] Coordonnées du centre de la planéte.
    param rayon:float Longueur du rayon de la planéte.
    """
    d = (coords[0] - center[0]) ** 2 + (coords[1] - center[1]) ** 2 
    return d - rayon ** 2