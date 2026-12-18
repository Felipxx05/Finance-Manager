# Finance Manager

Aplicacion web desarrollada con Django para registrar ingresos, gastos y consultar el balance personal.

## Caracteristicas

- Registro e inicio de sesion de usuarios
- Validaciones de contrasena de Django
- Configuracion de un balance inicial
- Registro de ingresos y gastos
- Calculo automatico del balance actual
- Historial de movimientos
- Edicion y eliminacion de movimientos
- Restricciones de acceso para que cada usuario gestione solo sus datos
- Panel de administracion de Django

## Tecnologias

- Python
- Django
- SQLite
- Pico CSS
- WhiteNoise
- dj-database-url

## Aplicacion desplegada

Puedes acceder a la aplicacion en Render:

**https://finance-manager-zo6e.onrender.com**

## Requisitos

- Python 3.10 o superior
- pip

## Instalacion local

1. Clona el repositorio:

```bash
git clone https://github.com/Felipxx05/Finance-Manager.git
cd Finance-Manager
```

2. Crea y activa un entorno virtual:

```bash
python -m venv venv
venv\Scripts\activate
```

3. Instala las dependencias:

```bash
pip install -r requirements.txt
```

4. Aplica las migraciones:

```bash
python manage.py migrate
```

5. Inicia el servidor:

```bash
python manage.py runserver
```

Abre `http://127.0.0.1:8000/` en el navegador.

## Uso

1. Crea una cuenta desde `/signup/`.
2. Inicia sesion desde `/login/`.
3. Configura el balance inicial.
4. Agrega ingresos o gastos.
5. Consulta el balance y los movimientos desde el panel principal.
6. Usa el historial para visualizar, editar o eliminar movimientos.

## Pruebas

Ejecuta la suite de pruebas con:

```bash
python manage.py test
```

## Variables de entorno

La configuracion acepta las siguientes variables:

```env
SECRET_KEY=tu_clave_secreta
DATABASE_URL=tu_url_de_base_de_datos
RENDER_EXTERNAL_HOSTNAME=tu_dominio
```

Si `DATABASE_URL` no esta configurada, el proyecto utiliza SQLite mediante:

```text
sqlite:///db.sqlite3
```

## Estructura principal

```text
finance/
  migrations/
  static/
  templates/
  forms.py
  models.py
  tests.py
  urls.py
  views.py
djfinancemanage/
  settings.py
  urls.py
manage.py
requirements.txt
```

## Autor

Felipxx05
