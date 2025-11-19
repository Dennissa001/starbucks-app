# app.py - Bienestar Starbucks (Streamlit single-file)
import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime
import matplotlib.pyplot as plt
import random
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
import io

# ---------- utils: leer/escribir JSON ----------
def load_json(fname, default):
    if not os.path.exists(fname):
        with open(fname, 'w', encoding='utf-8') as f:
            json.dump(default, f, indent=2, ensure_ascii=False)
        return default
    with open(fname, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(fname, data):
    with open(fname, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# Archivos (mismo folder)
USUARIOS_F = 'usuarios.json'
PEDIDOS_F = 'pedidos.json'
EMOCIONES_F = 'emociones.json'
PRODUCTOS_F = 'productos.json'
PUNTOS_F = 'puntos.json'

# Inicializar si falta
usuarios = load_json(USUARIOS_F, [])
pedidos = load_json(PEDIDOS_F, [])
emociones = load_json(EMOCIONES_F, [])
productos = load_json(PRODUCTOS_F, [])
puntos = load_json(PUNTOS_F, {})

# ---------- Helper de usuarios ----------
def autenticar(usuario, password):
    for u in usuarios:
        if u['usuario'] == usuario and u['password'] == password:
            return u
    return None

def usuario_por_id(uid):
    for u in usuarios:
        if u.get('id') == uid:
            return u
    return None

def sumar_puntos(usuario_id, pts, motivo=""):
    global puntos
    key = str(usuario_id)
    puntos[key] = puntos.get(key, 0) + int(pts)
    save_json(PUNTOS_F, puntos)

# ---------- UI común ----------
st.set_page_config(layout="wide", page_title="Bienestar Starbucks - PRO", page_icon="☕🎄")
st.markdown("<style> .stButton>button {border-radius:10px} </style>", unsafe_allow_html=True)

st.markdown("""
<div style="background:linear-gradient(90deg,#c8f7e2,#fff5f7); padding:12px; border-radius:8px; text-align:center;">
  <h1 style="color:#2e8b57; margin:0;">🎀 Bienestar Starbucks - PRO (Cute Holiday) 🎀</h1>
  <div style="color:#b85a88;">Frase: <em>“Respira, sonríe y avanza — cada pequeño paso cuenta.”</em></div>
</div>
""", unsafe_allow_html=True)

if 'user' not in st.session_state:
    st.session_state['user'] = None

# ---------- LOGIN / REGISTER ----------
with st.sidebar:
    st.header("Acceso")
    if st.session_state['user'] is None:
        usuario_input = st.text_input("Usuario")
        clave_input = st.text_input("Contraseña", type="password")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Iniciar sesión"):
                u = autenticar(usuario_input.strip(), clave_input.strip())
                if u:
                    st.session_state['user'] = u
                    st.experimental_rerun()
                else:
                    st.error("Credenciales incorrectas")
        with col2:
            if st.button("Crear cuenta"):
                st.session_state['reg'] = True
                st.experimental_rerun()

        if st.session_state.get('reg'):
            st.subheader("Crear cuenta")
            with st.form("registro_form"):
                nombre = st.text_input("Nombre")
                edad = st.number_input("Edad", min_value=0, max_value=100, value=18)
                puesto = st.selectbox("Puesto", ["Barista","Cajero","Supervisor","Admin"])
                sede = st.text_input("Sede", value="Miraflores")
                usuario_n = st.text_input("Usuario (login)")
                password_n = st.text_input("Contraseña", type="password")
                submitted = st.form_submit_button("Registrar")

                if submitted:
                    if edad < 18:
                        st.error("Debes ser mayor de 18 años.")
                    elif not (nombre and usuario_n and password_n and puesto):
                        st.error("Completa todos los campos.")
                    else:
                        new_id = max([u.get('id',0) for u in usuarios] + [0]) + 1
                        usuarios.append({
                            "id": new_id,
                            "usuario": usuario_n,
                            "password": password_n,
                            "nombre": nombre,
                            "rol": puesto.lower(),
                            "sede": sede
                        })
                        save_json(USUARIOS_F, usuarios)
                        st.success("Usuario creado. Inicia sesión.")
                        st.session_state['reg'] = False
    else:
        u = st.session_state['user']
        st.markdown(f"**{u.get('nombre')}**  —  {u.get('rol').title()}")
        pts = puntos.get(str(u.get('id')), 0)
        st.markdown(f"⭐ **Puntos:** {pts}")
        if st.button("Cerrar sesión"):
            st.session_state['user'] = None
            st.experimental_rerun()

if st.session_state['user'] is None:
    st.info("Inicia sesión para continuar.")
    st.stop()

user = st.session_state['user']
rol = user.get('rol')

left_col, main_col = st.columns([1,3])

# ---------- BARRA LATERAL DE PERFIL ----------
with left_col:
    st.markdown("#### 🌟 Tu perfil")
    st.write(f"**Nombre:** {user.get('nombre')}")
    st.write(f"**Rol:** {user.get('rol')}")
    st.write(f"**Sede:** {user.get('sede')}")
    st.write("---")

    st.markdown("#### 💡 Tip del día")
    tips = [
        "Respira 10 segundos.",
        "Toma agua.",
        "Estira tus hombros.",
        "Camina un minuto.",
        "Piensa en algo positivo."
    ]
    st.info(random.choice(tips))

    st.write("---")
    st.markdown("#### 🎁 Recompensas")
    catalog = [
        {"nombre":"Café gratis", "costo":200},
        {"nombre":"Muffin", "costo":120},
        {"nombre":"Tarjeta regalo", "costo":800}
    ]
    for item in catalog:
        colA, colB = st.columns([2,1])
        colA.write(f"{item['nombre']} — {item['costo']} pts")
        if colB.button("Canjear", key=f"canj_{item['nombre']}"):
            uid = str(user.get('id'))
            if puntos.get(uid,0) >= item['costo']:
                puntos[uid] -= item['costo']
                save_json(PUNTOS_F, puntos)
                st.success("Canje realizado")
            else:
                st.warning("No tienes suficientes puntos.")

# ============================================================
#                       ROL CAJERO
# ============================================================
if rol == "cajero":
    main_col.header("📋 Crear pedido")

    with main_col.form("nuevo_pedido"):
        opciones = [p["producto"] for p in productos]
        producto_sel = st.selectbox("Producto", opciones)
        cantidad = st.number_input("Cantidad", min_value=1, value=1)
        nota = st.text_input("Nota / mesa")
        enviar = st.form_submit_button("Enviar pedido")

        if enviar:
            pid = max([p.get("id",0) for p in pedidos] + [0]) + 1
            pedidos.append({
                "id": pid,
                "creado_por": user["id"],
                "producto": producto_sel,
                "cantidad": cantidad,
                "nota": nota,
                "estado": "pendiente",
                "creado_en": datetime.now().isoformat()
            })
            save_json(PEDIDOS_F, pedidos)
            st.success("Pedido enviado.")

    main_col.subheader("Pedidos recientes")
    if pedidos:
        st.dataframe(pd.DataFrame(pedidos).sort_values("creado_en", ascending=False).head(10))
    else:
        st.info("Sin pedidos aún.")

# ============================================================
#                       ROL BARISTA
# ============================================================
elif rol == "barista":
    main_col.header("📥 Pedidos pendientes")

    pendientes = [p for p in pedidos if p["estado"] == "pendiente"]

    if not pendientes:
        st.info("No hay pedidos.")
    else:
        for p in pendientes:
            with st.container():
                st.markdown(f"### Pedido #{p['id']} — {p['producto']} x{p['cantidad']}")

                c1, c2 = st.columns(2)

                if c1.button("Aceptar", key=f"a_{p['id']}"):
                    for q in pedidos:
                        if q["id"] == p["id"]:
                            q["estado"] = "aceptado"
                            q["asignado_a"] = user["id"]
                            q["aceptado_en"] = datetime.now().isoformat()
                            save_json(PEDIDOS_F, pedidos)
                            st.experimental_rerun()

                # BOTÓN DE COMPLETAR
                if "asignado_a" in p and p["asignado_a"] == user["id"]:
                    if c2.button("Completar", key=f"c_{p['id']}"):
                        for q in pedidos:
                            if q["id"] == p["id"]:
                                q["estado"] = "completado"
                                q["completado_en"] = datetime.now().isoformat()
                                save_json(PEDIDOS_F, pedidos)

                                # 🔥 ACTUALIZAR INVENTARIO (productos.json)
                                for pr in productos:
                                    if pr["producto"] == q["producto"]:
                                        pr["stock"] = max(0, pr["stock"] - q["cantidad"])
                                save_json(PRODUCTOS_F, productos)

                                # sumar puntos
                                sumar_puntos(user["id"], 25)

                                st.success("Pedido completado (+25 pts)")
                                st.experimental_rerun()

    main_col.subheader("Mis pedidos aceptados")
    asignados = [p for p in pedidos if p.get("asignado_a") == user["id"] and p["estado"]=="aceptado"]
    if asignados:
        st.table(pd.DataFrame(asignados))
    else:
        st.info("Sin pedidos aceptados.")

# ============================================================
#                     ROL SUPERVISOR
# ============================================================
elif rol == "supervisor":
    main_col.header("🔎 Monitor de pedidos")

    if pedidos:
        df = pd.DataFrame(pedidos)
        st.dataframe(df)

        st.subheader("Pedidos por estado")
        st.bar_chart(df["estado"].value_counts())

        retrasados = []
        now = datetime.now()
        for p in pedidos:
            if p["estado"] == "pendiente":
                t = datetime.fromisoformat(p["creado_en"])
                if (now - t).total_seconds()/60 > 10:
                    retrasados.append(p)

        if retrasados:
            st.warning("Pedidos retrasados:")
            st.table(pd.DataFrame(retrasados))
        else:
            st.success("No hay retrasos.")
    else:
        st.info("No hay pedidos aún.")

# ============================================================
#                        ADMIN
# ============================================================
elif rol == "admin":
    main_col.header("📊 Panel Admin")

    st.metric("Total usuarios", len(usuarios))
    st.metric("Total pedidos", len(pedidos))
    st.metric("Pedidos completados", len([p for p in pedidos if p["estado"]=="completado"]))

    st.subheader("Inventario (productos.json)")
    st.table(pd.DataFrame(productos))

    if pedidos:
        df = pd.DataFrame(pedidos)
        st.subheader("Pedidos por producto")
        st.bar_chart(df["producto"].value_counts())

    st.subheader("Bienestar (últimos registros)")
    if emociones:
        st.dataframe(pd.DataFrame(emociones).tail(20))
    else:
        st.info("Sin registros aún.")

    st.subheader("Exportar reporte PDF")
    buffer = io.BytesIO()

    if st.button("Generar PDF"):
        styles = getSampleStyleSheet()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        story = []

        story.append(Paragraph("Reporte General Starbucks", styles["Title"]))
        story.append(Spacer(1,12))
        story.append(Paragraph(f"Total usuarios: {len(usuarios)}", styles["Normal"]))
        story.append(Paragraph(f"Total pedidos: {len(pedidos)}", styles["Normal"]))

        doc.build(story)
        buffer.seek(0)

        st.download_button(
            "Descargar PDF",
            data=buffer,
            file_name="reporte.pdf",
            mime="application/pdf"
        )

# ---------- Guardar data final ----------
save_json(PEDIDOS_F, pedidos)
save_json(EMOCIONES_F, emociones)
save_json(PRODUCTOS_F, productos)
save_json(USUARIOS_F, usuarios)
save_json(PUNTOS_F, puntos)
