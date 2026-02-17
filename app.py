from flask import Flask, request, redirect
from flask_socketio import SocketIO, emit
import random

app = Flask(__name__)
socketio = SocketIO(app)

# Stockage des utilisateurs
users = {}

# Jeu actuel
current_number = random.randint(1, 100)

# =========================
# PAGE LOGIN
# =========================
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        users[username] = password
        return redirect(f"/game?username={username}")

    return '''
    <html>
    <head>
    <title>Game-Site</title>
    <style>
    body{
        margin:0;
        height:100vh;
        display:flex;
        justify-content:center;
        align-items:center;
        background:linear-gradient(270deg,#ff00cc,#3333ff,#00ffee,#ffcc00);
        background-size:800% 800%;
        animation:bg 20s infinite alternate;
        font-family:Arial;
        overflow:hidden;
    }

    @keyframes bg{
        0%{background-position:0% 50%;}
        100%{background-position:100% 50%;}
    }

    .box{
        background:rgba(0,0,0,0.6);
        padding:40px;
        border-radius:20px;
        color:white;
        text-align:center;
        box-shadow:0 0 40px rgba(255,255,255,0.5);
    }

    input{
        display:block;
        margin:10px;
        padding:10px;
        width:200px;
        border-radius:10px;
        border:none;
    }

    button{
        padding:10px 20px;
        border:none;
        border-radius:10px;
        background:white;
        font-weight:bold;
        cursor:pointer;
    }

    .bubble{
        position:absolute;
        bottom:-100px;
        width:40px;
        height:40px;
        background:rgba(255,255,255,0.2);
        border-radius:50%;
        animation:rise 10s infinite;
    }

    @keyframes rise{
        0%{transform:translateY(0);}
        100%{transform:translateY(-120vh);}
    }
    </style>
    </head>
    <body>

    <div class="box">
        <h1>Game-Site</h1>
        <form method="POST">
            <input name="username" placeholder="Identifiant" required>
            <input name="password" type="password" placeholder="Mot de passe" required>
            <button type="submit">Entrer</button>
        </form>
    </div>

    <script>
    for(let i=0;i<30;i++){
        let b=document.createElement("div");
        b.className="bubble";
        b.style.left=Math.random()*100+"%";
        b.style.animationDuration=(5+Math.random()*10)+"s";
        document.body.appendChild(b);
    }
    </script>

    </body>
    </html>
    '''

# =========================
# PAGE GAME
# =========================
@app.route('/game')
def game():

    username = request.args.get("username")

    return f'''
<html>
<head>
<title>Game-Site</title>

<style>

body{{
margin:0;
display:flex;
height:100vh;
font-family:Arial;
background:linear-gradient(270deg,#00c6ff,#0072ff,#ff00cc,#3333ff);
background-size:800% 800%;
animation:bg 20s infinite alternate;
overflow:hidden;
}}

@keyframes bg{{
0%{{background-position:0% 50%;}}
100%{{background-position:100% 50%;}}
}}

#chat{{
width:30%;
background:rgba(0,0,0,0.6);
color:white;
padding:10px;
}}

#messages div{{
background:rgba(255,255,255,0.2);
margin:5px;
padding:5px;
border-radius:5px;
}}

#games{{
flex:1;
color:white;
padding:20px;
}}

.bubble{{
position:absolute;
bottom:-100px;
width:30px;
height:30px;
background:rgba(255,255,255,0.2);
border-radius:50%;
animation:rise 10s infinite;
}}

@keyframes rise{{
0%{{transform:translateY(0);}}
100%{{transform:translateY(-120vh);}}
}}

</style>

</head>

<body>

<div id="chat">
<h3>Chat</h3>
<div id="messages"></div>
<input id="msg">
<button onclick="send()">Envoyer</button>
</div>

<div id="games">

<h1>Bienvenue sur Game-Site {username}</h1>

<h2>Devine le nombre (1-100)</h2>

<input id="guess">
<button onclick="guess()">Tester</button>

<h3 id="result"></h3>

</div>

<script src="https://cdn.socket.io/4.6.1/socket.io.min.js"></script>

<script>

const socket = io();

function send(){{
let m=document.getElementById("msg").value;
socket.emit("msg",{{user:"{username}",msg:m}});
}}

socket.on("msg",data=>{{
let d=document.createElement("div");
d.innerText=data.user+": "+data.msg;
document.getElementById("messages").appendChild(d);

setTimeout(()=>{{
if(d.parentNode)
d.parentNode.removeChild(d);
}},3000);

}});

function guess(){{
let g=document.getElementById("guess").value;
socket.emit("guess",{{user:"{username}",guess:g}});
}}

socket.on("result",data=>{{
document.getElementById("result").innerText=data;
}});

for(let i=0;i<40;i++){{
let b=document.createElement("div");
b.className="bubble";
b.style.left=Math.random()*100+"%";
b.style.animationDuration=(5+Math.random()*10)+"s";
document.body.appendChild(b);
}}

</script>

</body>
</html>
'''

# =========================
# SOCKET CHAT
# =========================
@socketio.on("msg")
def msg(data):
    emit("msg", data, broadcast=True)

# =========================
# SOCKET GAME
# =========================
@socketio.on("guess")
def guess(data):

    global current_number

    g=int(data["guess"])

    if g==current_number:
        current_number=random.randint(1,100)
        emit("result","Bravo, tu as réussi !! Nouveau nombre généré.",broadcast=True)
    else:
        emit("result","Non, tu peux réessayer.",broadcast=True)

# =========================
# START
# =========================
if __name__ == "__main__":
    socketio.run(app, port=5000)