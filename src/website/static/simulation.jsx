const { useState, useEffect, useRef } = React;


function Entry({title, name, value, onChange}) {
    return (
        <div>
            <label>{title}</label>
            <input 
                type="number" 
                name={name} 
                value={value} 
                onChange={onChange} 
                />
        </div>
    )
}

function Simulateur() {
    const [params, setParams] = useState({
        x: null, 
        y: null,
        vx: null, 
        vy: null,

        dt: 0.1,
        duration: 100,

        pm1: null,
        pd1: null,
        px1: null,
        py1: null,

        pm2: null,
        pd2: null,
        px2: null,
        py2: null,

        pm3: null,
        pd3: null,
        px3: null,
        py3: null,

        corner_x_min: null, 
        corner_x_max: null,
        corner_y_min: null, 
        corner_y_max: null,
    });
    const [loading, setLoading] = useState(false);
    const [statusMsg, setStatusMsg] = useState("");
    const [gifUrl, setGifUrl] = useState(null);
    const [error, setError] = useState(null);

    const intervalRef = useRef(null);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setParams({ ...params, [name]: parseFloat(value) || "" });
    };

    const verifierStatut = async (jobId) => {
        try {
            const res = await fetch(`/api/status/${jobId}`);
            const data = await res.json();

            if (data.success) {
                if (data.status === 'waiting') {
                    setStatusMsg(`En file d'attente... Place : n°${data.position}. D'autres simulations sont en cours, patientez.`);
                } else if (data.status === 'processing') {
                    setStatusMsg("Calcul en cours par le serveur ! Génération du .gif...");
                } else if (data.status === 'done') {
                    clearInterval(intervalRef.current);
                    setLoading(false);
                    setGifUrl(`${data.gif_url}?t=${new Date().getTime()}`);
                    setStatusMsg("");
                } else if (data.status === 'error') {
                    clearInterval(intervalRef.current);
                    setLoading(false);
                    setError("Error server: " + data.error);
                    setStatusMsg("");
                }
            }
        } catch (err) {
            console.error("Error server:", err);
            clearInterval(intervalRef.current);
            setLoading(false);
            setError("Unknow error server.");
            setStatusMsg("");
        }
    };

    const lancerSimulation = async (e) => {
        e.preventDefault();
        setLoading(true);
        setGifUrl(null);
        setError(null);
        setStatusMsg("Transmission des données...");

        try {
            const response = await fetch('/api/simulate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(params)
            });
            
            const data = await response.json();
            
            if (data.success) {
                intervalRef.current = setInterval(() => verifierStatut(data.job_id), 2000);
            } else {
                setError(data.error);
                setLoading(false);
            }
        } catch (err) {
            setError("Impossible de contacter le serveur.");
            setLoading(false);
        }
    };

    useEffect(() => {
        return () => clearInterval(intervalRef.current);
    }, []);

    return (
        <div className="container">
            <h1 style={{textAlign: "center", marginBottom: "30px"}}>Simulator Orbital</h1>
        <p style={{fontStyle: "italic", marginTop: "10px", marginBottom: "10px"}}>In the input box, the characters accepted are plus sign (+), minus sign (-), decimal digits (0–9), decimal point (.), exponent indicator (e or E). The +/- signs can only appear strictly at the beginning of the string, or immediately following the e/E character. The decimal point can only appear once, and only before the e/E character. The e/E character can only appear once, and only if there is at least one digit before it.</p>
            <form onSubmit={lancerSimulation} className="grid">

                <h3>Config rocket :</h3>
                <Entry title="Position X (m)" name="x" value={params.x} onChange={handleChange}/>
                <Entry title="Position Y (m)" name="y" value={params.y} onChange={handleChange}/>
                <Entry title="Vitesse X (m/s)" name="vx" value={params.vx} onChange={handleChange}/>
                <Entry title="Vitesse Y (m/s)" name="vy" value={params.vy} onChange={handleChange}/>

                <h3>Config general :</h3>
                <Entry title="dt between steps (s)" name="dt" value={params.dt} onChange={handleChange}/>
                <Entry title="Steps (max 400)" name="duration" value={params.duration} onChange={handleChange}/>

                <h3>Config planets :</h3>
                <h5>Planet n°1</h5>
                <Entry title="Mass (kg)" name="pm1" value={params.pm1} onChange={handleChange}/>
                <Entry title="Diametre (m)" name="pd1" value={params.pd1} onChange={handleChange}/>
                <Entry title="coords.x (m)" name="px1" value={params.px1} onChange={handleChange}/>
                <Entry title="coords.y (m)" name="py1" value={params.py1} onChange={handleChange}/>
                <h5>Planet n°2 (optional)</h5>
                <Entry title="Mass (kg)" name="pm2" value={params.pm2} onChange={handleChange}/>
                <Entry title="Diametre (m)" name="pd2" value={params.pd2} onChange={handleChange}/>
                <Entry title="coords.x (m)" name="px2" value={params.px2} onChange={handleChange}/>
                <Entry title="coords.y (m)" name="py2" value={params.py2} onChange={handleChange}/>
                <h5>Planet n°3 (optional)</h5>
                <Entry title="Mass (kg)" name="pm3" value={params.pm3} onChange={handleChange}/>
                <Entry title="Diametre (m)" name="pd3" value={params.pd3} onChange={handleChange}/>
                <Entry title="coords.x (m)" name="px3" value={params.px3} onChange={handleChange}/>
                <Entry title="coords.y (m)" name="py3" value={params.py3} onChange={handleChange}/>

                <h3>Config border (optional) :</h3>
                <Entry title="Border x min (m)" name="corner_x_min" value={params.corner_x_min} onChange={handleChange}/>
                <Entry title="Border x max (m)" name="corner_x_max" value={params.corner_x_max} onChange={handleChange}/>
                <Entry title="Border y min (m)" name="corner_y_min" value={params.corner_y_min} onChange={handleChange}/>
                <Entry title="Border y max (m)" name="corner_y_max" value={params.corner_y_max} onChange={handleChange}/>

                <button type="submit" disabled={loading}>
                    {loading ? "SIMULATION IN PROGRESS..." : "RUN SIMULATION"}
                </button>
            </form>

            {loading && (
                <div className="status-box">
                    <div className="loader"></div>
                    <p>{statusMsg}</p>
                </div>
            )}

            {error && <div style={{color: '#ff4c4c', marginTop: '20px', textAlign: 'center'}}>{error}</div>}

            {gifUrl && !loading && (
                <div className="result">
                    <h2>Trajectory generated :</h2>
                    <img src={gifUrl} alt="Animation" />
                    <p style={{fontStyle: "italic"}}>(This file.gif will be deleted from the server in one hour.)</p>
                </div>
            )}

        </div>
    );
}


const Root = ({}) => {
    return (
        <div>
            <Simulateur/>
            <a
                style={{fontStyle: "italic", opacity: "0.5", color: "#fff"}}
                href="https://status.asurix.fr">
                    Status and stats of my server.
            </a>
        </div>
    )
}

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<Root />);
