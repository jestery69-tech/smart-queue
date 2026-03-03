from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# Thesis Data Structure
queue = []
counter = 1
feedbacks = [] # Stores customer reviews

# --- HTML TEMPLATES ---
BASE_STYLE = """
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
    body { font-family: 'Segoe UI', sans-serif; text-align:center; background:#f0f2f5; margin:0; padding:20px; }
    .card { background:white; padding:20px; border-radius:15px; max-width:400px; margin: 20px auto; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }
    button { width: 100%; padding:15px; font-size:16px; border-radius:10px; border:none; cursor:pointer; margin-top:10px; transition: 0.3; }
    .btn-primary { background:#3498db; color:white; }
    .btn-next { background:#2ecc71; color:white; font-weight:bold; }
    .btn-idle { background:#e67e22; color:white; }
    input, textarea { width:100%; padding:12px; box-sizing:border-box; border-radius:8px; border:1px solid #ccc; margin-bottom:10px; }
    .badge { padding:5px 10px; border-radius:20px; font-size:12px; font-weight:bold; }
    .status-serving { background:#d4edda; color:#155724; }
    .status-waiting { background:#fff3cd; color:#856404; }
    .status-completed { background:#e2e3e5; color:#383d41; }
    /* Feedback Modal */
    #feedbackOverlay { display:none; position:fixed; top:0; left:0; width:100%; height:100%; background:rgba(0,0,0,0.8); z-index:100; justify-content:center; align-items:center; }
</style>
"""

@app.route("/")
def customer_view():
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head><title>Customer Queue</title>""" + BASE_STYLE + """</head>
    <body>
        <div id="feedbackOverlay">
            <div class="card">
                <h2>How was your service?</h2>
                <select id="rating" style="width:100%; padding:10px; margin-bottom:10px;">
                    <option value="5">⭐⭐⭐⭐⭐ Excellent</option>
                    <option value="4">⭐⭐⭐⭐ Good</option>
                    <option value="3">⭐⭐⭐ Average</option>
                    <option value="2">⭐⭐ Fair</option>
                    <option value="1">⭐ Poor</option>
                </select>
                <textarea id="comment" placeholder="Leave a comment..."></textarea>
                <button class="btn-primary" onclick="submitFeedback()">Submit Review</button>
            </div>
        </div>

        <div class="card">
            <h1>Smart Queue</h1>
            <input id="name" placeholder="Your Name">
            <button class="btn-primary" onclick="getQueue()">Join Queue</button>
            <h2 id="result"></h2>
        </div>

        <div class="card">
            <h3>Now Serving</h3>
            <div id="servingDisplay" style="font-size:24px; color:#2ecc71; font-weight:bold;">Waiting...</div>
        </div>

        <script>
            let myNumber = null;

            async function getQueue(){
                const name = document.getElementById("name").value;
                if(!name) return alert("Enter name");
                const res = await fetch("/get_queue", {
                    method:"POST",
                    headers:{"Content-Type":"application/json"},
                    body: JSON.stringify({name})
                });
                const data = await res.json();
                myNumber = data.queue;
                document.getElementById("result").innerText = "You are #" + myNumber;
            }

            async function updateUI(){
                const res = await fetch("/queue_status");
                const data = await res.json();
                
                // Update Serving Display
                document.getElementById("servingDisplay").innerText = data.serving ? 
                    "#" + data.serving.number + " - " + data.serving.name : "Waiting for Staff...";
                
                // Check if MY turn is "completed" to show feedback
                if (myNumber) {
                    const me = data.all.find(i => i.number === myNumber);
                    if (me && me.status === 'completed') {
                        document.getElementById("feedbackOverlay").style.display = "flex";
                    }
                }
            }

            async function submitFeedback(){
                const rating = document.getElementById("rating").value;
                const comment = document.getElementById("comment").value;
                await fetch("/submit_feedback", {
                    method:"POST",
                    headers:{"Content-Type":"application/json"},
                    body: JSON.stringify({rating, comment})
                });
                alert("Thank you!");
                location.reload(); // Reset for next person
            }

            setInterval(updateUI, 3000);
        </script>
    </body>
    </html>
    """)

@app.route("/staff")
def staff_view():
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head><title>Staff Dashboard</title>""" + BASE_STYLE + """</head>
    <body>
        <h1>Staff Control</h1>
        <div class="card">
            <h2 id="servingTitle">Serving: None</h2>
            <div id="timer" style="color:red; font-weight:bold; margin-bottom:10px;"></div>
            <button class="btn-next" onclick="action('next')">NEXT CUSTOMER</button>
            <button class="btn-idle" onclick="action('idle')">MARK IDLE (NO SHOW)</button>
        </div>

        <div class="card">
            <h3>Recent Feedbacks</h3>
            <div id="feedbackList" style="font-size:12px; text-align:left;"></div>
        </div>

        <script>
            let timerSeconds = 60;
            let interval;

            async function action(type){
                await fetch("/staff_action", {
                    method:"POST",
                    headers:{"Content-Type":"application/json"},
                    body: JSON.stringify({action: type})
                });
                if(type === 'next') resetTimer();
                updateStaffUI();
            }

            function resetTimer(){
                clearInterval(interval);
                timerSeconds = 60;
                interval = setInterval(() => {
                    timerSeconds--;
                    document.getElementById("timer").innerText = "Auto-Idle in: " + timerSeconds + "s";
                    if(timerSeconds <= 0) {
                        clearInterval(interval);
                        action('idle');
                    }
                }, 1000);
            }

            async function updateStaffUI(){
                const res = await fetch("/queue_status");
                const data = await res.json();
                document.getElementById("servingTitle").innerText = data.serving ? 
                    "Serving: #" + data.serving.number + " " + data.serving.name : "Ready for next";
                
                // Load Feedbacks
                const fRes = await fetch("/get_all_feedback");
                const fData = await fRes.json();
                document.getElementById("feedbackList").innerHTML = fData.map(f => 
                    `<p>⭐ ${f.rating}/5 - ${f.comment}</p>`).join("");
            }
            setInterval(updateStaffUI, 5000);
        </script>
    </body>
    </html>
    """)

# --- BACKEND API ---

@app.route("/get_queue", methods=["POST"])
def get_queue():
    global counter
    name = request.json.get("name")
    new_entry = {"name": name, "number": counter, "status": "waiting"}
    queue.append(new_entry)
    counter += 1
    return jsonify({"queue": counter - 1})

@app.route("/queue_status")
def queue_status():
    serving = next((x for x in queue if x["status"] == "serving"), None)
    return jsonify({"serving": serving, "all": queue})

@app.route("/staff_action", methods=["POST"])
def staff_action():
    act = request.json.get("action")
    current = next((x for x in queue if x["status"] == "serving"), None)

    if current:
        current["status"] = "completed" if act == "next" else "idle"

    # Call the next person in line
    nxt = next((x for x in queue if x["status"] == "waiting"), None)
    if nxt: nxt["status"] = "serving"
    
    return jsonify({"success": True})

@app.route("/submit_feedback", methods=["POST"])
def submit_feedback():
    feedbacks.append(request.json)
    return jsonify({"success": True})

@app.route("/get_all_feedback")
def get_all_feedback():
    return jsonify(feedbacks)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
