from flask import Flask, request, jsonify

app = Flask(__name__)

queue = []
counter = 1

@app.route("/")
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
    <title>Smart Queue System</title>

    <!-- Mobile Responsive -->
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <!-- PWA Manifest -->
    <link rel="manifest" href="/manifest.json">

    <style>
        body{
            font-family: Arial;
            text-align:center;
            margin-top:40px;
            padding:20px;
            background:#f4f6f9;
        }

        h1{
            color:#2c3e50;
        }

        input{
            padding:12px;
            width:80%;
            max-width:300px;
            font-size:16px;
            margin-bottom:10px;
        }

        button{
            padding:12px 20px;
            font-size:16px;
            background:#3498db;
            color:white;
            border:none;
            border-radius:5px;
            cursor:pointer;
        }

        button:hover{
            background:#2980b9;
        }

        ul{
            list-style:none;
            padding:0;
        }

        li{
            background:white;
            margin:8px auto;
            padding:10px;
            max-width:300px;
            border-radius:5px;
            box-shadow:0 2px 5px rgba(0,0,0,0.1);
        }
    </style>
</head>
    <body style="text-align:center; font-family:Arial; margin-top:50px;">

        <h1>Smart Queue System</h1>

        <input id="name" placeholder="Enter your name">
        <button onclick="getQueue()">Get Queue Number</button>

        <h2 id="result"></h2>

        <h3>Current Queue</h3>
        <ul id="queueList"></ul>

        <script>
        async function getQueue(){
            const name = document.getElementById("name").value;

            if(name === ""){
                alert("Enter your name");
                return;
            }

            const response = await fetch("/get_queue", {
                method:"POST",
                headers:{
                    "Content-Type":"application/json"
                },
                body: JSON.stringify({name:name})
            });

            const data = await response.json();

            document.getElementById("result").innerText =
                "Your Queue Number: " + data.queue;

            loadQueue();
        }

        async function loadQueue(){
            const response = await fetch("/queue");
            const data = await response.json();

            const list = document.getElementById("queueList");
            list.innerHTML = "";

            data.forEach(item => {
                const li = document.createElement("li");
                li.innerText = item.name + " - #" + item.number;
                list.appendChild(li);
            });
        }

        loadQueue();
        </script>

    </body>
    </html>
    """

@app.route("/get_queue", methods=["POST"])
def get_queue():
    global counter

    data = request.get_json()
    name = data["name"]

    queue.append({"name": name, "number": counter})

    counter += 1

    return jsonify({"queue": counter - 1})

@app.route("/queue")
def get_full_queue():
    return jsonify(queue)

@app.route("/manifest.json")
def manifest():
    return {
        "name": "Smart Queue System",
        "short_name": "SmartQueue",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#ffffff",
        "theme_color": "#3498db",
        "icons": [
            {
                "src": "https://cdn-icons-png.flaticon.com/512/1828/1828884.png",
                "sizes": "192x192",
                "type": "image/png"
            }
        ]
    }

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
