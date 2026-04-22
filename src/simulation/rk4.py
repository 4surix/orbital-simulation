# encoding: utf-8
# Python 3.10
# ----------------------------------------------------------------------------

import numpy as np

from typing import Tuple, List, Dict, Any

from . import utils


class RK4:

    def __init__(
            self, 
            rayons_planets:List[float], 
            coords_planets:List[List[float]],
            mass_planets:List[float]
        ):

        self.__rayons_planets = rayons_planets
        self.__coords_planets = coords_planets
        self.__mass_planetes = mass_planets

    def f(self, t:float, Y:List[float]) -> List[float]:
        """
        param t:float Temps
        param Y:List[float] Les coordonnées de la fusée et la vitesse.
        return List[float] Les coordonnées de la fusée et la vitesse.
        """

        x, vx, y, vy = Y
        ax, ay = 0, 0

        for (xi, yi) in self.__coords_planets:

            rx = xi - x
            ry = yi - y
            r = np.sqrt(rx**2 + ry**2)

            ax += utils.G * self.__mass * rx / r**3
            ay += utils.G * self.__mass * ry / r**3

        return np.array([vx, ax, vy, ay])

    def step(self, t:float, h:float, Y:List[float]) -> List[float]:
        """
        param t:float Temps
        param h:float Le pas de temps
        param Y:List[float] Les coordonnées de la fusée et la vitesse.
        return List[float] Les coordonnées de la fusée et la vitesse.
        """
        k1 = self.f(t, Y)
        k2 = self.f(t + h/2, Y + h/2 * k1)
        k3 = self.f(t + h/2, Y + h/2 * k2)
        k4 = self.f(t + h, Y + h * k3)
        Y = Y + h/6 * (k1 + 2*k2 + 2*k3 + k4)

        return Y

    def generate(
            self, 
            rocket:List[float],
            v:List[float],
            dt:float
        ) -> List[List[float]]:
        """
        param rocket:List[float] Coordonnées initiales de la fusée
        param v:List[float] Vecteur vitesse initiale de la fusée
        return Tuple[List[float], int] Trajectoire et le score
        """

        (x0, y0) = rocket
        (vx0, vy0) = v

        # Conditions initiales
        Y = np.array([x0, vx0, y0, vy0])
        t = 0

        trajectory = [Y.copy()]

        index_target = 1

        while index_target < len(t_targets):
            t_target = t_targets[index_target]

            while t < t_target:

                # On force l'arrêt pile sur la cible.
                if t + dt >= t_target:
                    dt = t_target - t

                ### Step

                Y = self.step(t, dt, Y)
                t += dt
                trajectory.append(Y.copy())

                ### Colission

                x, vx, y, vy = Y

                for i, (planete, rayon) in enumerate(
                    zip(self.__coords_planets, self.__rayons_planets)
                ):
                    value = utils.distance_between_surface_and_rocket(
                        [x, y], planete, rayon
                    )

                    if value <= 0:
                        return np.array(trajectory)

                index_target += 1

        return np.array(trajectory)