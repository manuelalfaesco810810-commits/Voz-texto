from datetime import datetime
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
app.py
HISTORIAL_LECTURAS = []

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Lector de Voz Masculina - Móvil</title>
  <style>
    :root {
      --bg: #0f172a;
      --card: #1e293b;
      --text: #f8fafc;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --accent-dark: #0284c7;
      --danger: #ef4444;
      --border: #334155;
    }

    * {
      box-sizing: border-box;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }

    body {
      margin: 0;
      padding: 16px;
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
      display: flex;
      justify-content: center;
    }

    .app {
      width: 100%;
      max-width: 520px;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 18px;
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35);
      align-self: flex-start;
    }

    h1 {
      margin: 0 0 6px;
      font-size: 1.25rem;
    }

    .sub {
      margin: 0 0 16px;
      color: var(--muted);
      font-size: 0.9rem;
    }

    label {
      display: block;
      font-size: 0.85rem;
      color: var(--muted);
      margin-bottom: 6px;
      margin-top: 12px;
    }

    textarea, select {
      width: 100%;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: #0f172a;
      color: var(--text);
      padding: 12px;
      font-size: 1rem;
    }

    textarea {
      min-height: 140px;
      resize: vertical;
      line-height: 1.45;
    }

    .row {
      display: flex;
      gap: 10px;
      margin-top: 16px;
    }

    button {
      flex: 1;
      padding: 13px 14px;
      border: none;
      border-radius: 10px;
      font-size: 1rem;
      font-weight: 600;
      cursor: pointer;
    }

    .btn-play {
      background: var(--accent);
      color: #082f49;
    }

    .btn-play:active {
      background: var(--accent-dark);
      color: #fff;
    }

    .btn-stop {
      background: var(--danger);
      color: #fff;
      max-width: 120px;
    }

    .btn-clear {
      background: #334155;
      color: var(--text);
      max-width: 110px;
    }

    .status {
      margin-top: 12px;
      font-size: 0.82rem;
      color: var(--muted);
      min-height: 1.2em;
    }
  </style>
</head>
<body>
  <main class="app">
    <h1>Lector de Voces de Hombre</h1>
    <p class="sub">Escribe tu texto y escúchalo desde tu celular con distintos estilos masculinos.</p>

    <label for="texto">Texto a leer</label>
    <textarea id="texto" placeholder="Escribe aquí lo que quieres escuchar...">Hola, esta es una prueba para escuchar cómo suena este tipo de voz de hombre desde mi celular.</textarea>

    <label for="voz">Voz masculina disponible en tu celular</label>
    <select id="voz"></select>

    <label for="estilo">Estilo de lectura</label>
    <select id="estilo">
      <option value="calmado">Narrador calmado</option>
      <option value="normal" selected>Voz normal</option>
      <option value="dinamico">Locutor dinámico</option>
      <option value="grave">Grave y pausado</option>
    </select>

    <div class="row">
      <button class="btn-play" id="btnLeer" type="button">Leer</button>
      <button class="btn-stop" id="btnDetener" type="button">Detener</button>
      <button class="btn-clear" id="btnLimpiar" type="button">Limpiar</button>
    </div>

    <div class="status" id="estado">Cargando voces del dispositivo...</div>
  </main>

  <script>
    const synth = window.speechSynthesis;
    const selectVoz = document.getElementById("voz");
    const selectEstilo = document.getElementById("estilo");
    const txtArea = document.getElementById("texto");
    const estado = document.getElementById("estado");

    const ESTILOS = {
      calmado:  { rate: 0.88, pitch: 0.82 },
      normal:   { rate: 1.00, pitch: 0.88 },
      dinamico: { rate: 1.18, pitch: 0.94 },
      grave:    { rate: 0.78, pitch: 0.68 }
    };

    const PISTAS_HOMBRE = [
      "male", "man", "hombre", "masculino", "jorge", "diego",
      "carlos", "pablo", "raul", "raúl", "enrique", "daniel",
      "alex", "david", "mark", "fred", "miguel", "antonio", "juan"
    ];

    let vocesFiltradas = [];

    function cargarVoces() {
      if (!synth) {
        estado.textContent = "Tu navegador no soporta síntesis de voz.";
        return;
      }

      const todas = synth.getVoices() || [];
      if (!todas.length) return;

      const candidatas = todas.filter(v => {
        const meta = `${v.name} ${v.voiceURI}`.toLowerCase();
        return PISTAS_HOMBRE.some(p => meta.includes(p));
      });

      vocesFiltradas = candidatas.length ? candidatas : todas;
      selectVoz.innerHTML = "";

      vocesFiltradas.forEach((v, idx) => {
        const opt = document.createElement("option");
        opt.value = idx;
        opt.textContent = `${v.name} (${v.lang})`;
        selectVoz.appendChild(opt);
      });

      estado.textContent = `Voces listas: ${vocesFiltradas.length}`;
    }

    if (synth) {
      cargarVoces();
      if (speechSynthesis.onvoiceschanged !== undefined) {
        speechSynthesis.onvoiceschanged = cargarVoces;
      }
    }

    async function registrarLectura(texto, estilo) {
      try {
        await fetch("/api/log", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ chars: texto.length, estilo })
        });
      } catch (_) {
        // Ignorar errores de red si se usa sin conexión
      }
    }

    document.getElementById("btnLeer").addEventListener("click", () => {
      if (!synth) return;
      const texto = txtArea.value.trim();
      if (!texto) {
        estado.textContent = "Escribe algo antes de reproducir.";
        return;
      }

      synth.cancel();
      const utterance = new SpeechSynthesisUtterance(texto);
      const vozElegida = vocesFiltradas[Number(selectVoz.value)];
      if (vozElegida) {
        utterance.voice = vozElegida;
        utterance.lang = vozElegida.lang;
      } else {
        utterance.lang = "es-MX";
      }

      const cfg = ESTILOS[selectEstilo.value] || ESTILOS.normal;
      utterance.rate = cfg.rate;
      utterance.pitch = cfg.pitch;

      utterance.onstart = () => {
        estado.textContent = "Reproduciendo...";
      };
      utterance.onend = () => {
        estado.textContent = "Lectura finalizada.";
      };
      utterance.onerror = () => {
        estado.textContent = "No se pudo reproducir el audio en este dispositivo.";
      };

      synth.speak(utterance);
      registrarLectura(texto, selectEstilo.value);
    });

    document.getElementById("btnDetener").addEventListener("click", () => {
      if (synth) {
        synth.cancel();
        estado.textContent = "Reproducción detenida.";
      }
    });

    document.getElementById("btnLimpiar").addEventListener("click", () => {
      txtArea.value = "";
      estado.textContent = "Texto limpio.";
    });
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route("/api/log", methods=["POST"])
def log_lectura():
    data = request.get_json(silent=True) or {}
    HISTORIAL_LECTURAS.append({
        "timestamp": datetime.utcnow().isoformat(),
        "estilo": data.get("estilo", "normal"),
        "chars": data.get("chars", 0),
    })
    return jsonify({"ok": True, "total": len(HISTORIAL_LECTURAS)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
