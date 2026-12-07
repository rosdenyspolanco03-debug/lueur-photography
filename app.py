import streamlit as st
import json
import os
import base64
import uuid
import shutil
import random
from datetime import date
from PIL import Image, ImageDraw, ImageFont, ImageOps


# ==========================================
# 1. CONFIGURACIÓN DE LA PÁGINA
# ==========================================
st.set_page_config(
    page_title="LUEUR Photography",
    page_icon="📷",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. ASEGURAR CARPETAS Y ARCHIVOS DE DATOS
# ==========================================
os.makedirs("datos", exist_ok=True)
os.makedirs("recursos", exist_ok=True)

SVG_ICONS = {
    "inicio_blanco": '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>',
    "clientes_blanco": '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "sesiones_blanco": '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="4" rx="2" ry="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/></svg>',
    "galerias_blanco": '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect width="18" height="18" x="3" y="3" rx="2" ry="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/></svg>',
    "albumes_blanco": '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/></svg>',
    "configuracion_blanco": '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/></svg>',
    "logout_blanco": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#A08C85" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" x2="9" y1="12" y2="12"/></svg>'
}

def obtener_svg(nombre): return SVG_ICONS.get(nombre, "")

def obtener_base64_imagen(ruta_imagen):
    if os.path.exists(ruta_imagen):
        with open(ruta_imagen, "rb") as archivo:
            return base64.b64encode(archivo.read()).decode()
    return None

def obtener_prefijo_usuario():
    correo = st.session_state.get("correo_usuario")
    if not correo:
        return "admin_lueur_com"
    return str(correo).replace("@", "_").replace(".", "_")

def obtener_url_base():
    try:
        headers = {str(k).lower(): str(v) for k, v in st.context.headers.items()}
        host = headers.get("x-forwarded-host") or headers.get("host") or ""
        if host and "localhost" not in host and "127.0.0.1" not in host:
            proto = headers.get("x-forwarded-proto", "https").split(",")[0].strip()
            return f"{proto}://{host.split(',')[0].strip()}"
    except Exception:
        pass
    return "http://localhost:8501"
    
def guardar_json(nombre_archivo, datos):
    prefijo = obtener_prefijo_usuario() if st.session_state.get("autenticado") and nombre_archivo != "usuarios.json" else "global"
    if prefijo == "global":
        ruta = os.path.join("datos", nombre_archivo)
    else:
        ruta = os.path.join("datos", f"{prefijo}_{nombre_archivo}")
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, indent=4, ensure_ascii=False)

def cargar_json(nombre_archivo):
    prefijo = obtener_prefijo_usuario() if st.session_state.get("autenticado") else "global"
    if prefijo == "global":
        ruta = os.path.join("datos", nombre_archivo)
    else:
        ruta = os.path.join("datos", f"{prefijo}_{nombre_archivo}")
        if not os.path.exists(ruta):
            ruta_global = os.path.join("datos", nombre_archivo)
            if os.path.exists(ruta_global) and prefijo == "admin_lueur_com":
                with open(ruta_global, "r", encoding="utf-8") as f:
                    datos_viejos = json.load(f)
                guardar_json(nombre_archivo, datos_viejos)

    if not os.path.exists(ruta): return {}
    with open(ruta, "r", encoding="utf-8") as archivo:
        return json.load(archivo)

def formatear_nombre_completo(nombre, apellido):
    n = str(nombre).strip() if nombre and str(nombre).lower() != "none" else ""
    a = str(apellido).strip() if apellido and str(apellido).lower() != "none" else ""
    if n and a: return f"{n} {a}"
    elif n: return n
    elif a: return a
    return "Cliente sin nombre"

def inicializar_datos():
    ruta_usuarios = os.path.join("datos", "usuarios.json")
    if not os.path.exists(ruta_usuarios):
        guardar_json("usuarios.json", {"usuarios": [{"correo": "admin", "password": "123", "nombre": "Ana", "estudio": "Lueur Photography"}]})
        guardar_json("usuarios.json", {"usuarios": [{"correo": "admin@lueur.com", "password": "123", "nombre": "Ana", "estudio": "Lueur Photography"}]})

# ==========================================
# 3. ESTILOS VISUALES Y CSS
# ==========================================
def cargar_css(autenticado, es_cliente=False):
    fondo_oscuro = not autenticado and not es_cliente
            posibles_fondos = [
             os.path.join("recursos", "login_background.jpg"),
             os.path.join("recursos", "login_background.jpeg"),
             os.path.join("recursos", "login_background.png"),
             "login_background.jpg",
             "login_background.jpeg",
             "login_background.png"
    ]
        if os.path.exists("recursos"):
            for f_name in os.listdir("recursos"):
            if f_name.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                posibles_fondos.insert(0, os.path.join("recursos", f_name))

    ruta_bg = next((p for p in posibles_fondos if os.path.exists(p)), None)
    img_base64 = obtener_base64_imagen(ruta_bg) if ruta_bg else None
    if img_base64:
        mime = "image/png" if ruta_bg.lower().endswith(".png") else "image/jpeg"
        bg_css = f'background-image: linear-gradient(rgba(12, 12, 15, 0.88), rgba(12, 12, 15, 0.88)), url("data:{mime};base64,{img_base64}"); background-size: cover; background-position: center; background-repeat: no-repeat;'
    else:
        bg_css = 'background-color: #121212;'
        ruta_bg = next((p for p in posibles_fondos if os.path.exists(p)), None)
        img_base64 = obtener_base64_imagen(ruta_bg) if ruta_bg else None
        if img_base64:
            mime = "image/png" if ruta_bg.lower().endswith(".png") else "image/jpeg"
            bg_css = f'background-image: linear-gradient(rgba(12, 12, 15, 0.88), rgba(12, 12, 15, 0.88)), url("data:{mime};base64,{img_base64}"); background-size: cover; background-position: center; background-repeat: no-repeat;'
        else:
            bg_css = 'background-color: #121212;'
        form_bg, form_text, form_border, form_shadow = "rgba(15, 15, 18, 0.5)", "#FCFBF9", "none", "0 25px 50px rgba(0, 0, 0, 0.8)"
    else:
        bg_css, form_bg, form_text, form_border, form_shadow = "background-color: #F8F7F5;", "#FFFFFF", "#1C1C1E", "1px solid #E5E0DA", "0 1px 3px rgba(0,0,0,0.02)"

    sidebar_css = ""
    if es_cliente:
        sidebar_css = """
            section[data-testid="stSidebar"], [data-testid="collapsedControl"], header[data-testid="stHeader"] { display: none !important; }
            .block-container { padding-top: 1rem !important; max-width: 1400px; }
        """
    else:
        sidebar_css = """
            .stDeployButton, [data-testid="stToolbar"], header[data-testid="stHeader"] { display: none !important; }
            [data-testid="collapsedControl"] { display: none !important; }
            section[data-testid="stSidebar"] { background-color: #1C1C1E !important; border-right: none !important; padding-top: 15px !important; display: block !important; visibility: visible !important; transform: none !important; width: 260px !important; min-width: 260px !important; }
            .block-container { padding-top: 2rem !important; padding-bottom: 3rem !important; max-width: 1300px; }
        """

    css = f"""
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&family=Playfair+Display:ital,wght@0,400;0,600;0,700;1,400&display=swap" rel="stylesheet">
        <style>
            {sidebar_css}
            .stApp {{ {bg_css} color: #2C2C2C !important; font-family: 'Montserrat', sans-serif; }}
            
            .lueur-brand, .login-title {{ font-family: 'Playfair Display', serif !important; font-weight: 700; letter-spacing: 6px; text-align: center; color: #FCFBF9; margin-bottom: 0px; }}
            .lueur-brand {{ font-size: 28px; }} .login-title {{ font-size: 36px; }}
            .lueur-subbrand, .login-subtitle {{ font-family: 'Playfair Display', serif !important; font-size: 11px; font-weight: 400; letter-spacing: 5px; text-align: center; color: #D4B8B1; margin-bottom: 20px; font-style: italic; }}
            .login-subtitle {{ font-size: 12px; }}
            
            section[data-testid="stSidebar"] div.stButton button {{ background-color: transparent !important; color: #FCFBF9 !important; border: none !important; border-radius: 6px !important; padding: 10px 12px !important; text-align: left !important; font-size: 13.5px !important; font-weight: 500 !important; width: 100% !important; transition: background-color 0.2s ease !important; box-shadow: none !important; }}
            section[data-testid="stSidebar"] div.stButton button:hover {{ background-color: rgba(212, 184, 177, 0.15) !important; color: #FCFBF9 !important; }}
            section[data-testid="stSidebar"] div.stButton button[kind="primary"] {{ background-color: rgba(212, 184, 177, 0.22) !important; color: #FCFBF9 !important; font-weight: 600 !important; border-left: 2px solid #D4B8B1 !important; }}
            
            [data-testid="stForm"] {{ background-color: {form_bg} !important; padding: 25px 30px !important; border-radius: 8px !important; border: {form_border} !important; box-shadow: {form_shadow} !important; backdrop-filter: blur(6px) !important; }}
            [data-testid="stForm"] label {{ color: {form_text} !important; font-weight: 600 !important; }}
            .login-welcome {{ font-size: 17px; text-align: center; color: #FCFBF9; font-weight: 500; margin-bottom: 4px; letter-spacing: 1px; }}
            .login-desc {{ font-size: 11.5px; text-align: center; color: #D8D8D8; margin-bottom: 18px; line-height: 1.4; }}
            
            [data-baseweb="input"], [data-baseweb="input"] > div, [data-baseweb="select"], [data-baseweb="select"] > div, .stTextInput input, .stSelectbox div[data-baseweb="select"], .stDateInput input, .stTextArea textarea {{ background-color: #FFFFFF !important; color: #1C1C1E !important; border: 1px solid #E5E0DA !important; border-radius: 4px !important; -webkit-text-fill-color: #1C1C1E !important; font-family: 'Montserrat', sans-serif !important; }}
            
            .top-black-bar {{ background-color: #1C1C1E; width: 100%; padding: 14px 24px; border-radius: 6px; color: #FCFBF9; font-size: 13.5px; font-weight: 500; display: flex; justify-content: flex-end; align-items: center; margin-top: 5px; margin-bottom: 28px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
            div.main div.stButton button {{ background: #FFFFFF !important; color: #2C2C2C !important; border: 1px solid #E5E0DA !important; border-radius: 4px !important; box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04) !important; padding: 7px 14px !important; font-size: 12.5px !important; font-weight: 600 !important; text-align: center !important; width: auto !important; transition: all 0.2s ease; font-family: 'Montserrat', sans-serif !important; }}
            div.main div.stButton button:hover {{ background: #FAF8F5 !important; border-color: #1C1C1E !important; color: #1C1C1E !important; }}
            
            .btn-action-primary button {{ background: #1C1C1E !important; color: #FFFFFF !important; border: none !important; }}
            .btn-action-primary button:hover {{ background: #333333 !important; color: #FFFFFF !important; }}
            .btn-action-accent button {{ background: #D4B8B1 !important; color: #1C1C1E !important; border: none !important; }}

            .main-title {{ font-family: 'Montserrat', sans-serif !important; font-size: 32px; font-weight: 800; color: #1C1C1E; letter-spacing: 0.5px; margin-bottom: 2px; text-transform: uppercase; }}
            .main-subtitle {{ font-size: 13px; color: #666666; font-weight: 500; font-family: 'Montserrat', sans-serif; margin-bottom: 25px; }}
            .section-container {{ background-color: #FFFFFF; border: 1px solid #E5E0DA; padding: 22px 24px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.02); margin-top: 10px; }}
            
            .photo-card {{ background: #FFF; padding: 10px; border-radius: 8px; border: 1px solid #E5E0DA; text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,0.04); margin-bottom: 15px; position: relative; }}
            .photo-card img {{ border-radius: 4px; width: 100%; height: 380px; object-fit: contain; }}
            .photo-id {{ font-size: 11px; color: #888; margin-top: 8px; font-weight: 600; }}
            .status-badge {{ display: inline-block; padding: 4px 10px; border-radius: 4px; font-size: 11px; font-weight: 700; letter-spacing: 0.5px; margin-bottom: 5px; }}
            
            .client-header {{ text-align: center; margin-bottom: 40px; padding: 30px; background: #FFFFFF; border-radius: 8px; border: 1px solid #E5E0DA; }}
            .client-brand {{ font-family: 'Playfair Display', serif !important; font-size: 24px; font-weight: 700; letter-spacing: 4px; color: #1C1C1E; }}
            .client-title {{ font-family: 'Montserrat', sans-serif !important; font-size: 28px; font-weight: 800; color: #1C1C1E; margin-top: 15px; text-transform: uppercase; letter-spacing: 1px; }}
        </style>
    """
    st.markdown(css, unsafe_allow_html=True)


