import network
import socket
import time
import gc
import uos
from machine import Pin, UART

AP_SSID     = "IOT_frfr_controls"
AP_IP       = "192.168.4.1"

uart = UART(2, baudrate=115200, tx=17, rx=16)

AUTH_PIN = ""
current_authed_ip = None
last_auth_request_ip = None
ap = None

def send_to_rp2040(cmd):
    uart.write(cmd + "\n")

def ask_rp2040(cmd, timeout=500):
    while uart.any():
        uart.read()
    uart.write(cmd + "\n")
    start = time.ticks_ms()
    response = ""
    while time.ticks_diff(time.ticks_ms(), start) < timeout:
        if uart.any():
            data = uart.read()
            if data:
                response += data.decode()
                if "\n" in response:
                    return response.strip()
        time.sleep_ms(10)
    return ""



def generate_pin():
    raw = uos.urandom(2)
    n = (raw[0] << 8 | raw[1]) % 10000
    return "{:04d}".format(n)

def wifi_up():
    global ap, AUTH_PIN, current_authed_ip, last_auth_request_ip
    AUTH_PIN = ""
    current_authed_ip = None
    last_auth_request_ip = None

    ap = network.WLAN(network.AP_IF)
    ap.active(False)
    time.sleep_ms(200)
    ap.active(True)
    time.sleep_ms(500)
    while not ap.active():
        time.sleep_ms(100)
    ap.config(essid=AP_SSID, authmode=network.AUTH_OPEN)
    ap.ifconfig((AP_IP, "255.255.255.0", AP_IP, AP_IP))
    time.sleep_ms(200)
    send_to_rp2040("PIN:----")
    print("[ESP32] WiFi UP — SSID:", AP_SSID)



def start_dns():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setblocking(False)
    s.bind(("0.0.0.0", 53))
    return s

def handle_dns(s):
    try:
        data, addr = s.recvfrom(512)
    except:
        return
    if len(data) < 12:
        return
    try:
        tid = data[:2]
        flags = b"\x81\x80"
        qdcount = data[4:6]
        ancount = b"\x00\x01"
        nscount = b"\x00\x00"
        arcount = b"\x00\x00"
        q = data[12:]
        i = 0
        while i < len(q) and q[i] != 0:
            i += 1 + q[i]
        question = q[:i+1+4]
        ip_parts = bytes(int(x) for x in AP_IP.split("."))
        answer = b"\xc0\x0c" + b"\x00\x01" + b"\x00\x01" + b"\x00\x00\x00\x3c" + b"\x00\x04" + ip_parts
        resp = tid + flags + qdcount + ancount + nscount + arcount + question + answer
        s.sendto(resp, addr)
    except:
        pass

def send_response(client, body, content_type="text/plain", status="200 OK", extra_headers=""):
    if isinstance(body, str):
        body_bytes = body.encode()
    else:
        body_bytes = body
    response  = "HTTP/1.1 " + status + "\r\n"
    response += "Content-Type: " + content_type + "\r\n"
    response += "Content-Length: " + str(len(body_bytes)) + "\r\n"
    response += "Cache-Control: no-store\r\n"
    response += "Connection: close\r\n"
    if extra_headers:
        response += extra_headers
    response += "\r\n"
    try:
        client.send(response.encode() + body_bytes)
    except:
        pass

def send_redirect(client, location):
    extra = "Location: " + location + "\r\n"
    send_response(client, "Redirecting", status="302 Found", extra_headers=extra)

def parse_request(request):
    try:
        lines = request.split("\r\n")
        if not lines or not lines[0]:
            return None, None, {}
        parts = lines[0].split(" ")
        if len(parts) < 3:
            return None, None, {}
        method, full_path = parts[0], parts[1]
        params = {}
        path = full_path
        if "?" in full_path:
            path, query = full_path.split("?", 1)
            for p in query.split("&"):
                if "=" in p:
                    k, v = p.split("=", 1)
                    params[k] = v
        return method, path, params
    except:
        return None, None, {}

