const socket = io();

// ----- UI Actions -----
function startInfusion() {
    socket.emit("start_infusion");
}

function increaseRate() {
    socket.emit("increase_rate");
}

function decreaseRate() {
    socket.emit("decrease_rate");
}

// ----- Real-time Updates -----
socket.on("infusion_update", data => {
    document.getElementById("status").innerText = data.status;
    document.getElementById("rate").innerText = data.rate_mg_per_hr;
    document.getElementById("dose").innerText = data.dose_remaining_mg;
    document.getElementById("time").innerText = data.elapsed_minutes;
    document.getElementById("trend").innerText = data.trend;


    const alertsDiv = document.getElementById("alerts");

    // Adding the new alerts without clearing the old ones
    data.alerts.forEach(alert => {
        const div = document.createElement("div");
        div.classList.add("alert");

        if (alert.includes("CRITICAL")) div.classList.add("critical");
        else if (alert.includes("WARNING")) div.classList.add("warning");
        else div.classList.add("info");

        div.innerText = alert;
        alertsDiv.appendChild(div);

        // Remove alert after 15 seconds
        setTimeout(() => {
            div.remove();
        }, 15000); 
    });
});

