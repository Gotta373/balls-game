import os
import random
import time
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
import uvicorn

app = FastAPI()

# База данных в памяти (сбросится при перезагрузке сервера)
game_state = {
    "players": {}, # {user_id: {"name": str, "bet": int, "last_claim": timestamp}}
    "total_pot": 0,
    "timer": 15,
    "last_winner": None,
    "ball_angle": 0
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <script src="https://telegram.org/js/telegram-web-app.js"></script>
    <style>
        body { background: #0f172a; color: white; font-family: 'Segoe UI', sans-serif; text-align: center; margin: 0; overflow: hidden; }
        .header { padding: 15px; background: #1e293b; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); }
        canvas { margin-top: 20px; border: 4px solid #334155; border-radius: 50%; box-shadow: 0 0 20px rgba(0,136,204,0.3); }
        .controls { padding: 20px; position: fixed; bottom: 0; width: 100%; background: #1e293b; }
        .btn { background: #0088cc; border: none; padding: 12px 24px; color: white; border-radius: 12px; font-weight: bold; width: 80%; font-size: 16px; }
        .stats { display: flex; justify-content: space-around; padding: 10px; font-size: 14px; }
        #timer { font-size: 24px; color: #38bdf8; font-weight: bold; margin: 10px 0; }
    </style>
</head>
<body>
    <div class="header">
        <div id="username">Загрузка...</div>
        <div id="timer">15s</div>
    </div>
    
    <canvas id="arena" width="300" height="300"></canvas>
    
    <div class="controls">
        <div class="stats">
            <div>Баланс: <span id="balance">0</span> TON</div>
            <div>Ставка: <span id="mybet">0</span> TON</div>
        </div>
        <button class="btn" onclick="makeBet()">ПОСТАВИТЬ 1 TON</button>
    </div>

    <script>
        const tg = window.Telegram.WebApp;
        tg.expand();
        const user = tg.initDataUnsafe.user || {first_name: "Игрок", id: 123};
        
        let balance = 0;
        let myBet = 0;
        let timeLeft = 15;

        // Начисление TON (визуальное для примера, на сервере должна быть проверка)
        setInterval(() => {
            balance++;
            document.getElementById('balance').innerText = balance;
        }, 60000);

        function makeBet() {
            if(balance > 0) {
                balance--;
                myBet++;
                document.getElementById('balance').innerText = balance;
                document.getElementById('mybet').innerText = myBet;
            }
        }

        const canvas = document.getElementById('arena');
        const ctx = canvas.getContext('2d');

        function drawArena() {
            ctx.clearRect(0,0,300,300);
            // Рисуем круг
            ctx.beginPath();
            ctx.arc(150, 150, 140, 0, Math.PI*2);
            ctx.fillStyle = '#1e293b';
            ctx.fill();
            ctx.strokeStyle = '#334155';
            ctx.lineWidth = 5;
            ctx.stroke();

            // Рисуем "шарик" (когда таймер 0)
            if(timeLeft <= 2) {
                let angle = Math.random() * Math.PI * 2;
                let x = 150 + Math.cos(angle) * 100;
                let y = 150 + Math.sin(angle) * 100;
                ctx.beginPath();
                ctx.arc(x, y, 10, 0, Math.PI*2);
                ctx.fillStyle = '#38bdf8';
                ctx.fill();
            }
        }

        setInterval(() => {
            if(timeLeft > 0) timeLeft--;
            else timeLeft = 15;
            document.getElementById('timer').innerText = timeLeft + "s";
            drawArena();
        }, 1000);

        document.getElementById('username').innerText = user.first_name;
        drawArena();
    </script>
</body>
</html>
"""

@app.get("/")
async def get_index():
    return HTMLResponse(HTML_TEMPLATE)

if __name__ == "__main__":
    # Порт 8080 стандарт для Render и большинства бесплатных хостингов
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