AUTH_PAGE = """<!DOCTYPE html><html><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>French Fries</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka+One&display=swap');
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Fredoka One',sans-serif;background:#0c0804;color:#ffe566;display:flex;align-items:center;justify-content:center;min-height:100vh;overflow:hidden;position:relative}
.bg{position:fixed;inset:0;z-index:0;overflow:hidden}
.fry{position:absolute;width:8px;border-radius:4px;background:linear-gradient(180deg,#ffe566 0%,#e6b800 60%,#cc8800 100%);opacity:0;animation:fall linear infinite;box-shadow:0 0 6px rgba(255,229,102,0.3)}
@keyframes fall{0%{transform:translateY(-60px) rotate(var(--r));opacity:0}10%{opacity:0.25}90%{opacity:0.2}100%{transform:translateY(110vh) rotate(calc(var(--r) + 40deg));opacity:0}}
.box{position:relative;z-index:1;background:rgba(20,12,4,0.92);border:3px solid #cc2200;padding:35px 30px;border-radius:16px;text-align:center;max-width:340px;width:92%;box-shadow:0 0 60px rgba(204,34,0,0.2),0 0 120px rgba(255,229,102,0.05);backdrop-filter:blur(8px)}
h1{color:#ffe566;font-size:36px;letter-spacing:3px;margin-bottom:2px;text-shadow:0 0 20px rgba(255,229,102,0.4),0 2px 0 #cc8800}
.fry-icon{font-size:40px;margin-bottom:10px}
p{color:#aa8844;font-size:13px;margin-bottom:20px;font-family:monospace}
input{width:100%;padding:16px;font-size:28px;text-align:center;letter-spacing:10px;background:#0c0804;color:#ffe566;border:2px solid #3d2200;border-radius:8px;margin-bottom:15px;font-family:'Fredoka One',sans-serif;outline:none;transition:all .3s}
input:focus{border-color:#ffe566;box-shadow:0 0 20px rgba(255,229,102,0.2)}
button{width:100%;padding:16px;background:linear-gradient(135deg,#cc2200,#e63300);border:none;color:#ffe566;font-size:16px;letter-spacing:4px;cursor:pointer;border-radius:8px;font-family:'Fredoka One',sans-serif;transition:all .2s;text-shadow:0 1px 2px rgba(0,0,0,0.3)}
button:hover{transform:translateY(-2px);box-shadow:0 6px 25px rgba(204,34,0,0.4)}
button:active{transform:translateY(0)}
.err{color:#ff4433;font-size:12px;margin-top:12px;min-height:16px;font-family:monospace}
.bottom-tag{margin-top:18px;font-size:10px;color:#3d2200;letter-spacing:3px;font-family:monospace}
</style></head><body>
<div class="bg" id="bgfry"></div>
<div class="box">
<div class="fry-icon">&#127839;</div>
<h1>FRENCH FRIES</h1>
<p>Enter the 4-digit PIN on the device OLED</p>
<form method="GET" action="/auth_check">
<input type="text" name="pin" maxlength="4" pattern="[0-9]{4}" inputmode="numeric" autofocus required placeholder="- - - -">
<button type="submit">&#127839; UNLOCK &#127839;</button>
</form>
<div class="err">__ERR__</div>
<div class="bottom-tag">SHRIKE-LITE SIGNAL GENERATOR</div>
</div>
<script>
var c=document.getElementById("bgfry");
var h="";
for(var i=0;i<50;i++){
  var l=20+Math.random()*50;
  var x=Math.random()*100;
  var d=3+Math.random()*6;
  var dl=Math.random()*8;
  var r=-30+Math.random()*60;
  h+='<div class="fry" style="left:'+x+'%;height:'+l+'px;animation-duration:'+d+'s;animation-delay:'+dl+'s;--r:'+r+'deg"></div>';
}
c.innerHTML=h;
</script>
</body></html>"""

