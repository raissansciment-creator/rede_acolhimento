
from flask import Flask, render_template, redirect, url_for, session, request, jsonify, flash
from uuid import uuid4
from threading import Lock
from datetime import datetime
import re
import unicodedata
from models import criar_usuario

app = Flask(__name__)
app.secret_key = "troque-esta-chave-por-uma-chave-aleatoria"

salas = {}
lock = Lock()

PALAVRAS_OFENSIVAS = {
   "idiota",
    "imbecil",
    "retardado",
    "burro",
    "lixo",
    "inutil",
    "otario",
    "babaca",
    "palhaco",
    "nojento",
    "ridiculo",
    "desgracado",
    "vagabundo",
    "estupido",
    "cretino",
    "arrombado",
    "fdp",
    "filho da puta",
    "vai se ferrar",
    "vai tomar no cu",
    "cala a boca",
    "seu lixo",
    "ninguem te ama",
    "te odeiam",
    "se mata", 
    "smt",
    "vai se foder",
    "sfd",
    "pqp",
    "puta que pariu",
    "se joga"
}

TERMOS_DE_RISCO = {
    "quero me matar",
    "vou me matar",
    "quero morrer",
    "nao quero mais viver",
    "tirar minha vida",
    "me machucar",
    "me cortar",
    "automutilacao",
    "suicidio",
    "suicida",
    "acabar com tudo",
    "me jogar da ponte",
    "me jogar do predio",
    "me jogar na frente do onibus",
    "me jogar na frente do trem",
    "me jogar na frente do carro",
    "me jogar na frente do caminhão",
    "me jogar no rio",
    "me jogar no mar",
}

TERMOS_SENSIVEIS = {
    "violencia", "abuso", "assedio", "panico",
    "depressao", "ansiedade", "luto",
    "automutilacao", "suicidio"
}


def normalizar(texto):
    texto = texto.lower()

    substituicoes = {
        "0": "o",
        "1": "i",
        "3": "e",
        "4": "a",
        "5": "s",
        "7": "t",
        "@": "a",
        "$": "s"
    }

    for caractere, letra in substituicoes.items():
        texto = texto.replace(caractere, letra)

    texto = unicodedata.normalize("NFD", texto)

    texto = "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )

    texto = re.sub(r"[^a-z\s]", "", texto)
    texto = re.sub(r"\s+", " ", texto)

    return texto.strip()


def contem_termo(texto, termos):
    texto = normalizar(texto)

    for termo in termos:
        termo_normalizado = normalizar(termo)
        padrao = r"(?<!\w)" + re.escape(termo_normalizado) + r"(?!\w)"

        if re.search(padrao, texto):
            return True

    return False


def usuario_id():
    if "anon_id" not in session:
        session["anon_id"] = str(uuid4())[:8]

    return session["anon_id"]


def criar_sala(papel, uid, apelido):
    sala_id = str(uuid4())[:8]

    salas[sala_id] = {
        "estudante": uid if papel == "estudante" else None,
        "estudante_apelido": apelido if papel == "estudante" else None,

        "ouvinte": uid if papel == "ouvinte" else None,
        "ouvinte_apelido": apelido if papel == "ouvinte" else None,

        "mensagens": [],
        "status": "aguardando",
        "criada_em": datetime.utcnow().isoformat()
    }

    return sala_id


@app.get("/")
def inicio():
    return render_template("index.html")


@app.get("/entrar/<papel>")
def entrar(papel):
    if papel not in ("estudante", "ouvinte"):
        return redirect(url_for("inicio"))

    uid = usuario_id()

    usuario = criar_usuario(papel)
    apelido = usuario.apelido

    with lock:

        # ESTUDANTE procura um ouvinte que esteja esperando.
        if papel == "estudante":
            sala_id = next(
                (
                    sid for sid, sala in salas.items()
                    if sala["status"] == "aguardando"
                    and sala["estudante"] is None
                    and sala["ouvinte"] is not None
                ),
                None
            )

            if sala_id is not None:
                salas[sala_id]["estudante"] = uid
                salas[sala_id]["estudante_apelido"] = apelido
                salas[sala_id]["status"] = "ativa"

            else:
                # Se não houver ouvinte, cria uma sala de espera.
                sala_id = criar_sala("estudante", uid, apelido)

        # OUVINTE procura um estudante que esteja esperando.
        else:
            sala_id = next(
                (
                    sid for sid, sala in salas.items()
                    if sala["status"] == "aguardando"
                    and sala["ouvinte"] is None
                    and sala["estudante"] is not None
                ),
                None
            )

            if sala_id is not None:
                salas[sala_id]["ouvinte"] = uid
                salas[sala_id]["ouvinte_apelido"] = apelido
                salas[sala_id]["status"] = "ativa"

            else:
                # Se não houver estudante, cria uma sala de espera.
                sala_id = criar_sala("ouvinte", uid, apelido)

        session["anon_id"] = uid
        session["papel"] = papel
        session["apelido"] = apelido
        session["sala_id"] = sala_id

    return redirect(url_for("espera", sala_id=sala_id))



@app.get("/espera/<sala_id>")
def espera(sala_id):
    uid = usuario_id()

    with lock:
        sala = salas.get(sala_id)

        if not sala or session.get("sala_id") != sala_id:
            flash("Esta sessão não está disponível.")
            return redirect(url_for("inicio"))

        papel = session.get("papel")

        autorizado = (
            papel == "estudante" and sala["estudante"] == uid
        ) or (
            papel == "ouvinte" and sala["ouvinte"] == uid
        )

        if not autorizado:
            flash("Acesso não autorizado.")
            return redirect(url_for("inicio"))

    return render_template(
        "espera.html",
        sala_id=sala_id,
        papel=papel,
        apelido=session.get("apelido")
    )








