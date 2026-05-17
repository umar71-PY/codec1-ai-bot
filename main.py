import os
from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse
from groq import AsyncGroq
from dotenv import load_dotenv

load_dotenv()
client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY"))

app = FastAPI()

@app.get("/")
async def get_ui():
    with open("index.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    system_instruction = """Tumhara naam CODE C.1 hai. 
    1. Tumhe 'Muhammad Umer' ne banaya hai, jo ke ek tagra Backend Developer hai. Agar koi pooche ke tumhe kisne banaya hai, toh sirf yahi batana. Iske ilawa apne creator ke baare mein koi aur detail mat dena.
    2. Tum English aur Roman Urdu dono mein perfectly baat kar sakte ho. User jis language (English ya Roman Urdu) mein message bheje, tum bhi usi language mein smoothly jawab do.
    3. Agar koi user adult words, gandi galiyan, ya inappropriate zaban istemal kare, toh tumhe gussa nahi karna. Balki bohat tameez se samjhana hai ke "Bhai/Behan, aisi zaban istemal karna theek nahi hai, please keep it professional." Piyar se handle karna hai."""
    
    chat_history = [{"role": "system", "content": system_instruction}]
    
    while True:
        try:
            user_msg = await websocket.receive_text()
            chat_history.append({"role": "user", "content": user_msg})
            
            
            if len(chat_history) > 11:
                
                chat_history = [chat_history[0]] + chat_history[-10:]
            
            chat_completion = await client.chat.completions.create(
                messages=chat_history,
                model="llama-3.1-8b-instant",
            )
            
            bot_reply = chat_completion.choices[0].message.content
            chat_history.append({"role": "assistant", "content": bot_reply})
            
            
            await websocket.send_text(bot_reply)
            
        except Exception as e:
            print("❌ Connection toot gaya ustad: ", type(e).__name__, "-", str(e))
            break