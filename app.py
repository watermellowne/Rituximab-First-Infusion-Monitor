from flask import Flask, render_template
from flask_socketio import SocketIO
from infusion_pump import RituximabInfusionPump
import time
import threading


app = Flask(__name__)
app.config["SECRET_KEY"] = "secret!"

socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

pump = RituximabInfusionPump(total_dose_mg=600)
infusion_thread = None

@app.route("/")
def index():
    return render_template("index.html")

def run_infusion():
    while pump.status == "RUNNING":
        data = pump.simulate_step()
        socketio.emit("infusion_update", data)
        time.sleep(1)

@socketio.on("increase_rate")
def increase_rate():
    alerts = []

    if pump.rate >= pump.max_rate:
        alerts.append("WARNING: Maximum allowed rate (400 mg/hr) reached.")
    else:
        pump.rate += pump.rate_increment

        if pump.rate > pump.max_rate:
            pump.rate = pump.max_rate
            alerts.append("WARNING: Rate capped at maximum (400 mg/hr).")
        else:
            alerts.append(f"INFO: Rate manually increased to {pump.rate} mg/hr.")

    socketio.emit("infusion_update", {
        "status": pump.status,
        "rate_mg_per_hr": pump.rate,
        "dose_remaining_mg": round(pump.dose_remaining, 2),
        "elapsed_minutes": round(pump.elapsed_time / 60, 1),
        "trend": pump._calculate_trend(),
        "alerts": alerts
    })

@socketio.on("decrease_rate")
def decrease_rate():
    alerts = []

    min_rate = 50

    if pump.rate <= min_rate:
        alerts.append("WARNING: Minimum allowed rate (50 mg/hr) reached.")
    else:
        pump.rate -= pump.rate_increment

        if pump.rate < min_rate:
            pump.rate = min_rate
            alerts.append("WARNING: Rate capped at minimum (50 mg/hr).")
        else:
            alerts.append(f"INFO: Rate manually decreased to {pump.rate} mg/hr.")

    socketio.emit("infusion_update", {
        "status": pump.status,
        "rate_mg_per_hr": pump.rate,
        "dose_remaining_mg": round(pump.dose_remaining, 2),
        "elapsed_minutes": round(pump.elapsed_time / 60, 1),
        "trend": pump._calculate_trend(),
        "alerts": alerts
    })


@socketio.on("start_infusion")
def start_infusion():
    global infusion_thread

    # Prevent multiple threads
    if infusion_thread is None or not infusion_thread.is_alive():
        infusion_thread = threading.Thread(target=run_infusion)
        infusion_thread.start()

if __name__ == "__main__":
    socketio.run(app, debug=True)