@app.get("/chat/<sala_id>")
def chat(sala_id):
    uid = usuario_id()

    with lock:
        sala = salas.get(sala_id)

        if not sala or session.get("sala_id") != sala_id:
            flash("Esta sessão não está disponível.")
            return redirect(url_for("inicio"))

        papel = session.get("papel")

        autorizado = (
            papel == "estudante" and sala["estudante"] == uid
        ) or (
            papel == "ouvinte" and sala["ouvinte"] == uid
        )

        if not autorizado:
            flash("Acesso não autorizado.")
            return redirect(url_for("inicio"))

        if sala["status"] == "aguardando":
            return redirect(url_for("espera", sala_id=sala_id))

    return render_template(
        "chat.html",
        sala_id=sala_id,
        papel=papel,
        apelido=session.get("apelido")
    )


@app.get("/api/status/<sala_id>")
def status_sala(sala_id):
    uid = usuario_id()

    with lock:
        sala = salas.get(sala_id)

        if not sala or session.get("sala_id") != sala_id:
            return jsonify({"erro": "Sessão encerrada."}), 404

        papel = session.get("papel")

        autorizado = (
            papel == "estudante" and sala["estudante"] == uid
        ) or (
            papel == "ouvinte" and sala["ouvinte"] == uid
        )

        if not autorizado:
            return jsonify({"erro": "Acesso não autorizado."}), 403

        return jsonify({
            "status": sala["status"],
            "estudante_conectado": sala["estudante"] is not None,
            "ouvinte_conectado": sala["ouvinte"] is not None,
            "conversa_ativa": sala["status"] == "ativa",
            "encerrada": sala["status"] == "encerrada"
        })

@app.get("/api/mensagens/<sala_id>")
def obter_mensagens(sala_id):
    uid = usuario_id()

    try:
        depois = max(0, int(request.args.get("depois", 0)))
    except ValueError:
        depois = 0

    with lock:
        sala = salas.get(sala_id)

        if not sala or session.get("sala_id") != sala_id:
            return jsonify({"erro": "Sessão encerrada."}), 404

        papel = session.get("papel")

        autorizado = (
            papel == "estudante" and sala["estudante"] == uid
        ) or (
            papel == "ouvinte" and sala["ouvinte"] == uid
        )

        if not autorizado:
            return jsonify({"erro": "Acesso não autorizado."}), 403

        return jsonify({
            "mensagens": sala["mensagens"][depois:],
            "total": len(sala["mensagens"]),
            "status": sala["status"]
        })


@app.post("/api/mensagens/<sala_id>")
def enviar_mensagem(sala_id):
    uid = usuario_id()

    dados = request.get_json(silent=True) or {}
    texto = str(dados.get("texto", "")).strip()

    if not texto:
        return jsonify({"erro": "Digite uma mensagem."}), 400

    if len(texto) > 1500:
        return jsonify({
            "erro": "A mensagem deve ter até 1500 caracteres."
        }), 400

    if contem_termo(texto, PALAVRAS_OFENSIVAS):
        return jsonify({
            "erro": "Sua mensagem contém uma expressão ofensiva. Reescreva-a com respeito."
        }), 400

    risco = contem_termo(texto, TERMOS_DE_RISCO)
    sensivel = contem_termo(texto, TERMOS_SENSIVEIS)

    with lock:
        sala = salas.get(sala_id)

        if not sala or session.get("sala_id") != sala_id:
            return jsonify({"erro": "Sessão encerrada."}), 404

        if sala["status"] != "ativa":
            return jsonify({
                "erro": "Aguarde a conexão com o outro participante."
            }), 403

        papel = session.get("papel")

        autorizado = (
            papel == "estudante" and sala["estudante"] == uid
        ) or (
            papel == "ouvinte" and sala["ouvinte"] == uid
        )

        if not autorizado:
            return jsonify({"erro": "Acesso não autorizado."}), 403

        if papel == "estudante":
            apelido = sala.get("estudante_apelido")
        else:
            apelido = sala.get("ouvinte_apelido")

        mensagem = {
            "autor": papel,
            "apelido": apelido or "Participante",
            "texto": texto,
            "hora": datetime.now().strftime("%H:%M"),
            "sensivel": sensivel,
            "risco": risco
        }

        sala["mensagens"].append(mensagem)

        alerta = None

        if risco:
            alerta = (
                "Identificamos uma expressão que pode indicar sofrimento intenso. "
                "Este sistema não substitui ajuda profissional. Você pode conversar "
                "gratuitamente com o CVV pelo telefone 188, 24 horas, ou pelo chat "
                "em cvv.org.br. Se houver perigo imediato, procure um serviço de "
                "emergência ou um adulto de confiança."
            )

    return jsonify({
        "ok": True,
        "alerta": alerta,
        "sensivel": sensivel
    })


@app.post("/encerrar/<sala_id>")
def encerrar(sala_id):
    uid = usuario_id()

    with lock:
        sala = salas.get(sala_id)

        if not sala or session.get("sala_id") != sala_id:
            return redirect(url_for("inicio"))

        papel = session.get("papel")

        autorizado = (
            papel == "estudante" and sala["estudante"] == uid
        ) or (
            papel == "ouvinte" and sala["ouvinte"] == uid
        )

        if autorizado:
            sala["status"] = "encerrada"

    session.pop("sala_id", None)
    session.pop("papel", None)
    session.pop("anon_id", None)
    session.pop("apelido", None)

    flash("Conversa encerrada.")

    return redirect(url_for("inicio"))


if __name__ == "__main__":
    app.run(debug=True)
