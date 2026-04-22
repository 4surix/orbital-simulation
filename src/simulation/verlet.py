# encoding: utf-8
# Python 3.10
# ----------------------------------------------------------------------------

import numpy as np
import matplotlib.pyplot as plt

from typing import Tuple, List, Dict, Any

from . import utils


G = 6.67430e-11


class Verlet:

    def __init__(
            self, 
            rayons_planets:List[float], 
            coords_planets:List[List[float]],
            mass_planets:List[float]
        ):

        self.__rayons_planets = rayons_planets
        self.__coords_planets = coords_planets
        self.__mass_planets = mass_planets

    def calcul_accelerate(self, coords:Tuple[float]) -> Tuple[float]:
        """Calcule l'accélération gravitationnelle totale au point coords (x, y)
        """
        accelerate = np.zeros(2)

        distance_minimal = float('inf')

        for mass, planet_coords in (
            zip(self.__mass_planets, self.__coords_planets)
        ):
            r_vec = planet_coords - coords
            r_mag = np.linalg.norm(r_vec)

            if r_mag < distance_minimal: 
                distance_minimal = r_mag

            # Sécurité anti-crash mathématique (évite la division par zéro)
            if r_mag < 10: 
                r_mag = 10 

            accelerate += (G * mass * r_vec) / r_mag**3

        return accelerate, distance_minimal

    def dt_adaptif(
            self, 
            velocity:Tuple[float], 
            distance_minimal:float,
            dt0:float
        ) -> float:

        # Paramètre de précision.
        #  Sensibilité du pas de temps,
        #  plus eta est petit, plus il fera de calculs dans les virages.
        eta = 0.5

        velocity_norm:float = np.linalg.norm(velocity)
        if velocity_norm == 0: 
            velocity_norm = 1e-5 # Évite la division par zéro au départ

        # dt = fraction de la distance divisée par la vitesse.
        #  C'est le temps qu'il faut pour parcourir 
        #   eta% de la distance vers l'astre.
        dt = dt0 * (eta * (distance_minimal / velocity_norm))

        # On impose des limites de sécurité
        dt = max(min(dt, dt0), 1e-5) 

        return dt

    def generate(
            self, 
            coords:Tuple[float], 
            velocity:Tuple[float],
            t_targets:Tuple[float],
            dt0:float
        ) -> Tuple[float]:
        """
        coords:Tuple[float] Coordonnées de la fusée à t = 0s
        velocity:Tuple[float] Vitesse de la fusée à t = 0s
        t_targets:Tuple[float]
        """

        t = t_targets[0]
        coords = np.array(coords, dtype=float)
        velocity = np.array(velocity, dtype=float)
        accelerate, distance_minimal = self.calculer_acceleration(coords)

        x, y = coords
        vx, vy = velocity

        trajectoire = [np.array([x, vx, y, vy])]

        index_cible = 1

        while index_cible < len(t_targets):
            t_target = t_targets[index_cible]

            while t < t_target:

                ### STEP

                dt = self.dt_adaptif(velocity, distance_minimal, dt0)

                # On force l'arrêt pile sur la cible.
                if t + dt >= t_target:
                    dt = t_target - t

                # Mise à jour de la position
                #  x(t+dt) = x(t) + v(t)dt + 0.5*a(t)dt^2
                coords += velocity * dt + 0.5 * accelerate * dt**2

                # On garde l'ancienne accélération pour la vitesse
                last_accelerate = accelerate.copy()

                # Nouvelle accélération à la nouvelle position
                accelerate, distance_minimal = self.calcul_accelerate(coords)

                # Mise à jour de la vitesse
                #  v(t+dt) = v(t) + 0.5*(a(t) + a(t+dt))dt
                velocity += 0.5 * (last_accelerate + accelerate) * dt

                ###

                x, y = coords
                vx, vy = velocity

                for rayon in self.__rayons_planets:
                    if distance_minimal <= rayon:
                        trajectoire.append(np.array([x, vx, y, vy]))
                        return np.array(trajectoire)

                t += dt

            trajectoire.append(np.array([x, vx, y, vy]))

            index_cible += 1

        return np.array(trajectoire)
