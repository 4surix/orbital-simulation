# encoding: utf-8
# Python 3.10
# ----------------------------------------------------------------------------

import json
import math
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation

from . import verlet

from typing import Tuple, List, Dict, Any
from matplotlib.animation import FuncAnimation, PillowWriter


class Simulation:

    def __init__(
            self,
            coords_planets:List[Tuple[float]],
            rocket:Tuple[Tuple[float]],
            diametres_planets:Tuple[float],
            *,
            mass_planets:List[float] = None,
            reference:List[List[float]] = None,
            duration:int = 1000,
            dt:float = 0.05,
            cadre:List[Tuple[float]] = None,
        ):

        self.__coords_planets = [np.array(coords) for coords in coords_planets]
        self.__mass_planets = mass_planets
        self.__rocket = rocket
        self.__trajectoire = None
        self.__diametres_planets = diametres_planets
        self.__cadre = cadre

        self.__duration = duration
        self.__dt = dt
        self.__reference = reference

        self.__verlet = verlet.Verlet(
            [diametre / 2 for diametre in self.__diametres_planets], 
            self.__coords_planets,
            self.__mass_planets
        )

        if not self.__cadre:

            coords = self.__coords_planets + [coord for (coord, _) in rockets]
            
            diametre = max(self.__diametres_planets)

            x_min = (abs(min([(planete[0]) for planete in coords])) + diametre) * 2
            y_min = (abs(min([(planete[1]) for planete in coords])) + diametre) * 2
            x_max = (abs(max([(planete[0]) for planete in coords])) + diametre) * 2
            y_max = (abs(max([(planete[1]) for planete in coords])) + diametre) * 2

            self.__cadre = [
                (-x_min, x_max),
                (-y_min, y_max),
            ]

    @property
    def trajectoire(self) -> dict:
        return self.__trajectoire

    @property
    def duration(self) -> int:
        return self.__duration

    def generate_with_verlet(self) -> dict:
        """
        param rocket:List[float] Coordonnées initiales de la fusée
        param v:List[float] Vecteur vitesse initiale de la fusée
        return Tuple[List[float], int] Trajectoire
        """

        (x0, y0), (vx0, vy0) = self.__rocket

        trajectory = []

        for point in self.__verlet.generate(
                rocket, 
                v, 
                np.linspace(0, self.__dt * self.__duration, self.__duration),
            ):

            ### Colission cadre

            x, vx, y, vy = point

            if not (self.__cadre[0][0] <= x <= self.__cadre[0][1]):
                break
            if not (self.__cadre[1][0] <= y <= self.__cadre[1][1]):
                break

            trajectory.append(point)

        self.__trajectoire = {
            "path": np.array(trajectory),
            "rocket": {
                "origine": (x0, y0),
                "vector": (vx0, vy0),
                "angle": None
            }
        }

    def generate_graph(self, save_path:str = None):

        ratio = (
            abs(self.__cadre[0][0] - self.__cadre[0][1]) 
            / abs(self.__cadre[1][0] - self.__cadre[1][1])
        )
        
        px = 5 / plt.rcParams['figure.dpi']
        fig, ax = plt.subplots(figsize = (5 * ratio, 5), dpi=75)

        milliseconds = self.__dt * 1000

        trajectoire:Tuple[List[float]] = (
            [value for value in self.__trajectoire['rocket']['vector']],
            [x for (x, vx, y, vy) in self.__trajectoire['path']],
            [y for (x, vx, y, vy) in self.__trajectoire['path']]
        )

        def animate(step:int) -> Tuple[List[Any]]:

            ax.clear()
            ax.set_xlim(*self.__cadre[0])
            ax.set_ylim(*self.__cadre[1])

            lines = []
            points = []

            (vector, X, Y) = trajectoire

            i:int = len(X) if step > len(X) else step

            color = "#0000AA"

            lines.append(ax.plot(
                X[0:i], Y[0:i], color=color + "AA", lw=1, label="Trajectory"
            )[0])
            points.append(ax.plot(
                X[i-1], Y[i-1], marker='.', color=color, label="Rocket"
            )[0])

            points.append(ax.plot(
                vector[0], vector[1], marker='+', color="red", label="Rocket"
            )[0])

            for diametre, planete in zip(self.__diametres_planets, self.__coords_planets):
                circle = plt.Circle(
                    [value for value in planete], 
                    diametre / 2, 
                    color = 'r'
                )
                ax.add_artist(circle)

            text = ax.text(
                self.__cadre[0][0] * 0.95, 
                self.__cadre[1][1] * 0.90, 
                f"{round(self.__dt * step, 1)}s"
            )

            if self.__reference:
                X, Y = self.__reference
                X = [value for value in X]
                Y = [value for value in Y]
                points.append(ax.plot(
                    X, Y, lw=1, color="#000000AA", label="ref"
                )[0])

            return (*lines, *points, text)

        plt.title("Trajectories")

        FPS = max(1 // self.__dt, 20)

        ani = FuncAnimation(
            fig, 
            animate, 
            interval = self.__dt * 1000 if self.__dt < 1 else 1000, 
            blit = True, 
            repeat = True, 
            frames = int(len(trajectoire[1]) + FPS * 3),
            cache_frame_data = False
        )

        if save_path:
            ani.save(save_path, dpi=75, writer=PillowWriter(fps=FPS))
        else:
            plt.show() 

        plt.close(fig)

    def save(self):

        data = json.dumps(self.__trajectoire)

        with open("trajectory.json", encoding="utf-8") as file:
            file.write(data)
