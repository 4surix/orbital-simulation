# encoding: utf-8
# Python 3.10
# ----------------------------------------------------------------------------


import os
import uuid
import asyncio
import traceback
import matplotlib

from quart import Quart, request, jsonify, send_from_directory
from simulation import Simulation
from typing import Tuple, List, Dict, Any


app = Quart(__name__, static_folder="website/static")

# Désactive l'interface graphique de matplotlib pour le backend
matplotlib.use('Agg')

queue_jobs = asyncio.Queue()
statut_jobs = {}


async def worker_queue_jobs():

    while True:

        job_id, params = await queue_jobs.get()

        statut_jobs[job_id]['status'] = 'processing'

        name_gif = f"resultat_{job_id}.gif"
        path_gif = os.path.join("website/images", name_gif)

        coords_planets = []
        mass_planets = []
        diametres_planets = []

        for i in range(3):
            if (
                params[f'px{i + 1}'] 
                and params[f'py{i + 1}']
                and params[f'pd{i + 1}']
                and params[f'pm{i + 1}']
            ):
                coords_planets.append(
                    (float(params[f'px{i + 1}']), float(params[f'py{i + 1}']))
                )
                diametres_planets.append(params[f'pd{i + 1}'])
                mass_planets.append(params[f'pm{i + 1}'])

        cadre = None

        if (
            params['corner_x_min'] 
            and params['corner_x_max']
            and params['corner_y_min']
            and params['corner_y_max']
        ):
            cadre = [
                (float(params['corner_x_min']), float(params['corner_x_max'])),
                (float(params['corner_y_min']), float(params['corner_y_max']))
            ]

        try: await asyncio.to_thread(
            # Function
            run_motor_physic,
            # Parameters
            cadre,
            coords_planets,
            mass_planets, 
            diametres_planets,
            float(params['duration']),
            float(params['dt']),
            float(params['x']), 
            float(params['y']), 
            float(params['vx']), 
            float(params['vy']), 
            path_gif
        )

        except Exception as e:
            statut_jobs[job_id]['status'] = 'error'
            statut_jobs[job_id]['error'] = str(traceback.format_exc())

        else:
            statut_jobs[job_id]['status'] = 'done'
            statut_jobs[job_id]['gif_url'] = f"website/images/{name_gif}"

        finally:
            queue_jobs.task_done()


def run_motor_physic(
        cadre:List[Tuple[float]], 
        coords_planets:List[Tuple[float]], 
        mass_planets:List[float], 
        diametres_planets:List[float],
        duration:float,
        dt:float,
        x:float, 
        y:float, 
        vx:float, 
        vy:float, 
        path_gif:str
    ):
    simulation = Simulation(
        coords_planets = coords_planets,
        mass_planets = mass_planets,
        diametres_planets = diametres_planets,
        rockets = ((x, y), (vx, vy)),
        duration = min(duration, 400) * dt, 
        dt = dt,
        cadre = cadre
    )
    simulation.lunch_rockets()
    simulation.generate_graph(save_path=path_gif)


@app.before_serving
async def start_worker():
    asyncio.create_task(worker_queue_jobs())


@app.after_request
def config_response(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, DELETE, PUT, HEAD'

    if response.headers.get('Cache-Control') != "no-cache":
        response.headers['Cache-Control'] = "no-cache"

    return response


@app.route('/')
async def index():
    return await send_from_directory("website/static", "index.html")


@app.route('/api/simulate', methods=['POST'])
async def simulate():

    data = await request.get_json()

    job_id = str(uuid.uuid4())

    statut_jobs[job_id] = {'status': 'waiting'}

    await queue_jobs.put((job_id, data))

    return jsonify({"success": True, "job_id": job_id})


@app.route('/api/status/<job_id>', methods=['GET'])
async def get_status(job_id):

    if job_id not in statut_jobs:
        return jsonify({"success": False, "error": "Ticket invalide ou expiré."})

    position = 1

    for jid, data in statut_jobs.items():
        if jid == job_id:
            break
        if data['status'] == 'waiting':
            position += 1

    return jsonify({"success": True, "position": position, **statut_jobs[job_id]})


@app.route('/images/<img_name>', methods=['GET'])
async def get_image(img_name):
    return await send_from_directory("website/images", img_name)


@app.route('/static/<file_name>', methods=['GET'])
async def get_static(file_name):
    return await send_from_directory("website/static", file_name)


def run():

    if not os.path.exists("website/images"):
        os.makedirs("website/images")

    app.run(host='localhost', port=5002)


if __name__ == "__main__":
    run()