# ==========================================
# FUNCIONES AUXILIARES: IMÁGENES Y PREVIEWS
# ==========================================
def aplicar_marca_agua(img):
    txt = Image.new('RGBA', img.size, (255,255,255,0))
    fnt_size = int(img.width / 15)
    try: fnt = ImageFont.truetype("arial.ttf", fnt_size)
    except: fnt = ImageFont.load_default()
    d = ImageDraw.Draw(txt)
    text = "LUEUR"
    bbox = d.textbbox((0, 0), text, font=fnt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x, y = (img.width - tw) / 2, (img.height - th) / 2
    d.text((x, y), text, font=fnt, fill=(255, 255, 255, 80))
    return Image.alpha_composite(img.convert('RGBA'), txt).convert('RGB')

def generar_preview(ruta_original, ruta_preview):
    try:
        img = Image.open(ruta_original)
        img = ImageOps.exif_transpose(img)
        img.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
        img = aplicar_marca_agua(img)
        img.save(ruta_preview, format="JPEG", quality=80)
        return True
    except Exception as e:
        img = Image.new('RGB', (800, 533), color = '#E5E0DA')
        d = ImageDraw.Draw(img)
        try: fnt = ImageFont.truetype("arial.ttf", 30)
        except: fnt = ImageFont.load_default()
        d.text((50, 250), f"ARCHIVO RAW ORIGINAL GUARDADO\nPreview no disponible nativamente.", fill=(100,100,100), font=fnt)
        img.save(ruta_preview, format="JPEG", quality=80)
        return True

def procesar_archivos_subidos(galeria_id, archivos):
    prefijo = obtener_prefijo_usuario()
    dir_orig = os.path.join("imagenes", prefijo, "originales", galeria_id)
    dir_prev = os.path.join("imagenes", prefijo, "previews", galeria_id)
    os.makedirs(dir_orig, exist_ok=True)
    os.makedirs(dir_prev, exist_ok=True)
    
    fotos_data = cargar_json("fotos.json")
    lista_fotos = fotos_data.get("fotos", [])
    fotos_gal = [f for f in lista_fotos if f.get("galeria_id") == galeria_id]
    num_actual = len(fotos_gal)
    
    agregadas = 0
    for archivo in archivos:
        if any(f.get("nombre_original") == archivo.name for f in fotos_gal):
            continue
            
        num_actual += 1
        foto_id = f"FOTO-{galeria_id}-{num_actual:04d}"
        ruta_orig = os.path.join(dir_orig, archivo.name)
        with open(ruta_orig, "wb") as f:
            f.write(archivo.getbuffer())
            
        nombre_prev = f"{foto_id}_prev.jpg"
        ruta_prev = os.path.join(dir_prev, nombre_prev)
        generar_preview(ruta_orig, ruta_prev)
        
        lista_fotos.append({
            "id": foto_id,
            "galeria_id": galeria_id,
            "nombre_original": archivo.name,
            "archivo_original": ruta_orig.replace("\\", "/"),
            "archivo_preview": ruta_prev.replace("\\", "/"),
            "seleccionada": False,
            "orden": num_actual
        })
        agregadas += 1
        
    fotos_data["fotos"] = lista_fotos
    guardar_json("fotos.json", fotos_data)
    return agregadas


# ==========================================
# LOGIN Y REGISTRO
# ==========================================
def mostrar_login():
    if "auth_mode" not in st.session_state:
        st.session_state["auth_mode"] = "login"

    c1, c2, c3 = st.columns([1, 1.25, 1])
    with c2:
        st.write("")
        st.markdown('<div style="background-color: rgba(15, 15, 18, 0.55); padding: 30px 30px; border-radius: 8px; backdrop-filter: blur(6px); border: 1px solid rgba(255,255,255,0.08);">', unsafe_allow_html=True)
        st.markdown('<div class="login-title">LUEUR</div><div class="login-subtitle">P H O T O G R A P H Y</div>', unsafe_allow_html=True)

        col_t1, col_t2 = st.columns(2)
        with col_t1:
            is_login = st.session_state["auth_mode"] == "login"
            if st.button("Iniciar Sesión", use_container_width=True, type="primary" if is_login else "secondary"):
                st.session_state["auth_mode"] = "login"
                st.rerun()
        with col_t2:
            is_reg = st.session_state["auth_mode"] == "register"
            if st.button("Registrarse", use_container_width=True, type="primary" if is_reg else "secondary"):
                st.session_state["auth_mode"] = "register"
                st.rerun()

        st.write("")
        usuarios_data = cargar_json("usuarios.json")
        usuarios = usuarios_data.get("usuarios", [])

        if st.session_state["auth_mode"] == "login":
            st.markdown('<div class="login-welcome">Bienvenido de nuevo</div><div class="login-desc">Gestiona tus sesiones y entregas.</div>', unsafe_allow_html=True)
            with st.form("form_login"):
                usuario = st.text_input("Usuario", placeholder="ej. admin o ana_foto")
                password = st.text_input("Contraseña", type="password")
                st.write("")
                submitted = st.form_submit_button("Iniciar sesión", use_container_width=True)
                if submitted:
                    user = next((u for u in usuarios if u.get("correo") == usuario.strip() and u.get("password") == password), None)
                    if user:
                        st.session_state["autenticado"] = True
                        st.session_state["correo_usuario"] = user.get("correo")
                        st.session_state["nombre_usuario"] = user.get("nombre", "Ana")
                        st.session_state["estudio_usuario"] = user.get("estudio", "Lueur Photography")
                        st.session_state["pagina_actual"] = "Inicio"
                        st.rerun()
                    else:
                        st.error("Usuario o contraseña incorrectos.")
        else:
            st.markdown('<div class="login-welcome">Crea tu cuenta</div><div class="login-desc">Registra tu estudio fotográfico.</div>', unsafe_allow_html=True)
            with st.form("form_registro"):
                nombre = st.text_input("Tu Nombre", placeholder="Ana López")
                estudio = st.text_input("Nombre de la empresa o estudio", placeholder="Lueur Photography")
                usuario = st.text_input("Usuario", placeholder="ej. ana_foto (sin espacios)")
                password = st.text_input("Contraseña", type="password")
                st.write("")
                submitted_reg = st.form_submit_button("Registrar cuenta", use_container_width=True)
                if submitted_reg:
                    u_limpio = usuario.strip()
                    if not nombre or not estudio or not u_limpio or not password:
                        st.error("Por favor completa todos los campos.")
                    elif " " in u_limpio:
                        st.error("El nombre de usuario no puede contener espacios.")
                    elif any(u.get("correo") == u_limpio for u in usuarios):
                        st.error("Ese usuario ya está registrado. Elige otro o inicia sesión.")
                    else:
                        nuevo_usuario = {
                            "correo": u_limpio,
                            "password": password.strip(),
                            "nombre": nombre.strip(),
                            "estudio": estudio.strip()
                        }
                        usuarios.append(nuevo_usuario)
                        guardar_json("usuarios.json", {"usuarios": usuarios})

                        st.session_state["autenticado"] = True
                        st.session_state["correo_usuario"] = nuevo_usuario["correo"]
                        st.session_state["nombre_usuario"] = nuevo_usuario["nombre"]
                        st.session_state["estudio_usuario"] = nuevo_usuario["estudio"]

                        guardar_json("clientes.json", {"clientes": []})
                        guardar_json("sesiones.json", {"sesiones": []})
                        guardar_json("galerias.json", {"galerias": []})
                        guardar_json("fotos.json", {"fotos": []})
                        guardar_json("albumes.json", {"albumes": []})

                        st.session_state["pagina_actual"] = "Inicio"
                        st.success("¡Cuenta creada con éxito!")
                        st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

def mostrar_menu():
    if "pagina_actual" not in st.session_state: st.session_state["pagina_actual"] = "Inicio"
    with st.sidebar:
        st.markdown("""
            <div style="text-align: center; margin-bottom: 30px; margin-top: -40px;">
                <div style="font-family: 'Times New Roman', Times, serif; font-size: 32px; font-weight: 400; letter-spacing: 5px; color: #FFFFFF;">
                    LUEUR
                </div>
                <div style="font-family: 'Montserrat', sans-serif; font-size: 10px; font-weight: 500; letter-spacing: 7px; color: #A0A0A0; margin-top: 2px;">
                    PHOTOGRAPHY
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        paginas = [
            ("Inicio", "inicio_blanco"), 
            ("Clientes", "clientes_blanco"), 
            ("Sesiones", "sesiones_blanco"), 
            ("Galerías", "galerias_blanco"), 
            ("Álbumes", "albumes_blanco"), 
            ("Configuración", "configuracion_blanco")
        ]
        
        for idx, (nombre, icon) in enumerate(paginas):
            activo = st.session_state["pagina_actual"] == nombre
            c_i, c_b = st.columns([0.18, 0.82])
            with c_i: st.markdown(f"<div style='margin-top: 10px; display: flex; justify-content: center;'>{obtener_svg(icon)}</div>", unsafe_allow_html=True)
            with c_b:
                if st.button(nombre, key=f"menu_nav_{idx}_{nombre}", type="primary" if activo else "secondary", use_container_width=True):
                    st.session_state["pagina_actual"] = nombre
                    st.session_state["accion_galeria"] = "lista"
                    st.session_state["accion_cliente"] = "lista"
                    st.session_state["accion_sesion"] = "lista"
                    st.session_state["accion_album"] = "lista"
                    st.rerun()
        
        st.markdown("<div style='margin-top: 110px;'><hr style='border-color: rgba(212,184,177,0.15); margin-bottom: 10px;'></div>", unsafe_allow_html=True)
        c_i, c_b = st.columns([0.18, 0.82])
        with c_i: st.markdown(f"<div style='margin-top: 10px; display: flex; justify-content: center;'>{obtener_svg('logout_blanco')}</div>", unsafe_allow_html=True)
        with c_b:
            if st.button("Cerrar sesión", key="menu_logout_btn_unique", type="secondary", use_container_width=True):
                st.session_state.clear()
                st.rerun()
    return st.session_state["pagina_actual"]

# ==========================================
# DASHBOARD
# ==========================================
def mostrar_dashboard():
    nombre_user = st.session_state.get("nombre_usuario", "Ana")
    estudio_user = st.session_state.get("estudio_usuario", "Lueur Photography")
    st.markdown(f'<div class="top-black-bar"><span>{nombre_user} &nbsp;• &nbsp; {estudio_user}</span></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="main-title">Hola, {nombre_user}</div><div class="main-subtitle">Aquí tienes un resumen de tu trabajo.</div>', unsafe_allow_html=True)
    
    galerias = cargar_json("galerias.json").get("galerias", [])
    clientes = cargar_json("clientes.json").get("clientes", [])
    sesiones = cargar_json("sesiones.json").get("sesiones", [])
    albumes = cargar_json("albumes.json").get("albumes", [])
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'''
            <div style="background: #EBF1F6; border: 1px solid #DCE5EE; border-radius: 8px; padding: 16px;">
                <span style="font-size: 13px; color: #555; font-weight: 600;">Clientes</span>
                <h2 style="margin: 5px 0 0 0; color: #1C1C1E; font-size: 24px;">↑ {len(clientes)}</h2>
            </div>
        ''', unsafe_allow_html=True)
    with c2:
        st.markdown(f'''
            <div style="background: #FDF3EC; border: 1px solid #F5E3D5; border-radius: 8px; padding: 16px;">
                <span style="font-size: 13px; color: #555; font-weight: 600;">Sesiones</span>
                <h2 style="margin: 5px 0 0 0; color: #1C1C1E; font-size: 24px;">{len(sesiones)}</h2>
            </div>
        ''', unsafe_allow_html=True)
    with c3:
        st.markdown(f'''
            <div style="background: #EEF6F0; border: 1px solid #DCECE0; border-radius: 8px; padding: 16px;">
                <span style="font-size: 13px; color: #555; font-weight: 600;">Galerías</span>
                <h2 style="margin: 5px 0 0 0; color: #1C1C1E; font-size: 24px;">{len(galerias)}</h2>
            </div>
        ''', unsafe_allow_html=True)
    with c4:
        st.markdown(f'''
            <div style="background: #FBF1F1; border: 1px solid #F3DDDD; border-radius: 8px; padding: 16px;">
                <span style="font-size: 13px; color: #555; font-weight: 600;">Álbumes</span>
                <h2 style="margin: 5px 0 0 0; color: #1C1C1E; font-size: 24px;">{len(albumes)}</h2>
            </div>
        ''', unsafe_allow_html=True)

    st.write("")
    b1, b2, b3, b4 = st.columns(4)
    with b1:
        if st.button("Ir a Clientes", key="btn_ir_cli", use_container_width=True):
            st.session_state["pagina_actual"] = "Clientes"
            st.rerun()
    with b2:
        if st.button("Ir a Sesiones", key="btn_ir_ses", use_container_width=True):
            st.session_state["pagina_actual"] = "Sesiones"
            st.rerun()
    with b3:
        if st.button("Ir a Galerías", key="btn_ir_gal", use_container_width=True):
            st.session_state["pagina_actual"] = "Galerías"
            st.rerun()
    with b4:
        if st.button("Ir a Álbumes", key="btn_ir_alb", use_container_width=True):
            st.session_state["pagina_actual"] = "Álbumes"
            st.rerun()
    st.write("")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-container"><h3 style="font-size: 16px; font-weight: 700; margin: 0;">Próximas sesiones</h3><hr style="margin: 12px 0;">', unsafe_allow_html=True)
        prog = [s for s in sesiones if s.get("estado") == "Programada"]
        if not prog:
            st.info("No hay sesiones programadas.")
        else:
            for s in prog[:4]:
                cli = next((c for c in clientes if c.get("id") == s.get("cliente_id")), {})
                nom = formatear_nombre_completo(cli.get("nombre"), cli.get("apellido"))
                st.markdown(f"""
                    <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px solid #F4F2EE;">
                        <div>
                            <span style="font-size: 12px; color: #777; display: block;">{s.get('fecha', '')}</span>
                            <span style="font-size: 14px; font-weight: 600; color: #1C1C1E;">{s.get('tipo', 'Sesión')} — {nom}</span>
                        </div>
                        <span style="font-size: 13px; font-weight: 500; color: #444;">{s.get('hora', '')}</span>
                    </div>
                """, unsafe_allow_html=True)
        st.write("")
        if st.button("Ver todas →", key="btn_ver_todas_sesiones"):
            st.session_state["pagina_actual"] = "Sesiones"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col2:
        st.markdown('<div class="section-container"><h3 style="font-size: 16px; font-weight: 700; margin: 0;">Galerías recientes</h3><hr style="margin: 12px 0;">', unsafe_allow_html=True)
        if not galerias:
            st.info("No hay galerías creadas.")
        else:
            for g in reversed(galerias[-3:]):
                fotos_g = [f for f in cargar_json("fotos.json").get("fotos", []) if f.get("galeria_id") == g.get("id")]
                sel = sum(1 for f in fotos_g if f.get("seleccionada"))
                
                prefijo = obtener_prefijo_usuario()
                portada_path = os.path.join("imagenes", prefijo, "portadas", f"{g.get('id')}.jpg")
                img_html = ""
                if os.path.exists(portada_path):
                    b64_img = obtener_base64_imagen(portada_path)
                    if b64_img:
                        img_html = f'<img src="data:image/jpeg;base64,{b64_img}" style="width: 45px; height: 45px; object-fit: cover; border-radius: 4px; margin-right: 12px;">'
                elif fotos_g:
                    prev_p = fotos_g[0].get("archivo_preview", "")
                    if prev_p and os.path.exists(prev_p):
                        b64_img = obtener_base64_imagen(prev_p)
                        if b64_img:
                            img_html = f'<img src="data:image/jpeg;base64,{b64_img}" style="width: 45px; height: 45px; object-fit: cover; border-radius: 4px; margin-right: 12px;">'
                
                if not img_html:
                    img_html = '<div style="width: 45px; height: 45px; background: #F4F2EE; border-radius: 4px; margin-right: 12px; display: flex; align-items: center; justify-content: center; font-size: 9px; color: #888;">Sin foto</div>'

                st.markdown(f"""
                    <div style="display: flex; align-items: center; padding: 8px 0; border-bottom: 1px solid #F4F2EE;">
                        {img_html}
                        <div>
                            <span style="font-size: 14px; font-weight: 600; color: #1C1C1E; display: block;">{g.get('nombre', 'Galería')}</span>
                            <span style="font-size: 12px; color: #666;">{len(fotos_g)} fotos • {sel} selecciones</span>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
        st.write("")
        if st.button("Ver todas →", key="btn_ver_todas_galerias"):
            st.session_state["pagina_actual"] = "Galerías"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)


# ==========================================
# MÓDULO CLIENTES
# ==========================================
def generar_nuevo_id_cliente(clientes):
    if not clientes: return "CLI-001"
    numeros = []
    for c in clientes:
        try: numeros.append(int(c.get("id", "CLI-000").split("-")[1]))
        except: pass
    siguiente = max(numeros) + 1 if numeros else 1
    return f"CLI-{siguiente:03d}"

def mostrar_modulo_clientes():
    if "accion_cliente" not in st.session_state: st.session_state["accion_cliente"] = "lista"
    if "cliente_activo_id" not in st.session_state: st.session_state["cliente_activo_id"] = None

    st.markdown(f'<div class="top-black-bar"><span>{st.session_state.get("nombre_usuario", "Ana")} &nbsp;• &nbsp; Módulo de Clientes</span></div>', unsafe_allow_html=True)
    data_clientes = cargar_json("clientes.json")
    clientes_lista = data_clientes.get("clientes", [])

    if st.session_state["accion_cliente"] == "crear":
        if st.button("← Volver a la lista", key="btn_volver_crear"):
            st.session_state["accion_cliente"] = "lista"
            st.rerun()

        st.markdown("<h2 class='main-title'>Nuevo cliente</h2>", unsafe_allow_html=True)
        with st.form("form_crear_cliente"):
            c1, c2 = st.columns(2)
            with c1:
                n = st.text_input("Nombre *")
                e = st.text_input("Correo electrónico *")
                d = st.text_input("Dirección (opcional)")
            with c2:
                a = st.text_input("Apellido *")
                t = st.text_input("Teléfono *")
            notas = st.text_area("Notas (opcional)")
            
            c_btn1, c_btn2, _ = st.columns([1.2, 1, 3])
            with c_btn1: guardar = st.form_submit_button("Guardar cliente", use_container_width=True)
            with c_btn2: cancelar = st.form_submit_button("Cancelar", use_container_width=True)

            if cancelar:
                st.session_state["accion_cliente"] = "lista"
                st.rerun()

            if guardar:
                if not n or not a or not e or not t:
                    st.error("Campos obligatorios (*)")
                else:
                    nid = generar_nuevo_id_cliente(clientes_lista)
                    clientes_lista.append({
                        "id": nid, "nombre": n.strip(), "apellido": a.strip(), 
                        "email": e.strip(), "telefono": t.strip(), "direccion": d.strip(), 
                        "notas": notas.strip(), "fecha_creacion": date.today().isoformat()
                    })
                    guardar_json("clientes.json", {"clientes": clientes_lista})
                    st.session_state["accion_cliente"] = "lista"
                    st.rerun()
        return

    if st.session_state["accion_cliente"] == "editar":
        if st.button("← Volver a la lista", key="btn_volver_edit"):
            st.session_state["accion_cliente"] = "lista"
            st.rerun()

        cli = next((c for c in clientes_lista if c.get("id") == st.session_state["cliente_activo_id"]), None)
        if not cli:
            st.session_state["accion_cliente"] = "lista"
            st.rerun()

        st.markdown(f"<h2 class='main-title'>Editar Cliente</h2>", unsafe_allow_html=True)
        with st.form("form_editar_cliente"):
            c1, c2 = st.columns(2)
            with c1:
                n = st.text_input("Nombre *", value=cli.get("nombre", ""))
                e = st.text_input("Correo electrónico *", value=cli.get("email", ""))
                d = st.text_input("Dirección", value=cli.get("direccion", ""))
            with c2:
                a = st.text_input("Apellido *", value=cli.get("apellido", ""))
                t = st.text_input("Teléfono *", value=cli.get("telefono", ""))
            notas = st.text_area("Notas", value=cli.get("notas", ""))
            
            if st.form_submit_button("Actualizar Cliente", use_container_width=True):
                cli["nombre"] = n.strip()
                cli["apellido"] = a.strip()
                cli["email"] = e.strip()
                cli["telefono"] = t.strip()
                cli["direccion"] = d.strip()
                cli["notas"] = notas.strip()
                guardar_json("clientes.json", {"clientes": clientes_lista})
                st.success("¡Cliente actualizado!")
                st.session_state["accion_cliente"] = "lista"
                st.rerun()
        return

    if st.session_state["accion_cliente"] == "historial":
        if st.button("← Volver a la lista", key="btn_volver_hist"):
            st.session_state["accion_cliente"] = "lista"
            st.rerun()

        cli = next((c for c in clientes_lista if c.get("id") == st.session_state["cliente_activo_id"]), None)
        if not cli:
            st.session_state["accion_cliente"] = "lista"
            st.rerun()

        st.markdown(f"<h2 class='main-title'>Historial de {formatear_nombre_completo(cli.get('nombre'), cli.get('apellido'))}</h2>", unsafe_allow_html=True)
        st.markdown(f"<p style='color: #666;'>ID: {cli.get('id')} &nbsp;|&nbsp; ✉ {cli.get('email')} &nbsp;|&nbsp; 📞 {cli.get('telefono')}</p>", unsafe_allow_html=True)
        st.markdown("---")

        sesiones = cargar_json("sesiones.json").get("sesiones", [])
        ses_cliente = [s for s in sesiones if s.get("cliente_id") == cli.get("id")]
        ses_cliente_ids = [s.get("id") for s in ses_cliente]

        galerias_data = cargar_json("galerias.json").get("galerias", [])
        gal_cliente = [g for g in galerias_data if g.get("sesion_id") in ses_cliente_ids]
        fotos_data = cargar_json("fotos.json").get("fotos", [])

        st.markdown("<h3>📅 Sesiones del Cliente</h3>", unsafe_allow_html=True)
        if not ses_cliente:
            st.info("Este cliente no tiene sesiones registradas.")
        else:
            for s in ses_cliente:
                st.markdown(f"""
                    <div style="background:#FFF; border:1px solid #E5E0DA; padding:15px; border-radius:6px; margin-bottom:10px;">
                        <b>{s.get('tipo')}</b> — 📅 {s.get('fecha')} • 🕒 {s.get('hora')} • 📍 {s.get('lugar', 'Sin lugar')} <br>
                        <small>Estado: <b>{s.get('estado')}</b> &nbsp;|&nbsp; Ref: {s.get('id')}</small>
                    </div>
                """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("<h3>🖼 Galerías y Selecciones</h3>", unsafe_allow_html=True)
        if not gal_cliente:
            st.info("Este cliente no tiene galerías asociadas.")
        else:
            for g in gal_cliente:
                fotos_g = [f for f in fotos_data if f.get("galeria_id") == g.get("id")]
                sel_g = [f for f in fotos_g if f.get("seleccionada")]
                
                st.markdown(f"""
                    <div style="background:#FFF; border:1px solid #E5E0DA; padding:18px; border-radius:8px; margin-bottom:10px;">
                        <span style="font-size:16px; font-weight:700; color:#1C1C1E;">📁 {g.get('nombre')}</span><br>
                        <span style="font-size:13px; color:#555; display:inline-block; margin-top:4px;">Estado: <b>{g.get('estado')}</b> &nbsp;|&nbsp; Total fotos: {len(fotos_g)} &nbsp;|&nbsp; <strong style="color:#991B1B;">Seleccionadas: {len(sel_g)}</strong></span>
                    </div>
                """, unsafe_allow_html=True)

                if sel_g:
                    with st.expander(f"Ver lista de {len(sel_g)} fotos seleccionadas"):
                        for sf in sel_g:
                            st.markdown(f"- `{sf.get('nombre_original')}` (ID: {sf.get('id')})")
                
                if st.button(f"Abrir galería '{g.get('nombre')}'", key=f"hist_gal_{g.get('id')}"):
                    st.session_state["pagina_actual"] = "Galerías"
                    st.session_state["galeria_activa_id"] = g.get("id")
                    st.session_state["accion_galeria"] = "ver"
                    st.rerun()
        return

    col_t, col_b = st.columns([3, 1])
    with col_t: st.markdown('<div class="main-title">CLIENTES</div><p class="main-subtitle" style="margin-bottom:18px;">Gestiona tu relación con ellos.</p>', unsafe_allow_html=True)
    with col_b:
        st.write("")
        if st.button("+ Nuevo cliente", use_container_width=True):
            st.session_state["accion_cliente"] = "crear"
            st.rerun()

    busqueda = st.text_input("", placeholder="Buscar por nombre, apellido, correo electrónico o teléfono...", label_visibility="collapsed")
    st.write("")
    
    if busqueda:
        busqueda_lower = busqueda.lower()
        clientes_filtrados = [c for c in clientes_lista if busqueda_lower in f"{c.get('nombre')} {c.get('apellido')} {c.get('email')} {c.get('telefono')}".lower()]
    else:
        clientes_filtrados = clientes_lista

    if not clientes_filtrados:
        st.info("No se encontraron clientes.")
    else:
        for c in clientes_filtrados:
            st.markdown(f"""
                <div style="background:#FFF; border:1px solid #E5E0DA; padding:16px 20px; border-radius:8px; margin-bottom:10px;">
                    <span style="font-size:16px; font-weight:700; color:#1C1C1E; display:block;">{formatear_nombre_completo(c.get('nombre'), c.get('apellido'))} <span style="font-size:11px; color:#888;">({c.get('id')})</span></span>
                    <span style="font-size:13px; color:#555; display:inline-block; margin-top:4px; margin-right:20px;">✉ {c.get('email')}</span>
                    <span style="font-size:13px; color:#555; display:inline-block; margin-top:4px;">📞 {c.get('telefono')}</span>
                </div>
            """, unsafe_allow_html=True)
            
            b1, b2, b3, _ = st.columns([1, 1, 1, 3])
            with b1:
                if st.button("Ver cliente", key=f"hist_{c.get('id')}"):
                    st.session_state["cliente_activo_id"] = c.get("id")
                    st.session_state["accion_cliente"] = "historial"
                    st.rerun()
            with b2:
                if st.button("Editar", key=f"edit_cli_{c.get('id')}"):
                    st.session_state["cliente_activo_id"] = c.get("id")
                    st.session_state["accion_cliente"] = "editar"
                    st.rerun()
            with b3:
                if st.button("Eliminar", key=f"del_cli_{c.get('id')}"):
                    clientes_lista = [x for x in clientes_lista if x.get("id") != c.get("id")]
                    guardar_json("clientes.json", {"clientes": clientes_lista})
                    st.success("Cliente eliminado.")
                    st.rerun()
            st.markdown("<hr style='margin: 15px 0;'>", unsafe_allow_html=True)


# ==========================================
# MÓDULO SESIONES
# ==========================================
def generar_nuevo_id_sesion(sesiones):
    if not sesiones: return "SES-001"
    nums = []
    for s in sesiones:
        try: nums.append(int(s.get("id", "SES-000").split("-")[1]))
        except: pass
    siguiente = max(nums) + 1 if nums else 1
    return f"SES-{siguiente:03d}"

def mostrar_modulo_sesiones():
    if "accion_sesion" not in st.session_state: st.session_state["accion_sesion"] = "lista"
    if "sesion_activa_id" not in st.session_state: st.session_state["sesion_activa_id"] = None

    st.markdown(f'<div class="top-black-bar"><span>{st.session_state.get("nombre_usuario", "Ana")} &nbsp;• &nbsp; Módulo de Sesiones</span></div>', unsafe_allow_html=True)
    clientes_data = cargar_json("clientes.json").get("clientes", [])
    sesiones_data = cargar_json("sesiones.json").get("sesiones", [])

    if st.session_state["accion_sesion"] == "crear":
        if st.button("← Volver a la lista", key="btn_volver_crear_sesion"):
            st.session_state["accion_sesion"] = "lista"
            st.rerun()

        st.markdown("<h2 class='main-title'>Nueva sesión</h2>", unsafe_allow_html=True)
        if not clientes_data:
            st.warning("Debes crear al menos un cliente primero.")
            return

        with st.form("form_crear_sesion"):
            nombres_clientes = {f"{formatear_nombre_completo(c.get('nombre'), c.get('apellido'))} ({c.get('id')})": c.get("id") for c in clientes_data}
            cli_sel = st.selectbox("Cliente *", list(nombres_clientes.keys()))
            
            c1, c2 = st.columns(2)
            with c1:
                tipo = st.selectbox("Tipo *", ["Boda", "Pareja", "Familiar", "Retrato", "Otro"])
                fec = st.date_input("Fecha *")
                lug = st.text_input("Lugar")
            with c2:
                st.markdown("<label style='font-weight: 600; color: #1C1C1E; font-size: 13px;'>Hora *</label>", unsafe_allow_html=True)
                ch, cm, cap = st.columns(3)
                with ch: h = st.selectbox("H", [f"{i:02d}" for i in range(1, 13)], index=9)
                with cm: m = st.selectbox("M", [f"{i:02d}" for i in range(60)])
                with cap: ap = st.selectbox("AM/PM", ["AM", "PM"])
                est = st.selectbox("Estado *", ["Programada", "Realizada", "Cancelada", "Reprogramada"])
                
            notas = st.text_area("Notas")
            
            c_b1, c_b2, _ = st.columns([1.2, 1, 3])
            with c_b1: guardar = st.form_submit_button("Guardar sesión", use_container_width=True)
            with c_b2: cancelar = st.form_submit_button("Cancelar", use_container_width=True)

            if cancelar:
                st.session_state["accion_sesion"] = "lista"
                st.rerun()

            if guardar:
                nid = generar_nuevo_id_sesion(sesiones_data)
                sesiones_data.append({
                    "id": nid, "cliente_id": nombres_clientes[cli_sel], "tipo": tipo, 
                    "fecha": fec.isoformat(), "hora": f"{h}:{m} {ap}", "lugar": lug.strip(), 
                    "estado": est, "notas": notas.strip(), "fecha_creacion": date.today().isoformat()
                })
                guardar_json("sesiones.json", {"sesiones": sesiones_data})
                st.session_state["accion_sesion"] = "lista"
                st.rerun()
        return

    if st.session_state["accion_sesion"] == "editar":
        if st.button("← Volver a la lista", key="btn_volver_edit_ses"):
            st.session_state["accion_sesion"] = "lista"
            st.rerun()

        ses = next((s for s in sesiones_data if s.get("id") == st.session_state["sesion_activa_id"]), None)
        if not ses:
            st.session_state["accion_sesion"] = "lista"
            st.rerun()

        st.markdown(f"<h2 class='main-title'>Editar Sesión</h2>", unsafe_allow_html=True)
        with st.form("form_editar_sesion"):
            nombres_clientes = {f"{formatear_nombre_completo(c.get('nombre'), c.get('apellido'))} ({c.get('id')})": c.get("id") for c in clientes_data}
            cli_actual = next((k for k, v in nombres_clientes.items() if v == ses.get("cliente_id")), list(nombres_clientes.keys())[0] if nombres_clientes else "")
            cli_sel = st.selectbox("Cliente *", list(nombres_clientes.keys()), index=list(nombres_clientes.keys()).index(cli_actual) if cli_actual in nombres_clientes else 0)
            
            c1, c2 = st.columns(2)
            with c1:
                tipos_opts = ["Boda", "Pareja", "Familiar", "Retrato", "Otro"]
                tipo = st.selectbox("Tipo *", tipos_opts, index=tipos_opts.index(ses.get("tipo")) if ses.get("tipo") in tipos_opts else 0)
                lug = st.text_input("Lugar", value=ses.get("lugar", ""))
            with c2:
                estados_opts = ["Programada", "Realizada", "Cancelada", "Reprogramada"]
                est = st.selectbox("Estado *", estados_opts, index=estados_opts.index(ses.get("estado")) if ses.get("estado") in estados_opts else 0)
            
            notas = st.text_area("Notas", value=ses.get("notas", ""))
            
            if st.form_submit_button("Actualizar Sesión", use_container_width=True):
                ses["cliente_id"] = nombres_clientes[cli_sel]
                ses["tipo"] = tipo
                ses["lugar"] = lug.strip()
                ses["estado"] = est
                ses["notas"] = notas.strip()
                guardar_json("sesiones.json", {"sesiones": sesiones_data})
                st.success("¡Sesión actualizada!")
                st.session_state["accion_sesion"] = "lista"
                st.rerun()
        return

    col_t, col_b = st.columns([3, 1])
    with col_t: st.markdown('<div class="main-title">SESIONES</div><p class="main-subtitle" style="margin-bottom:12px;">Organiza tus sesiones fotográficas y mantén cada trabajo bajo control.</p>', unsafe_allow_html=True)
    with col_b:
        st.write("")
        if st.button("+ Nueva sesión", use_container_width=True):
            st.session_state["accion_sesion"] = "crear"
            st.rerun()

    total_s = len(sesiones_data)
    prog_s = sum(1 for s in sesiones_data if s.get("estado") == "Programada")
    real_s = sum(1 for s in sesiones_data if s.get("estado") == "Realizada")
    canc_s = sum(1 for s in sesiones_data if s.get("estado") == "Cancelada")
    repro_s = sum(1 for s in sesiones_data if s.get("estado") == "Reprogramada")

    st.markdown(f"""
        <div style="font-size: 13px; color: #555; margin-bottom: 15px; font-weight: 500;">
            <b>{total_s} Sesiones</b> &nbsp;•&nbsp; 
            <span style="color: #2E5A36;">{prog_s} Programadas</span> &nbsp;•&nbsp; 
            <span>{real_s} Realizadas</span> &nbsp;•&nbsp; 
            <span style="color: #991B1B;">{canc_s} Canceladas</span> &nbsp;•&nbsp; 
            <span>{repro_s} Reprogramadas</span>
        </div>
    """, unsafe_allow_html=True)

    busqueda_ses = st.text_input("", placeholder="Buscar por tipo, lugar o notas...", label_visibility="collapsed")
    st.write("")

    if busqueda_ses:
        b_low = busqueda_ses.lower()
        sesiones_filtradas = [s for s in sesiones_data if b_low in f"{s.get('tipo')} {s.get('lugar')} {s.get('notas')}".lower()]
    else:
        sesiones_filtradas = sesiones_data

    if not sesiones_filtradas:
        st.info("No hay sesiones registradas.")
    else:
        for s in sesiones_filtradas:
            cli = next((c for c in clientes_data if c.get("id") == s.get("cliente_id")), None)
            nom = formatear_nombre_completo(cli.get("nombre"), cli.get("apellido")) if cli else "Cliente general"
            
            st.markdown(f"""
                <div style="background:#FFF; border:1px solid #E5E0DA; padding:18px 22px; border-radius:8px; margin-bottom:10px;">
                    <span style="font-size:16px; font-weight:700; color:#1C1C1E;">{s.get('tipo')} — {nom}</span><br>
                    <span style="font-size:13px; color:#666; display:inline-block; margin-top:5px;">📅 {s.get('fecha')} &nbsp;•&nbsp; 🕒 {s.get('hora')} &nbsp;•&nbsp; 📍 {s.get('lugar', 'Sin lugar')}</span><br>
                    <span style="font-size:11.5px; color:#888; display:inline-block; margin-top:4px;">Cliente ID: {s.get('cliente_id', 'N/A')} &nbsp;|&nbsp; Ref: {s.get('id')}</span>
                </div>
            """, unsafe_allow_html=True)
            
            b1, b2, _ = st.columns([1, 1, 4])
            with b1:
                if st.button("Ver sesión", key=f"ver_ses_{s.get('id')}"):
                    st.session_state["pagina_actual"] = "Galerías"
                    st.session_state["accion_galeria"] = "lista"
                    st.rerun()
            with b2:
                if st.button("Editar", key=f"edit_ses_{s.get('id')}"):
                    st.session_state["sesion_activa_id"] = s.get("id")
                    st.session_state["accion_sesion"] = "editar"
                    st.rerun()
            st.markdown("<hr style='margin: 15px 0;'>", unsafe_allow_html=True)


# ==========================================
# MÓDULO GALERÍAS
# ==========================================
def generar_id_galeria(galerias):
    if not galerias: return "GAL-001"
    nums = [int(g.get("id", "GAL-000").split("-")[1]) for g in galerias if "-" in g.get("id", "")]
    return f"GAL-{(max(nums) + 1):03d}" if nums else "GAL-001"

def mostrar_modulo_galerias():
    if "accion_galeria" not in st.session_state: st.session_state["accion_galeria"] = "lista"
    if "galeria_activa_id" not in st.session_state: st.session_state["galeria_activa_id"] = None
    
    st.markdown(f'<div class="top-black-bar"><span>{st.session_state.get("nombre_usuario", "Ana")} &nbsp;• &nbsp; Módulo de Galerías</span></div>', unsafe_allow_html=True)
    
    gal_data = cargar_json("galerias.json")
    galerias = gal_data.get("galerias", [])
    ses_data = cargar_json("sesiones.json").get("sesiones", [])
    cli_data = cargar_json("clientes.json").get("clientes", [])
    fotos_data = cargar_json("fotos.json").get("fotos", [])

    if st.session_state["accion_galeria"] == "crear":
        if st.button("← Volver", key="btn_vol"):
            st.session_state["accion_galeria"] = "lista"
            st.rerun()
            
        st.markdown('<h2 class="main-title">NUEVA GALERÍA</h2>', unsafe_allow_html=True)
        
        if not ses_data:
            st.warning("Necesitas crear al menos una Sesión antes de crear una galería.")
            return

        with st.form("form_crear_gal"):
            opts_sesion = []
            for s in ses_data:
                cli = next((c for c in cli_data if c.get("id") == s.get("cliente_id")), {})
                nom = formatear_nombre_completo(cli.get("nombre"), cli.get("apellido"))
                opts_sesion.append(f"{s.get('tipo')} — {nom} ({s.get('fecha')}) | ID: {s.get('id')}")
                
            sesion_sel = st.selectbox("Asociar a Sesión *", opts_sesion)
            nombre = st.text_input("Nombre de la Galería *", placeholder="Ej. Boda María & Carlos")
            desc = st.text_area("Descripción (opcional)")
            estado = st.selectbox("Estado", ["Borrador", "Publicada", "Cerrada"])
            
            if st.form_submit_button("Crear Galería"):
                if not nombre:
                    st.error("El nombre es obligatorio.")
                else:
                    ses_id = sesion_sel.split("ID: ")[1]
                    nuevo_id = generar_id_galeria(galerias)
                    nueva_gal = {
                        "id": nuevo_id, "sesion_id": ses_id, "nombre": nombre.strip(),
                        "descripcion": desc.strip(), "portada": "", "estado": estado,
                        "token": str(uuid.uuid4().hex), "fecha_creacion": date.today().isoformat()
                    }
                    galerias.append(nueva_gal)
                    guardar_json("galerias.json", {"galerias": galerias})
                    st.session_state["galeria_activa_id"] = nuevo_id
                    st.session_state["accion_galeria"] = "ver"
                    st.rerun()
        return

    if st.session_state["accion_galeria"] == "ver":
        gal = next((g for g in galerias if g.get("id") == st.session_state["galeria_activa_id"]), None)
        if not gal:
            st.session_state["accion_galeria"] = "lista"
            st.rerun()

        if st.button("← Volver a todas las galerías", key="btn_vol_ver"):
            st.session_state["accion_galeria"] = "lista"
            st.rerun()

        fotos_galeria = [f for f in fotos_data if f.get("galeria_id") == gal.get("id")]
        seleccionadas = [f for f in fotos_galeria if f.get("seleccionada")]
        
        st.markdown(f'<h2 class="main-title">{gal.get("nombre")}</h2>', unsafe_allow_html=True)
        st.markdown(f'<p style="color: #666;">ID: {gal.get("id")} &nbsp;•&nbsp; Estado: <strong>{gal.get("estado")}</strong> &nbsp;•&nbsp; <strong>{len(seleccionadas)} de {len(fotos_galeria)} fotografías seleccionadas</strong></p>', unsafe_allow_html=True)
        
        host = obtener_url_base()
        enlace = f"{host}/?galeria={gal.get('id')}&token={gal.get('token')}"
        st.info(f"**Enlace Privado para Cliente:**\n{enlace}")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            estado_actual = gal.get("estado", "Borrador")
            estados_posibles = ["Borrador", "Publicada", "Cerrada"]
            idx_estado = estados_posibles.index(estado_actual) if estado_actual in estados_posibles else 0
            
            nuevo_est = st.selectbox("Cambiar Estado", estados_posibles, index=idx_estado)
            if nuevo_est != gal.get("estado"):
                gal["estado"] = nuevo_est
                guardar_json("galerias.json", {"galerias": galerias})
                st.success("Estado actualizado.")
                st.rerun()
                
        with col2:
            st.markdown('<div class="btn-action-primary">', unsafe_allow_html=True)
            if st.button("Preparar Selección para Edición", use_container_width=True):
                if not seleccionadas:
                    st.warning("No hay fotos seleccionadas.")
                else:
                    prefijo = obtener_prefijo_usuario()
                    dir_dest = os.path.join("imagenes", prefijo, "seleccionadas", gal.get("id"))
                    os.makedirs(dir_dest, exist_ok=True)
                    for f in seleccionadas:
                        orig = f.get("archivo_original", "")
                        if orig and os.path.exists(orig):
                            shutil.copy2(orig, dir_dest)
                    st.success(f"¡{len(seleccionadas)} archivos originales copiados a: {dir_dest}!")
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("---")

        with st.expander("🔍 Ver seleccionadas e Identificación de Originales"):
            if not seleccionadas:
                st.info("El cliente aún no ha seleccionado ninguna fotografía.")
            else:
                for f in seleccionadas:
                    st.markdown(f"- **{f.get('id')}** ➔ Original: `{f.get('nombre_original')}`")

        st.markdown("---")
        
        modo_vista = st.radio("Filtrar vista de fotos", ["Todas", "Solo seleccionadas"], horizontal=True)
        fotos_a_mostrar = seleccionadas if modo_vista == "Solo seleccionadas" else fotos_galeria
        
        archivos = st.file_uploader("Subir nuevas fotografías", accept_multiple_files=True)
        if archivos:
            if st.button("Procesar Archivos"):
                with st.spinner("Procesando y generando marcas de agua..."):
                    procesadas = procesar_archivos_subidos(gal.get("id"), archivos)
                st.success(f"{procesadas} fotos subidas exitosamente.")
                st.rerun()

        st.markdown(f'<h3>Fotografías ({len(fotos_a_mostrar)})</h3>', unsafe_allow_html=True)
        if not fotos_a_mostrar:
            st.info("No hay fotografías para mostrar.")
        else:
            cols = st.columns(4)
            for i, foto in enumerate(fotos_a_mostrar):
                with cols[i % 4]:
                    es_portada = gal.get("portada") == foto.get("id")
                    sel_text = "♥ Seleccionada" if foto.get("seleccionada") else ""
                    borde = "border: 2px solid #D4B8B1;" if foto.get("seleccionada") else ""
                    
                    st.markdown(f'<div class="photo-card" style="{borde}">', unsafe_allow_html=True)
                    prev_path = foto.get("archivo_preview", "")
                    if prev_path and os.path.exists(prev_path):
                        img_b64 = obtener_base64_imagen(prev_path)
                        st.markdown(f'<img src="data:image/jpeg;base64,{img_b64}">', unsafe_allow_html=True)
                    
                    st.markdown(f'<div class="photo-id">{foto.get("nombre_original")}</div>', unsafe_allow_html=True)
                    if sel_text: st.markdown(f'<div style="color: #991B1B; font-weight: bold; font-size: 11px;">{sel_text}</div>', unsafe_allow_html=True)
                    if es_portada: st.markdown('<div style="color: #2E5A36; font-weight: bold; font-size: 11px;">[ PORTADA ]</div>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    if not es_portada:
                        if st.button("Fijar portada", key=f"port_{foto.get('id', i)}", use_container_width=True):
                            gal["portada"] = foto.get("id")
                            if prev_path and os.path.exists(prev_path):
                                prefijo = obtener_prefijo_usuario()
                                os.makedirs(os.path.join("imagenes", prefijo, "portadas"), exist_ok=True)
                                shutil.copy2(prev_path, os.path.join("imagenes", prefijo, "portadas", f"{gal.get('id')}.jpg"))
                            guardar_json("galerias.json", {"galerias": galerias})
                            st.rerun()
        return

    col_t, col_b = st.columns([3, 1])
    with col_t:
        st.markdown('<div class="main-title">GALERÍAS</div><div class="main-subtitle" style="margin-bottom: 20px;">Gestiona, comparte y revisa selecciones de clientes.</div>', unsafe_allow_html=True)
    with col_b:
        st.write("")
        st.markdown('<div class="btn-action-primary">', unsafe_allow_html=True)
        if st.button("+ Nueva Galería", use_container_width=True):
            st.session_state["accion_galeria"] = "crear"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    if not galerias:
        st.info("No tienes galerías registradas.")
    else:
        for gal in reversed(galerias):
            fotos_g = [f for f in fotos_data if f.get("galeria_id") == gal.get("id")]
            sel = sum(1 for f in fotos_g if f.get("seleccionada"))
            
            c_img, c_info, c_act = st.columns([1, 3, 1.5])
            with c_img:
                prefijo = obtener_prefijo_usuario()
                portada_path = os.path.join("imagenes", prefijo, "portadas", f"{gal.get('id')}.jpg")
                if os.path.exists(portada_path):
                    st.image(portada_path, use_container_width=True)
                else:
                    st.markdown('<div style="width:100%; height:100px; background:#F4F2EE; border-radius:4px; display:flex; align-items:center; justify-content:center; color:#AAA; font-size:12px;">Sin Portada</div>', unsafe_allow_html=True)
            with c_info:
                st.markdown(f'<span style="font-size:18px; font-weight:700;">{gal.get("nombre")}</span>', unsafe_allow_html=True)
                est = gal.get("estado", "Borrador")
                bg_c = "#EBF3ED" if est=="Publicada" else ("#F4F2EE" if est=="Borrador" else "#FDF2F2")
                tx_c = "#2E5A36" if est=="Publicada" else ("#666666" if est=="Borrador" else "#991B1B")
                st.markdown(f'<span class="status-badge" style="background:{bg_c}; color:{tx_c};">{est.upper()}</span>', unsafe_allow_html=True)
                st.markdown(f'<span style="font-size:13px; color:#666;">{len(fotos_g)} fotografías &nbsp;|&nbsp; <strong>{sel} seleccionadas</strong></span>', unsafe_allow_html=True)
            with c_act:
                st.write("")
                if st.button("Abrir Galería", key=f"abrir_{gal.get('id')}", use_container_width=True):
                    st.session_state["galeria_activa_id"] = gal.get("id")
                    st.session_state["accion_galeria"] = "ver"
                    st.rerun()
            st.markdown("<hr style='margin: 10px 0;'>", unsafe_allow_html=True)


# ==========================================
# VISTAS PRIVADAS PARA CLIENTES (GALERÍA Y ÁLBUM)
# ==========================================
def mostrar_vista_cliente(galeria_id, token):
    cargar_css(autenticado=False, es_cliente=True)

    ruta_usuarios = os.path.join("datos", "usuarios.json")
    usuarios_data = []
    if os.path.exists(ruta_usuarios):
        with open(ruta_usuarios, "r", encoding="utf-8") as f:
            usuarios_data = json.load(f).get("usuarios", [])

    galeria_encontrada = None
    pref_dueno = None

    for u in usuarios_data:
        correo_u = u.get("correo")
        if not correo_u:
            continue
        pref = correo_u.replace("@", "_").replace(".", "_")
        ruta_gal_u = os.path.join("datos", f"{pref}_galerias.json")
        if os.path.exists(ruta_gal_u):
            with open(ruta_gal_u, "r", encoding="utf-8") as f:
                gals = json.load(f).get("galerias", [])
                match = next((g for g in gals if g.get("id") == galeria_id and g.get("token") == token), None)
                if match:
                    galeria_encontrada = match
                    pref_dueno = pref
                    break

    if not galeria_encontrada:
        st.error("Enlace privado inválido o galería no encontrada.")
        return

    if galeria_encontrada.get("estado") == "Borrador":
        st.warning("Esta galería aún no ha sido publicada por tu fotógrafo.")
        return

    st.markdown(f"""
        <div class="client-header">
            <div class="client-brand">LUEUR PHOTOGRAPHY</div>
            <div class="client-title">{galeria_encontrada.get("nombre")}</div>
            <p style="color: #666; margin-top: 10px; font-size: 14px;">Haz clic en el corazón de cada foto para hacer tu selección</p>
        </div>
    """, unsafe_allow_html=True)

    posibles_rutas = []
    if pref_dueno:
        posibles_rutas.append(os.path.join("datos", f"{pref_dueno}_fotos.json"))
    if os.path.exists("datos"):
        for archivo in os.listdir("datos"):
            if archivo.endswith("fotos.json"):
                ruta_cand = os.path.join("datos", archivo)
                if ruta_cand not in posibles_rutas:
                    posibles_rutas.append(ruta_cand)

    ruta_fotos_activa = None
    fotos_data = []
    fotos_galeria = []

    for r_fotos in posibles_rutas:
        if os.path.exists(r_fotos):
            with open(r_fotos, "r", encoding="utf-8") as f:
                data_tmp = json.load(f).get("fotos", [])
                encontradas = [ft for ft in data_tmp if ft.get("galeria_id") == galeria_id]
                if encontradas:
                    ruta_fotos_activa = r_fotos
                    fotos_data = data_tmp
                    fotos_galeria = encontradas
                    break

    if not fotos_galeria:
        st.info("No hay fotografías procesadas en esta galería.")
        return

    cols = st.columns(3)
    for i, foto in enumerate(fotos_galeria):
        with cols[i % 3]:
            prev_path = foto.get("archivo_preview", "")
            orig_path = foto.get("archivo_original", "")
            ruta_mostrar = prev_path if (prev_path and os.path.exists(prev_path)) else orig_path

            if ruta_mostrar and os.path.exists(ruta_mostrar):
                b64 = obtener_base64_imagen(ruta_mostrar)
                sel = foto.get("seleccionada", False)
                border_css = "border: 2px solid #D4B8B1;" if sel else "border: 1px solid #E5E0DA;"
                st.markdown(f'''
                    <div class="photo-card" style="{border_css}">
                        <img src="data:image/jpeg;base64,{b64}">
                        <div class="photo-id">{foto.get("nombre_original")}</div>
                    </div>
                ''', unsafe_allow_html=True)

                btn_label = "♥ Seleccionada" if sel else "♡ Seleccionar"
                if st.button(btn_label, key=f"cli_sel_{foto.get('id')}", use_container_width=True):
                    foto["seleccionada"] = not sel
                    if ruta_fotos_activa:
                        with open(ruta_fotos_activa, "w", encoding="utf-8") as f:
                            json.dump({"fotos": fotos_data}, f, indent=4, ensure_ascii=False)
                    st.rerun()
def mostrar_vista_cliente_album(album_id, token):
    cargar_css(autenticado=False, es_cliente=True)

    album_encontrado = None
    if os.path.exists("datos"):
        for archivo in os.listdir("datos"):
            if archivo.endswith("albumes.json"):
                ruta_alb_u = os.path.join("datos", archivo)
                try:
                    with open(ruta_alb_u, "r", encoding="utf-8") as f:
                        albs = json.load(f).get("albumes", [])
                        match = next((a for a in albs if a.get("id") == album_id and a.get("token") == token), None)
                        if match:
                            album_encontrado = match
                            break
                except Exception:
                    continue

    if not album_encontrado:
        st.error("Enlace privado inválido o álbum no encontrado.")
        return

    if album_encontrado.get("estado") == "Borrador":
        st.warning("Este álbum aún no ha sido publicado por tu fotógrafo.")
        return

    renderizar_grid_segun_diseno(album_encontrado)


# ==========================================
# MÓDULO ÁLBUMES (CLON PIXIESET REAL)
# ==========================================
def generar_id_album(albumes):
    if not albumes: return "ALB-001"
    nums = [int(a.get("id", "ALB-000").split("-")[1]) for a in albumes if "-" in a.get("id", "")]
    return f"ALB-{(max(nums) + 1):03d}" if nums else "ALB-001"

def aplicar_marca_agua_album(ruta_imagen, album):
    import io
    try:
        img = Image.open(ruta_imagen)
        img = ImageOps.exif_transpose(img).convert("RGBA")
        img.thumbnail((1600, 1600), Image.Resampling.LANCZOS)

        texto = album.get("ma_texto", "LUEUR PHOTOGRAPHY").strip() or "LUEUR PHOTOGRAPHY"
        posicion = album.get("ma_posicion", "Inferior derecha")
        opacidad = int(album.get("ma_opacidad", 65))
        tamano = album.get("ma_tamano", "Mediano")
        estilo_fuente = album.get("ma_fuente", "Editorial (Georgia)")

        if estilo_fuente == "Minimalista (Espaciada)":
            texto = " ".join(list(texto.upper()))

        escala = {"Pequeño": 0.022, "Mediano": 0.032, "Grande": 0.048}.get(tamano, 0.032)
        if estilo_fuente == "Minimalista (Espaciada)":
            escala *= 0.78

        lado_base = min(img.width, img.height)
        fnt_size = max(14, int(lado_base * escala))

        mapa_fuentes = {
            "Editorial (Georgia)": ["georgia.ttf", "times.ttf", "DejaVuSerif.ttf"],
            "Cursiva Elegante": ["georgiai.ttf", "timesi.ttf", "DejaVuSerif-Italic.ttf"],
            "Firma / Manuscrita": ["segoesc.ttf", "gabriola.ttf", "georgiai.ttf", "DejaVuSerif-Italic.ttf"],
            "Moderna (Sans)": ["segoeui.ttf", "arial.ttf", "calibri.ttf", "DejaVuSans.ttf"],
            "Minimalista (Espaciada)": ["segoeuil.ttf", "arial.ttf", "calibri.ttf", "DejaVuSans.ttf"],
            "Analógica (Máquina)": ["cour.ttf", "consola.ttf", "DejaVuSansMono.ttf"]
        }

        fnt = None
        for archivo_fnt in mapa_fuentes.get(estilo_fuente, ["georgia.ttf", "arial.ttf"]):
            rutas_posibles = [
                os.path.join("recursos", "fuentes", archivo_fnt),
                archivo_fnt,
                f"/usr/share/fonts/truetype/dejavu/{archivo_fnt}"
            ]
            for ruta_f in rutas_posibles:
                try:
                    fnt = ImageFont.truetype(ruta_f, fnt_size)
                    break
                except Exception:
                    continue
            if fnt is not None:
                break
        if fnt is None:
            fnt = ImageFont.load_default()

        alpha = int((opacidad / 100) * 255)
        sombra_alpha = int(alpha * 0.45)

        dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        bbox = dummy.textbbox((0, 0), texto, font=fnt)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]

        pad = 22
        capa_txt = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
        d_txt = ImageDraw.Draw(capa_txt)
        ox, oy = pad - bbox[0], pad - bbox[1]
        d_txt.text((ox + 2, oy + 2), texto, font=fnt, fill=(0, 0, 0, sombra_alpha))
        d_txt.text((ox, oy), texto, font=fnt, fill=(255, 255, 255, alpha))

        if posicion == "Lateral izquierdo":
            capa_txt = capa_txt.rotate(90, expand=True)
        elif posicion == "Lateral derecho":
            capa_txt = capa_txt.rotate(-90, expand=True)

        cw, ch = capa_txt.size
        mx = int(img.width * 0.03)
        my = int(img.height * 0.03)

        if posicion == "Inferior centro":
            x, y = (img.width - cw) // 2, img.height - ch - my
        elif posicion == "Inferior izquierda":
            x, y = mx, img.height - ch - my
        elif posicion == "Inferior derecha":
            x, y = img.width - cw - mx, img.height - ch - my
        elif posicion == "Lateral izquierdo":
            x, y = mx, (img.height - ch) // 2
        elif posicion == "Lateral derecho":
            x, y = img.width - cw - mx, (img.height - ch) // 2
        else:
            x, y = (img.width - cw) // 2, (img.height - ch) // 2

        capa_final = Image.new("RGBA", img.size, (0, 0, 0, 0))
        capa_final.paste(capa_txt, (int(x), int(y)), capa_txt)
        combinada = Image.alpha_composite(img, capa_final).convert("RGB")

        buf = io.BytesIO()
        combinada.save(buf, format="JPEG", quality=88)
        return base64.b64encode(buf.getvalue()).decode()
    except Exception:
        return obtener_base64_imagen(ruta_imagen)

def renderizar_grid_segun_diseno(album):
    fotos = album.get("fotografias", [])
    if not fotos:
        st.info("No hay fotografías en este álbum.")
        return

    portada = album.get("portada_estilo", "Novela")
    color = album.get("color_tema", "Claro")
    g_tamano = album.get("grid_tamano", "Regular")
    g_espacio = album.get("grid_espaciado", "Regular")
    titulo = album.get("nombre", "Álbum Fotográfico")
    ma_activa = album.get("ma_activa", False)
    ma_en_descarga = album.get("ma_en_descarga", True)

    mapa_colores = {
        "Claro": {"bg": "#FFFFFF", "text": "#1C1C1E", "accent": "#8C7A6B"},
        "Oro": {"bg": "#F5F1EB", "text": "#5E5246", "accent": "#A38F7A"},
        "Rosa": {"bg": "#F7EAEB", "text": "#4A3B3B", "accent": "#997A7A"},
        "Terracota": {"bg": "#D9C7B8", "text": "#4A3F35", "accent": "#7A6352"},
        "Arena": {"bg": "#EBE7DF", "text": "#42403B", "accent": "#858175"},
        "Oliva": {"bg": "#E1E3DB", "text": "#3A4036", "accent": "#727A68"}
    }
    tema = mapa_colores.get(color, mapa_colores["Claro"])

    cols = "2" if g_tamano == "Grande" else "3"
    if g_espacio == "Sin espaciado": gap = "0px"
    elif g_espacio == "Amplio": gap = "32px"
    else: gap = "10px"

    st.markdown(f"""
        <style>
        .stApp, .main {{ background-color: {tema['bg']} !important; }}
        
        .portada-container {{
            width: 100%;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 60px 20px 80px 20px;
            color: {tema['text']};
            text-align: center;
        }}
        .portada-titulo {{
            font-family: 'Playfair Display', serif;
            font-size: 42px;
            font-weight: 700;
            letter-spacing: 3px;
            margin-bottom: 15px;
        }}
        .portada-sub {{
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 6px;
            color: {tema['accent']};
            font-weight: 600;
        }}
        .portada-marco {{
            border: 12px solid {tema['text']};
            padding: 40px;
            margin-bottom: 30px;
        }}
        .portada-linea {{
            width: 60px;
            height: 2px;
            background-color: {tema['accent']};
            margin: 25px auto;
        }}

        .pixieset-grid {{
            column-count: {cols};
            column-gap: {gap};
            width: 100%;
            max-width: 1300px;
            margin: 0 auto;
            padding: 0 20px;
        }}
        @media (max-width: 800px) {{ .pixieset-grid {{ column-count: 2; }} }}
        @media (max-width: 500px) {{ .pixieset-grid {{ column-count: 1; }} }}
        
        .pixieset-item {{
            break-inside: avoid;
            margin-bottom: {gap};
            position: relative;
            border-radius: 2px;
            overflow: hidden;
        }}
        .pixieset-item img {{
            width: 100%;
            height: auto;
            display: block;
            transition: transform 0.5s ease;
        }}
        .pixieset-item:hover img {{ transform: scale(1.02); }}
        
        .btn-descarga-hover {{
            position: absolute;
            bottom: 15px;
            right: 15px;
            width: 40px;
            height: 40px;
            background: rgba(255, 255, 255, 0.9);
            color: #1C1C1E !important;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            opacity: 0;
            transition: all 0.2s ease;
            box-shadow: 0 4px 15px rgba(0,0,0,0.15);
            z-index: 10;
        }}
        .pixieset-item:hover .btn-descarga-hover {{ opacity: 1; }}
        .btn-descarga-hover:hover {{ background: #1C1C1E; color: #FFFFFF !important; transform: scale(1.05); }}
        </style>
    """, unsafe_allow_html=True)

    if portada == "Marco":
        st.markdown(f'<div class="portada-container"><div class="portada-marco"><div class="portada-titulo">{titulo}</div><div class="portada-sub">COLECCIÓN EXCLUSIVA</div></div></div>', unsafe_allow_html=True)
    elif portada == "Raya":
        st.markdown(f'<div class="portada-container"><div class="portada-titulo">{titulo}</div><div class="portada-linea"></div><div class="portada-sub">LUEUR PHOTOGRAPHY</div></div>', unsafe_allow_html=True)
    elif portada == "Diario":
        st.markdown(f'<div class="portada-container" style="text-align:left; align-items:flex-start; padding-left:10%;"><div class="portada-sub" style="margin-bottom:10px;">HISTORIA VISUAL</div><div class="portada-titulo" style="font-size:52px;">{titulo}</div></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="portada-container"><div class="portada-titulo">{titulo}</div><div class="portada-sub">COLECCIÓN EXCLUSIVA</div></div>', unsafe_allow_html=True)

    html_galeria = '<div class="pixieset-grid">'
    for f_item in fotos:
        ruta = f_item.get("ruta", "")
        if not os.path.exists(ruta): continue
        b64_vista = aplicar_marca_agua_album(ruta, album) if ma_activa else obtener_base64_imagen(ruta)
        b64_descarga = b64_vista if (ma_activa and ma_en_descarga) else obtener_base64_imagen(ruta)
        nombre_archivo = f_item.get("nombre", "fotografia.jpg")
        
        html_galeria += f"""<div class="pixieset-item">
<img src="data:image/jpeg;base64,{b64_vista}" loading="lazy">
<a href="data:image/jpeg;base64,{b64_descarga}" download="{nombre_archivo}" class="btn-descarga-hover" title="Descargar fotografía">
<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/></svg>
</a>
</div>"""
    html_galeria += '</div>'

    st.markdown(html_galeria, unsafe_allow_html=True)
def mostrar_modulo_albumes():
    if "accion_album" not in st.session_state: st.session_state["accion_album"] = "lista"
    if "album_activo_id" not in st.session_state: st.session_state["album_activo_id"] = None

    st.markdown(f'<div class="top-black-bar"><span>{st.session_state.get("nombre_usuario", "Ana")} &nbsp;• &nbsp; Módulo de Álbumes</span></div>', unsafe_allow_html=True)
    
    data_albumes = cargar_json("albumes.json")
    albumes_lista = data_albumes.get("albumes", [])
    clientes_data = cargar_json("clientes.json").get("clientes", [])
    sesiones_data = cargar_json("sesiones.json").get("sesiones", [])

    if st.session_state["accion_album"] == "crear":
        if st.button("← Volver a Álbumes", key="btn_volver_albumes"):
            st.session_state["accion_album"] = "lista"
            st.rerun()

        st.markdown("<h2 class='main-title'>CREAR NUEVO ÁLBUM</h2>", unsafe_allow_html=True)

        if not clientes_data or not sesiones_data:
            st.warning("Necesitas tener al menos un cliente y una sesión registrados.")
            return

        with st.form("form_crear_album_pro"):
            nombre_alb = st.text_input("Nombre del Álbum *")
            opts_cli = {f"{formatear_nombre_completo(c.get('nombre'), c.get('apellido'))} ({c.get('id')})": c.get("id") for c in clientes_data}
            cli_sel = st.selectbox("Cliente *", list(opts_cli.keys()))
            opts_ses = {f"{s.get('tipo')} — {s.get('fecha')} ({s.get('id')})": s.get("id") for s in sesiones_data}
            ses_sel = st.selectbox("Sesión asociada *", list(opts_ses.keys()))
            
            estado_inicial = st.selectbox("Estado", ["Borrador", "Publicado"])
            archivos_subidos = st.file_uploader("Selecciona los archivos editados", accept_multiple_files=True, type=["jpg", "jpeg", "png"])

            if st.form_submit_button("Crear y Organizar Álbum"):
                if not nombre_alb:
                    st.error("El nombre del álbum es obligatorio.")
                else:
                    nuevo_id = generar_id_album(albumes_lista)
                    prefijo = obtener_prefijo_usuario()
                    dir_album = os.path.join("imagenes", prefijo, "albumes", nuevo_id)
                    os.makedirs(dir_album, exist_ok=True)
                    
                    fotos_album = []
                    if archivos_subidos:
                        for idx_f, archivo in enumerate(archivos_subidos):
                            ruta_img = os.path.join(dir_album, archivo.name)
                            with open(ruta_img, "wb") as f: f.write(archivo.getbuffer())
                            fotos_album.append({
                                "id": f"ALB-FOTO-{idx_f+1:03d}",
                                "ruta": ruta_img.replace("\\", "/"),
                                "nombre": archivo.name,
                            })

                    nuevo_album = {
                        "id": nuevo_id,
                        "cliente_id": opts_cli[cli_sel],
                        "sesion_id": opts_ses[ses_sel],
                        "nombre": nombre_alb.strip(),
                        "estado": estado_inicial,
                        "token": str(uuid.uuid4().hex),
                        "fotografias": fotos_album,
                        "portada_estilo": "Novela",
                        "color_tema": "Claro",
                        "grid_tamano": "Regular",
                        "grid_espaciado": "Regular",
                        "fecha_creacion": date.today().isoformat()
                    }
                    albumes_lista.append(nuevo_album)
                    guardar_json("albumes.json", {"albumes": albumes_lista})
                    st.session_state["album_activo_id"] = nuevo_id
                    st.session_state["accion_album"] = "editar"
                    st.rerun()
        return

    if st.session_state["accion_album"] == "editar":
        alb = next((a for a in albumes_lista if a.get("id") == st.session_state["album_activo_id"]), None)
        if not alb:
            st.session_state["accion_album"] = "lista"
            st.rerun()

        if st.button("← Volver a la lista de Álbumes", key="btn_vol_ed"):
            st.session_state["accion_album"] = "lista"
            st.rerun()

        st.markdown(f"<h2 class='main-title'>{alb.get('nombre')}</h2>", unsafe_allow_html=True)
        host = "http://localhost:8501"
        enlace_privado = f"{host}/?album={alb.get('id')}&token={alb.get('token')}"
        st.info(f"🔗 **Enlace Privado para el Cliente:**\n`{enlace_privado}`")

        st.write("")
        seccion = st.radio("Sección", ["📁 Fotografías", "🎨 Diseño (Pixieset)", "👁️ Previsualización"], horizontal=True, label_visibility="collapsed")
        st.markdown("<hr style='margin: 15px 0;'>", unsafe_allow_html=True)

        if seccion == "📁 Fotografías":
            nuevos_archivos = st.file_uploader("Agregar más fotografías", accept_multiple_files=True, type=["jpg", "jpeg", "png"])
            if nuevos_archivos:
                prefijo = obtener_prefijo_usuario()
                dir_album = os.path.join("imagenes", prefijo, "albumes", alb.get("id"))
                os.makedirs(dir_album, exist_ok=True)
                for arch in nuevos_archivos:
                    r_img = os.path.join(dir_album, arch.name)
                    with open(r_img, "wb") as f: f.write(arch.getbuffer())
                    alb["fotografias"].append({"id": f"ALB-FOTO-{len(alb['fotografias'])+1:03d}", "ruta": r_img.replace("\\", "/"), "nombre": arch.name})
                guardar_json("albumes.json", {"albumes": albumes_lista})
                st.rerun()

            fotos_actuales = alb.get("fotografias", [])
            if fotos_actuales:
                cols_f = st.columns(4)
                for idx, f_item in enumerate(fotos_actuales):
                    with cols_f[idx % 4]:
                        st.markdown('<div class="photo-card">', unsafe_allow_html=True)
                        if os.path.exists(f_item.get("ruta", "")):
                            b64_img = obtener_base64_imagen(f_item.get("ruta"))
                            st.markdown(f'<img src="data:image/jpeg;base64,{b64_img}">', unsafe_allow_html=True)
                        if st.button("🗑️ Quitar", key=f"del_f_{idx}", use_container_width=True):
                            alb["fotografias"].pop(idx)
                            guardar_json("albumes.json", {"albumes": albumes_lista})
                            st.rerun()
                        st.markdown('</div>', unsafe_allow_html=True)

        elif seccion == "🎨 Diseño (Pixieset)":
            c_est, c_col = st.columns(2)
            with c_est:
                st.markdown("#### 🖼 Portada")
                opts_por = ["Novela", "Vintage", "Marco", "Raya", "Divisor", "Diario", "Sello", "Contorno"]
                sel_por = st.selectbox("Estilo de Portada", opts_por, index=opts_por.index(alb.get("portada_estilo", "Novela")) if alb.get("portada_estilo", "Novela") in opts_por else 0)
                
                st.markdown("<br>#### 🎨 Color", unsafe_allow_html=True)
                opts_col = ["Claro", "Oro", "Rosa", "Terracota", "Arena", "Oliva"]
                sel_col = st.selectbox("Tema de Color", opts_col, index=opts_col.index(alb.get("color_tema", "Claro")) if alb.get("color_tema", "Claro") in opts_col else 0)

            with c_col:
                st.markdown("#### ⊞ Cuadrícula")
                opts_tam = ["Regular", "Grande"]
                sel_tam = st.selectbox("Tamaño de miniaturas", opts_tam, index=opts_tam.index(alb.get("grid_tamano", "Regular")) if alb.get("grid_tamano", "Regular") in opts_tam else 0)
                
                opts_esp = ["Sin espaciado", "Regular", "Amplio"]
                sel_esp = st.selectbox("Espaciado de cuadrícula", opts_esp, index=opts_esp.index(alb.get("grid_espaciado", "Regular")) if alb.get("grid_espaciado", "Regular") in opts_esp else 1)

            st.markdown("<hr style='margin: 20px 0;'>", unsafe_allow_html=True)
            st.markdown("#### 💧 Marca de Agua del Álbum")
            ma_activa = st.toggle("Mostrar marca de agua en este álbum", value=alb.get("ma_activa", False))

            c_ma1, c_ma2 = st.columns(2)
            with c_ma1:
                ma_texto = st.text_input("Texto de la firma", value=alb.get("ma_texto", "LUEUR PHOTOGRAPHY"), disabled=not ma_activa)
                opts_pos = [
                    "Inferior derecha",
                    "Inferior izquierda",
                    "Inferior centro",
                    "Lateral izquierdo",
                    "Lateral derecho",
                    "Centro"
                ]
                pos_actual = alb.get("ma_posicion", "Inferior derecha")
                ma_posicion = st.selectbox("Posición en la fotografía", opts_pos, index=opts_pos.index(pos_actual) if pos_actual in opts_pos else 0, disabled=not ma_activa)

                opts_fuentes = [
                    "Editorial (Georgia)",
                    "Cursiva Elegante",
                    "Firma / Manuscrita",
                    "Moderna (Sans)",
                    "Minimalista (Espaciada)",
                    "Analógica (Máquina)"
                ]
                fnt_actual = alb.get("ma_fuente", "Editorial (Georgia)")
                ma_fuente = st.selectbox("Tipografía", opts_fuentes, index=opts_fuentes.index(fnt_actual) if fnt_actual in opts_fuentes else 0, disabled=not ma_activa)

            with c_ma2:
                opts_ma_tam = ["Pequeño", "Mediano", "Grande"]
                tam_actual = alb.get("ma_tamano", "Mediano")
                ma_tamano = st.selectbox("Tamaño del texto", opts_ma_tam, index=opts_ma_tam.index(tam_actual) if tam_actual in opts_ma_tam else 1, disabled=not ma_activa)
                ma_opacidad = st.slider("Opacidad (%)", min_value=10, max_value=100, value=int(alb.get("ma_opacidad", 65)), disabled=not ma_activa)

            ma_en_descarga = st.checkbox("Incluir marca de agua también cuando el cliente descargue la foto", value=alb.get("ma_en_descarga", True), disabled=not ma_activa)

            st.markdown("<hr style='margin: 20px 0;'>", unsafe_allow_html=True)
            estado_pub = st.selectbox("Estado de Publicación", ["Borrador", "Publicado"], index=0 if alb.get("estado")=="Borrador" else 1)

            if st.button("Guardar Diseño", type="primary", use_container_width=True):
                alb["portada_estilo"] = sel_por
                alb["color_tema"] = sel_col
                alb["grid_tamano"] = sel_tam
                alb["grid_espaciado"] = sel_esp
                alb["ma_activa"] = ma_activa
                alb["ma_texto"] = ma_texto.strip() or "LUEUR PHOTOGRAPHY"
                alb["ma_posicion"] = ma_posicion
                alb["ma_fuente"] = ma_fuente
                alb["ma_tamano"] = ma_tamano
                alb["ma_opacidad"] = ma_opacidad
                alb["ma_en_descarga"] = ma_en_descarga
                alb["estado"] = estado_pub
                guardar_json("albumes.json", {"albumes": albumes_lista})
                st.success("Diseño y marca de agua guardados.")
                st.rerun()

        elif seccion == "👁️ Previsualización":
            renderizar_grid_segun_diseno(alb)
        return

    col_t, col_b = st.columns([3, 1])
    with col_t:
        st.markdown('<div class="main-title">ÁLBUMES</div><div class="main-subtitle">Diseña y entrega colecciones de alto nivel.</div>', unsafe_allow_html=True)
    with col_b:
        if st.button("+ Crear álbum", use_container_width=True):
            st.session_state["accion_album"] = "crear"
            st.rerun()

    if albumes_lista:
        cols_alb = st.columns(3)
        for i, alb in enumerate(albumes_lista):
            with cols_alb[i % 3]:
                st.markdown(f"""
                    <div class="photo-card">
                        <h4 style="margin: 12px 0 5px 0; font-size: 16px; font-weight: 700; color: #1C1C1E;">{alb.get('nombre')}</h4>
                        <p style="font-size: 13px; color: #666; margin-bottom: 10px;">{len(alb.get('fotografias', []))} fotografías</p>
                        <span style="font-size: 11px; color: {'#2E5A36' if alb.get('estado')=='Publicado' else '#888'};">Estado: {alb.get('estado')}</span>
                    </div>
                """, unsafe_allow_html=True)
                c_btn1, c_btn2 = st.columns(2)
                with c_btn1:
                    if st.button("Editar", key=f"edit_alb_{alb.get('id')}", use_container_width=True):
                        st.session_state["album_activo_id"] = alb.get("id")
                        st.session_state["accion_album"] = "editar"
                        st.rerun()
                with c_btn2:
                    if st.button("Eliminar", key=f"del_alb_{alb.get('id')}", use_container_width=True):
                        albumes_lista = [a for a in albumes_lista if a.get("id") != alb.get("id")]
                        guardar_json("albumes.json", {"albumes": albumes_lista})
                        st.rerun()


# ==========================================
# ENRUTADOR PRINCIPAL UNIFICADO
# ==========================================
def main():
    inicializar_datos()
    params = st.query_params
    
    if "galeria" in params and "token" in params:
        mostrar_vista_cliente(params["galeria"], params["token"])
        return

    if "album" in params and "token" in params:
        mostrar_vista_cliente_album(params["album"], params["token"])
        return

    if "autenticado" not in st.session_state:
        st.session_state["autenticado"] = False

    cargar_css(st.session_state["autenticado"], es_cliente=False)

    if not st.session_state["autenticado"]:
        mostrar_login()
    else:
        pagina_activa = mostrar_menu()

        if pagina_activa == "Inicio":
            mostrar_dashboard()
        elif pagina_activa == "Clientes":
            mostrar_modulo_clientes()
        elif pagina_activa == "Sesiones":
            mostrar_modulo_sesiones()
        elif pagina_activa == "Galerías":
            mostrar_modulo_galerias()
        elif pagina_activa == "Álbumes":
            mostrar_modulo_albumes()
        elif pagina_activa == "Configuración":
            st.markdown("""
                <style>
                .stTextInput input, .stSelectbox div[data-baseweb="select"] {
                    padding: 4px 10px !important;
                    height: 34px !important;
                    border-radius: 4px !important;
                    font-size: 13px !important;
                }
                div[data-testid="stColumn"]:has(.cfg-nav-marker) div.stButton button,
                div[data-testid="column"]:has(.cfg-nav-marker) div.stButton button {
                    background-color: transparent !important;
                    border: none !important;
                    box-shadow: none !important;
                    text-align: left !important;
                    justify-content: flex-start !important;
                    font-weight: 500 !important;
                    padding: 6px 10px !important;
                    border-radius: 6px !important;
                    transition: all 0.2s ease !important;
                }
                div[data-testid="stColumn"]:has(.cfg-nav-marker) div.stButton button:hover,
                div[data-testid="column"]:has(.cfg-nav-marker) div.stButton button:hover {
                    background-color: rgba(212, 184, 177, 0.20) !important;
                    transform: translateX(4px);
                }
                div[data-testid="stColumn"]:has(.cfg-nav-marker) div.stButton button[kind="primary"],
                div[data-testid="column"]:has(.cfg-nav-marker) div.stButton button[kind="primary"] {
                    background-color: rgba(212, 184, 177, 0.30) !important;
                    font-weight: 600 !important;
                }
                </style>
            """, unsafe_allow_html=True)

            st.markdown('<div class="main-title">CONFIGURACIÓN</div><div class="main-subtitle" style="margin-bottom: 20px;">Ajustes generales del estudio fotográfico.</div>', unsafe_allow_html=True)

            # Cargar configuración guardada del usuario actual
            config_actual = cargar_json("configuracion.json")
            if not config_actual:
                config_actual = {
                    "nombre_estudio": st.session_state.get("estudio_usuario", "Lueur Photography"),
                    "correo_contacto": st.session_state.get("correo_usuario", "hola@lueurphotography.com"),
                    "moneda": "DOP ($)",
                    "color_acento": "#1C1C1E",
                    "tipografia": "Playfair Display",
                    "marca_agua_activa": True,
                    "marca_agua_texto": "LUEUR PHOTOGRAPHY",
                    "marca_agua_opacidad": 25
                }

            ruta_usuarios_global = os.path.join("datos", "usuarios.json")
            usuarios_global = []
            if os.path.exists(ruta_usuarios_global):
                with open(ruta_usuarios_global, "r", encoding="utf-8") as f:
                    usuarios_global = json.load(f).get("usuarios", [])

            if "config_subpestana" not in st.session_state or st.session_state["config_subpestana"] == "Notificaciones":
                st.session_state["config_subpestana"] = "Perfil"

            col_sub, col_main = st.columns([1.1, 2.5], gap="medium")

            with col_sub:
                with st.container(border=True):
                    st.markdown('<span class="cfg-nav-marker"></span><p style="font-size: 11px; font-weight: 700; color: #888; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 12px;">Navegación</p>', unsafe_allow_html=True)

                    opciones_config = [
                        ("Perfil", '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>'),
                        ("Contraseña", '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>'),
                        ("General", '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>'),
                        ("Marca y Diseño", '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="13.5" cy="6.5" r=".5"/><circle cx="17.5" cy="10.5" r=".5"/><circle cx="8.5" cy="7.5" r=".5"/><circle cx="6.5" cy="12.5" r=".5"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2z"/></svg>'),
                        ("Marca de Agua", '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/></svg>')
                    ]

                    for opcion, svg_icon in opciones_config:
                        activo = st.session_state["config_subpestana"] == opcion
                        c_i, c_b = st.columns([0.18, 0.82])
                        with c_i:
                            st.markdown(f"<div style='margin-top: 8px; display: flex; justify-content: center;'>{svg_icon}</div>", unsafe_allow_html=True)
                        with c_b:
                            if st.button(opcion, key=f"cfg_sub_{opcion}", type="primary" if activo else "secondary", use_container_width=True):
                                st.session_state["config_subpestana"] = opcion
                                st.rerun()

            with col_main:
                with st.container(border=True):
                    sub = st.session_state["config_subpestana"]

                    if sub == "Perfil":
                        st.markdown("<h3 style='font-size: 16px; font-weight: 700; margin-bottom: 18px;'>Información personal</h3>", unsafe_allow_html=True)

                        c_av, c_inf = st.columns([0.45, 4])
                        with c_av:
                            st.markdown("<div style='width: 42px; height: 42px; background: rgba(212,184,177,0.25); border-radius: 50%; display: flex; align-items: center; justify-content: center;'><svg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2'><path d='M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2'/><circle cx='12' cy='7' r='4'/></svg></div>", unsafe_allow_html=True)
                        with c_inf:
                            st.markdown(f"<div style='font-weight: 600; font-size: 14px;'>{st.session_state.get('nombre_usuario', 'Ana')}</div>", unsafe_allow_html=True)
                            st.markdown(f"<div style='opacity: 0.7; font-size: 12px;'>{st.session_state.get('correo_usuario', 'admin@lueur.com')}</div>", unsafe_allow_html=True)

                        st.write("")
                        correo_actual = st.session_state.get("correo_usuario", "admin@lueur.com")
                        nombre_p = st.text_input("Nombre", value=st.session_state.get("nombre_usuario", "Ana"))
                        correo_p = st.text_input("Usuario", value=correo_actual)

                        st.write("")
                        if st.button("Guardar cambios", type="primary", key="btn_save_perfil"):
                            nuevo_nombre = nombre_p.strip()
                            nuevo_correo = correo_p.strip()

                            if not nuevo_nombre or not nuevo_correo:
                                st.error("El nombre y el correo no pueden quedar vacíos.")
                            elif nuevo_correo != correo_actual and any(u.get("correo") == nuevo_correo for u in usuarios_global):
                                st.error("Ese correo ya pertenece a otra cuenta.")
                            else:
                                # Migrar archivos e imágenes si cambia el correo
                                if nuevo_correo != correo_actual:
                                    old_pref = correo_actual.replace("@", "_").replace(".", "_")
                                    new_pref = nuevo_correo.replace("@", "_").replace(".", "_")
                                    for fname in ["clientes.json", "sesiones.json", "galerias.json", "fotos.json", "albumes.json", "configuracion.json"]:
                                        old_p = os.path.join("datos", f"{old_pref}_{fname}")
                                        new_p = os.path.join("datos", f"{new_pref}_{fname}")
                                        if os.path.exists(old_p):
                                            with open(old_p, "r", encoding="utf-8") as f:
                                                contenido = f.read().replace(f"imagenes/{old_pref}/", f"imagenes/{new_pref}/")
                                            with open(new_p, "w", encoding="utf-8") as f:
                                                f.write(contenido)
                                            os.remove(old_p)
                                    old_img_dir = os.path.join("imagenes", old_pref)
                                    new_img_dir = os.path.join("imagenes", new_pref)
                                    if os.path.exists(old_img_dir) and not os.path.exists(new_img_dir):
                                        os.rename(old_img_dir, new_img_dir)

                                for u in usuarios_global:
                                    if u.get("correo") == correo_actual:
                                        u["nombre"] = nuevo_nombre
                                        u["correo"] = nuevo_correo
                                        break
                                with open(ruta_usuarios_global, "w", encoding="utf-8") as f:
                                    json.dump({"usuarios": usuarios_global}, f, indent=4, ensure_ascii=False)

                                st.session_state["nombre_usuario"] = nuevo_nombre
                                st.session_state["correo_usuario"] = nuevo_correo
                                st.success("Información guardada permanentemente.")
                                st.rerun()

                    elif sub == "Contraseña":
                        st.markdown("<h3 style='font-size: 16px; font-weight: 700; margin-bottom: 18px;'>Seguridad de la cuenta</h3>", unsafe_allow_html=True)
                        pwd_actual = st.text_input("Contraseña actual", type="password")
                        pwd_nueva = st.text_input("Nueva contraseña", type="password")
                        pwd_conf = st.text_input("Confirmar nueva contraseña", type="password")
                        st.write("")
                        if st.button("Actualizar contraseña", type="primary", key="btn_save_pwd"):
                            correo_actual = st.session_state.get("correo_usuario")
                            user_obj = next((u for u in usuarios_global if u.get("correo") == correo_actual), None)
                            if not user_obj or user_obj.get("password") != pwd_actual:
                                st.error("La contraseña actual es incorrecta.")
                            elif not pwd_nueva.strip():
                                st.error("Escribe una nueva contraseña.")
                            elif pwd_nueva != pwd_conf:
                                st.error("Las nuevas contraseñas no coinciden.")
                            else:
                                user_obj["password"] = pwd_nueva.strip()
                                with open(ruta_usuarios_global, "w", encoding="utf-8") as f:
                                    json.dump({"usuarios": usuarios_global}, f, indent=4, ensure_ascii=False)
                                st.success("Contraseña actualizada. Úsala la próxima vez que inicies sesión.")

                    elif sub == "General":
                        st.markdown("<h3 style='font-size: 16px; font-weight: 700; margin-bottom: 18px;'>Ajustes Generales del Estudio</h3>", unsafe_allow_html=True)
                        est_val = st.text_input("Nombre del Estudio", value=config_actual.get("nombre_estudio", st.session_state.get("estudio_usuario", "Lueur Photography")))
                        c_pub_val = st.text_input("Correo Público de Contacto", value=config_actual.get("correo_contacto", "hola@lueurphotography.com"))
                        monedas = ["DOP ($)", "USD ($)", "EUR (€)"]
                        mon_actual = config_actual.get("moneda", "DOP ($)")
                        mon_val = st.selectbox("Moneda Principal para Cotizaciones", monedas, index=monedas.index(mon_actual) if mon_actual in monedas else 0)
                        st.write("")
                        if st.button("Guardar cambios generales", type="primary", key="btn_save_gen"):
                            config_actual["nombre_estudio"] = est_val.strip()
                            config_actual["correo_contacto"] = c_pub_val.strip()
                            config_actual["moneda"] = mon_val
                            guardar_json("configuracion.json", config_actual)

                            for u in usuarios_global:
                                if u.get("correo") == st.session_state.get("correo_usuario"):
                                    u["estudio"] = est_val.strip()
                                    break
                            with open(ruta_usuarios_global, "w", encoding="utf-8") as f:
                                json.dump({"usuarios": usuarios_global}, f, indent=4, ensure_ascii=False)
                            st.session_state["estudio_usuario"] = est_val.strip()
                            st.success("Ajustes generales guardados.")

                    elif sub == "Marca y Diseño":
                        st.markdown("<h3 style='font-size: 16px; font-weight: 700; margin-bottom: 18px;'>Identidad Visual</h3>", unsafe_allow_html=True)
                        color_val = st.color_picker("Color Acento de la Marca", config_actual.get("color_acento", "#1C1C1E"))
                        fuentes = ["Playfair Display", "Montserrat", "Lato", "Cinzel"]
                        f_actual = config_actual.get("tipografia", "Playfair Display")
                        fuente_val = st.selectbox("Tipografía para Títulos", fuentes, index=fuentes.index(f_actual) if f_actual in fuentes else 0)

                        prefijo = obtener_prefijo_usuario()
                        ruta_logo = os.path.join("imagenes", prefijo, "logo.png")
                        if os.path.exists(ruta_logo):
                            st.image(ruta_logo, width=140, caption="Logotipo guardado")

                        logo_subido = st.file_uploader("Logotipo del Estudio (PNG transparente)", type=["png"])
                        st.write("")
                        if st.button("Guardar diseño", type="primary", key="btn_save_dis"):
                            config_actual["color_acento"] = color_val
                            config_actual["tipografia"] = fuente_val
                            if logo_subido is not None:
                                os.makedirs(os.path.join("imagenes", prefijo), exist_ok=True)
                                with open(ruta_logo, "wb") as f:
                                    f.write(logo_subido.getbuffer())
                            guardar_json("configuracion.json", config_actual)
                            st.success("Identidad visual guardada.")
                            st.rerun()

                    elif sub == "Marca de Agua":
                        st.markdown("<h3 style='font-size: 16px; font-weight: 700; margin-bottom: 18px;'>Protección de Fotografías</h3>", unsafe_allow_html=True)
                        ma_act = st.toggle("Activar marca de agua automáticamente", value=config_actual.get("marca_agua_activa", True))
                        ma_txt = st.text_input("Texto de la Marca de Agua", value=config_actual.get("marca_agua_texto", "LUEUR PHOTOGRAPHY"))
                        ma_opa = st.slider("Opacidad de la Marca de Agua (%)", min_value=5, max_value=100, value=int(config_actual.get("marca_agua_opacidad", 25)))
                        st.write("")
                        if st.button("Guardar configuración de marca de agua", type="primary", key="btn_save_ma"):
                            config_actual["marca_agua_activa"] = ma_act
                            config_actual["marca_agua_texto"] = ma_txt.strip() or "LUEUR"
                            config_actual["marca_agua_opacidad"] = ma_opa
                            guardar_json("configuracion.json", config_actual)
                            st.success("Configuración de marca de agua guardada.")

if __name__ == "__main__":
    main()