INDEX_PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>French Fries | Signal Master</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka+One&family=JetBrains+Mono:wght@400;700&display=swap');
:root{--bg:#0c0804;--panel:#140e06;--panel2:#1a1208;--border:#2d1f0a;--gold:#ffe566;--red:#cc2200;--red2:#e63300;--green:#66cc00;--dim:#886633;--bright:#fff0c0;--ketchup:#ff3311}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'JetBrains Mono',monospace;background:var(--bg);color:var(--bright);min-height:100vh;padding:15px;background-image:radial-gradient(ellipse at 50% 0%,rgba(255,229,102,0.03) 0%,transparent 60%)}
.container{max-width:900px;margin:auto}
header{text-align:center;margin-bottom:20px;padding-bottom:18px;position:relative}
header::after{content:'';position:absolute;bottom:0;left:50%;transform:translateX(-50%);width:200px;height:3px;background:linear-gradient(90deg,transparent,var(--red),var(--gold),var(--red),transparent);border-radius:2px}
.logo{font-family:'Fredoka One',sans-serif;color:var(--gold);font-size:32px;letter-spacing:3px;text-shadow:0 0 20px rgba(255,229,102,0.3),0 2px 0 #cc8800}
.logo-fry{font-size:28px;vertical-align:middle}
header p{color:var(--dim);font-size:11px;margin-top:10px;letter-spacing:3px}
.grid{display:grid;gap:15px;grid-template-columns:1fr 1fr}
.panel{background:var(--panel);border:1px solid var(--border);padding:18px;border-radius:8px;position:relative;overflow:hidden}
.panel::before{content:'';position:absolute;top:0;left:0;right:0;height:2px;background:linear-gradient(90deg,var(--red),var(--gold),var(--red));opacity:0.4}
.full{grid-column:span 2}
.status{display:flex;justify-content:space-between;align-items:center;background:rgba(255,229,102,0.02);padding:12px;border:1px solid var(--border);border-radius:6px}
.dot{width:12px;height:12px;background:#222;border-radius:50%;margin-right:10px;transition:all .3s}
.dot.on{background:var(--green);box-shadow:0 0 15px var(--green)}
.dot.err{background:var(--ketchup);box-shadow:0 0 15px var(--ketchup)}
label{display:block;margin-top:12px;margin-bottom:6px;color:var(--dim);font-size:10px;letter-spacing:2px}
.cg{display:flex;gap:10px;align-items:center}
input[type=range]{flex:1;height:6px;background:#1a1208;border-radius:3px;accent-color:var(--gold);cursor:pointer}
input[type=number]{width:100px;padding:8px;background:var(--bg);color:var(--gold);border:1px solid var(--border);font-family:inherit;border-radius:6px;text-align:center;font-size:13px;transition:border-color .2s}
input[type=number]:focus{border-color:var(--gold);outline:none;box-shadow:0 0 10px rgba(255,229,102,0.15)}
.waves{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-top:12px}
.wo{padding:12px;border:2px solid var(--border);cursor:pointer;text-align:center;border-radius:6px;font-size:12px;color:var(--dim);transition:all .2s}
.wo:hover{border-color:var(--dim);background:rgba(255,229,102,0.03)}
.wo.sel{border-color:var(--gold);background:rgba(255,229,102,0.08);color:var(--gold)}
.wo svg path{stroke:var(--dim);stroke-width:2;fill:none;transition:all .2s}
.wo.sel svg path{stroke:var(--gold);stroke-width:3}
.duty-block{margin-top:18px;padding-top:15px;border-top:1px dashed var(--border);display:none}
.duty-block.show{display:block}
.tele{display:flex;justify-content:space-around;margin-top:12px;text-align:center;flex-wrap:wrap;gap:10px}
.tcell{min-width:70px}
.tv{font-size:22px;color:var(--gold);font-family:'Fredoka One',sans-serif}
#toast{position:fixed;bottom:20px;right:20px;padding:12px 20px;border-radius:6px;font-size:12px;opacity:0;transition:opacity .3s;pointer-events:none}
#toast.show{opacity:1}
#toast.ok{background:rgba(102,204,0,0.15);border:1px solid var(--green);color:var(--green)}
#toast.err{background:rgba(255,51,17,0.15);border:1px solid var(--ketchup);color:var(--ketchup)}
.kicked{position:fixed;inset:0;background:rgba(12,8,4,0.95);display:none;align-items:center;justify-content:center;z-index:999}
.kicked.show{display:flex}
.kicked-box{background:var(--panel);border:2px solid var(--ketchup);padding:30px;border-radius:10px;text-align:center;max-width:320px}
.kicked-box h2{color:var(--ketchup);margin-bottom:12px;letter-spacing:2px;font-family:'Fredoka One',sans-serif}
.kicked-box p{color:var(--dim);font-size:13px}
@media(max-width:768px){.grid{grid-template-columns:1fr}.full{grid-column:span 1}}
</style></head><body>
<div id="toast"></div>
<div id="kicked" class="kicked"><div class="kicked-box"><h2>SESSION ENDED</h2><p>Another device has taken control, or the device switched to LOCAL mode. Reload to retry.</p></div></div>
<div class="container">
<header>
<div class="logo"><span class="logo-fry">&#127839;</span> FRENCH FRIES <span class="logo-fry">&#127839;</span></div>
<p>FUNCTION GENERATOR CONTROLLER</p>
</header>
<div class="grid">
<div class="panel full"><div class="status"><div style="display:flex;align-items:center"><span id="si" class="dot"></span><span id="st" style="color:var(--dim)">SYNCING</span></div><span style="color:#3d2200;font-size:10px">V2.0</span></div></div>
<div class="panel">
<label>FREQUENCY (Hz) &nbsp; 0 - 200000</label>
<div class="cg"><input type="range" id="fS" min="0" max="200000" step="1" value="1000"><input type="number" id="fN" min="0" max="200000" step="1" value="1000"></div>
<label style="margin-top:20px">WAVEFORM TYPE</label>
<div class="waves">
<div class="wo sel" onclick="selW(this,0)"><svg width="80" height="30"><path d="M0 15 C10 0 20 30 30 15 C40 0 50 30 60 15 C70 0 80 30 90 15"/></svg><div>SINE</div></div>
<div class="wo" onclick="selW(this,1)"><svg width="80" height="30"><path d="M0,25 L0,5 L40,5 L40,25 L80,25"/></svg><div>SQUARE</div></div>
<div class="wo" onclick="selW(this,2)"><svg width="80" height="30"><path d="M0,25 L40,5 L80,25"/></svg><div>TRIANGLE</div></div>
<div class="wo" onclick="selW(this,3)"><svg width="80" height="30"><path d="M0,25 L0,5 L40,25 L40,5 L80,25"/></svg><div>RAMP</div></div>
</div>
<div id="dutyBlock" class="duty-block">
<label>DUTY CYCLE (%) &nbsp; 1 - 99</label>
<div class="cg"><input type="range" id="dS" min="1" max="99" step="1" value="50"><input type="number" id="dN" min="1" max="99" step="1" value="50"></div>
</div></div>
<div class="panel">
<label>PEAK TO PEAK VOLTAGE (V) &nbsp; 0 - 20</label>
<div class="cg"><input type="range" id="aS" min="0" max="20" step="0.1" value="0.0"><input type="number" id="aN" min="0" max="20" step="0.1" value="0.0"></div>
<label style="margin-top:18px">DC OFFSET (V) &nbsp; -5 to +5</label>
<div class="cg"><input type="range" id="oS" min="-5" max="5" step="0.1" value="0"><input type="number" id="oN" min="-5" max="5" step="0.1" value="0"></div>
<div style="margin-top:25px;border-top:1px dashed var(--border);padding-top:15px">
<label>LIVE TELEMETRY</label>
<div class="tele">
<div class="tcell"><div style="font-size:10px;color:var(--dim)">FREQ (Hz)</div><div class="tv" id="tf">---</div></div>
<div class="tcell"><div style="font-size:10px;color:var(--dim)">VPP (V)</div><div class="tv" id="ta">--.-</div></div>
<div class="tcell"><div style="font-size:10px;color:var(--dim)">OFFSET (V)</div><div class="tv" id="to">--.-</div></div>
<div class="tcell"><div style="font-size:10px;color:var(--dim)">DUTY (%)</div><div class="tv" id="td">--</div></div>
</div></div></div></div></div>
<script>
let connErr=false,waveType=0,freq=1000,amp=0.0,offset=0,duty=50,initialized=false,kicked=false;
const fS=document.getElementById("fS"),fN=document.getElementById("fN"),aS=document.getElementById("aS"),aN=document.getElementById("aN"),oS=document.getElementById("oS"),oN=document.getElementById("oN"),dS=document.getElementById("dS"),dN=document.getElementById("dN"),si=document.getElementById("si"),st=document.getElementById("st"),dutyBlock=document.getElementById("dutyBlock"),kickedEl=document.getElementById("kicked");
async function s(u){const r=await fetch(u);if(r.status===401){showKicked();throw new Error("kicked")}if(!r.ok)throw new Error("HTTP "+r.status);return r}
function showKicked(){kicked=true;kickedEl.classList.add("show")}
let tFreq=null,tAmp=null,tOff=null,tDuty=null;
function pushFreq(){if(!initialized||kicked)return;clearTimeout(tFreq);tFreq=setTimeout(()=>{tFreq=null;s(`/set_freq?val=${freq}`).then(clearErr).catch(flagErr)},150)}
function pushAmp(){if(!initialized||kicked)return;clearTimeout(tAmp);tAmp=setTimeout(()=>{tAmp=null;s(`/set_amp?val=${amp.toFixed(1)}`).then(clearErr).catch(flagErr)},150)}
function pushOff(){if(!initialized||kicked)return;clearTimeout(tOff);tOff=setTimeout(()=>{tOff=null;s(`/set_offset?val=${offset.toFixed(1)}`).then(clearErr).catch(flagErr)},150)}
function pushDuty(){if(!initialized||kicked)return;clearTimeout(tDuty);tDuty=setTimeout(()=>{tDuty=null;s(`/set_duty?val=${duty}`).then(clearErr).catch(flagErr)},150)}
function pushWave(){if(!initialized||kicked)return;s(`/set_wave?type=${waveType}`).then(clearErr).catch(flagErr)}
function flagErr(e){if(e&&e.message==="kicked")return;connErr=true;upd();toast("CONNECTION ERROR","err")}
function clearErr(){if(connErr){connErr=false;upd()}}
fS.oninput=()=>{freq=parseInt(fS.value)||0;fN.value=freq;pushFreq()};
fN.oninput=()=>{freq=parseInt(fN.value)||0;fS.value=freq;pushFreq()};
aS.oninput=()=>{amp=parseFloat(aS.value)||0;amp=Math.round(amp*10)/10;aN.value=amp.toFixed(1);pushAmp()};
aN.oninput=()=>{amp=parseFloat(aN.value)||0;amp=Math.round(amp*10)/10;aS.value=amp;pushAmp()};
oS.oninput=()=>{offset=parseFloat(oS.value)||0;offset=Math.round(offset*10)/10;oN.value=offset.toFixed(1);pushOff()};
oN.oninput=()=>{offset=parseFloat(oN.value)||0;offset=Math.round(offset*10)/10;oS.value=offset;pushOff()};
dS.oninput=()=>{duty=parseInt(dS.value)||50;dN.value=duty;pushDuty()};
dN.oninput=()=>{duty=parseInt(dN.value)||50;dS.value=duty;pushDuty()};
function selW(el,t){waveType=t;document.querySelectorAll(".wo").forEach(x=>x.classList.remove("sel"));el.classList.add("sel");if(t===1){dutyBlock.classList.add("show")}else{dutyBlock.classList.remove("show")}pushWave()}
function upd(){si.classList.remove("on","err");if(connErr){si.classList.add("err");st.textContent="CONNECTION ERROR";st.style.color="var(--ketchup)"}else if(initialized){si.classList.add("on");st.textContent="SIGNAL ACTIVE";st.style.color="var(--green)"}else{st.textContent="SYNCING";st.style.color="var(--dim)"}}
let tt=null;function toast(m,t){const x=document.getElementById("toast");x.textContent=m;x.className="show "+t;clearTimeout(tt);tt=setTimeout(()=>{x.className=""},2000)}
function applyState(d){if(d.freq!==undefined&&!tFreq){freq=Math.round(d.freq);fS.value=freq;fN.value=freq}if(d.amp!==undefined&&!tAmp){amp=Math.round(d.amp*10)/10;aS.value=amp;aN.value=amp.toFixed(1)}if(d.offset!==undefined&&!tOff){offset=Math.round(d.offset*10)/10;oS.value=offset;oN.value=offset.toFixed(1)}if(d.duty!==undefined&&!tDuty){duty=Math.round(d.duty);dS.value=duty;dN.value=duty}if(d.wave!==undefined){waveType=d.wave;document.querySelectorAll(".wo").forEach((x,i)=>{if(i===waveType)x.classList.add("sel");else x.classList.remove("sel")});if(waveType===1){dutyBlock.classList.add("show")}else{dutyBlock.classList.remove("show")}}}
setInterval(()=>{
  if(kicked)return;
  fetch("/values").then(r=>{
    if(r.status===401){showKicked();throw new Error("kicked")}
    if(!r.ok)throw 0;
    return r.json();
  }).then(d=>{
    document.getElementById("tf").textContent=d.freq!==undefined?Math.round(d.freq):"---";
    document.getElementById("ta").textContent=d.amp!==undefined?d.amp.toFixed(1):"--.-";
    document.getElementById("to").textContent=d.offset!==undefined?d.offset.toFixed(1):"--.-";
    document.getElementById("td").textContent=d.duty!==undefined?Math.round(d.duty):"--";
    applyState(d);
    if(!initialized){initialized=true;upd();toast("CONNECTED","ok")}
    clearErr();
  }).catch((e)=>{
    if(e&&e.message==="kicked")return;
    document.getElementById("tf").textContent="---";
    document.getElementById("ta").textContent="--.-";
    document.getElementById("to").textContent="--.-";
    document.getElementById("td").textContent="--";
    if(!connErr){flagErr()}
  });
},500);
upd();
</script></body></html>"""

def handle_freq(client, params):
    if "val" in params:
        send_to_rp2040("FREQ:" + params["val"])
        send_response(client, "ok")
    else:
        send_response(client, "missing val", status="400 Bad Request")

def handle_amp(client, params):
    if "val" in params:
        send_to_rp2040("AMP:" + params["val"])
        send_response(client, "ok")
    else:
        send_response(client, "missing val", status="400 Bad Request")

def handle_offset(client, params):
    if "val" in params:
        send_to_rp2040("OFF:" + params["val"])
        send_response(client, "ok")
    else:
        send_response(client, "missing val", status="400 Bad Request")

def handle_wave(client, params):
    if "type" in params:
        send_to_rp2040("WAVE:" + params["type"])
        send_response(client, "ok")
    else:
        send_response(client, "missing type", status="400 Bad Request")

def handle_duty(client, params):
    if "val" in params:
        send_to_rp2040("DUTY:" + params["val"])
        send_response(client, "ok")
    else:
        send_response(client, "missing val", status="400 Bad Request")

def handle_values(client, params):
    resp = ask_rp2040("VALUES")
    if resp:
        send_response(client, resp, "application/json")
    else:
        send_response(client, '{"error":"no response"}', "application/json")

def handle_index(client, params):
    send_response(client, INDEX_PAGE, "text/html")

protected_routes = {
    "/":           handle_index,
    "/set_freq":   handle_freq,
    "/set_amp":    handle_amp,
    "/set_offset": handle_offset,
    "/set_wave":   handle_wave,
    "/set_duty":   handle_duty,
    "/values":     handle_values,
}

def handle_http(client, addr):
    global current_authed_ip, AUTH_PIN, last_auth_request_ip
    try:
        request = client.recv(2048).decode()
    except:
        return
    method, path, params = parse_request(request)
    if path is None:
        send_response(client, "Bad Request", status="400 Bad Request")
        return
    client_ip = addr[0]

    if path == "/auth_check":
        pin = params.get("pin", "")
        if pin == AUTH_PIN and AUTH_PIN != "":
            if current_authed_ip and current_authed_ip != client_ip:
                print("[ESP32] Control transferred:", current_authed_ip, "->", client_ip)
            current_authed_ip = client_ip
            AUTH_PIN = ""
            last_auth_request_ip = None
            send_to_rp2040("PIN:----")
            send_redirect(client, "http://" + AP_IP + "/")
        else:
            page = AUTH_PAGE.replace("__ERR__", "Wrong PIN, try again")
            send_response(client, page, "text/html")
        return

    if path == "/auth":
        if client_ip != last_auth_request_ip or AUTH_PIN == "":
            AUTH_PIN = generate_pin()
            last_auth_request_ip = client_ip
            send_to_rp2040("PIN:" + AUTH_PIN)
            print("[ESP32] New auth attempt from", client_ip, "PIN:", AUTH_PIN)
        page = AUTH_PAGE.replace("__ERR__", "")
        send_response(client, page, "text/html")
        return

    if path in protected_routes:
        if current_authed_ip is None:
            send_redirect(client, "http://" + AP_IP + "/auth")
            return
        if client_ip != current_authed_ip:
            send_response(client, "session taken", status="401 Unauthorized")
            return
        protected_routes[path](client, params)
        return

    if current_authed_ip == client_ip:
        send_redirect(client, "http://" + AP_IP + "/")
    else:
        send_redirect(client, "http://" + AP_IP + "/auth")

def main():
    print("IOT_frfr_controls ESP32 booting...")

    wifi_up()

    dns = start_dns()
    addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
    http = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    http.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    http.bind(addr)
    http.listen(5)
    http.setblocking(False)
    print("HTTP + DNS sockets ready, WiFi always on")

    while True:
        handle_dns(dns)
        try:
            client, caddr = http.accept()
            try:
                handle_http(client, caddr)
            except Exception as e:
                print("http err:", e)
            client.close()
        except OSError:
            pass
        time.sleep_ms(5)
        gc.collect()

main()
