# AI use: I built the first version of app.py step by step with Gemini, which gave me hints about what to write and, in some parts, code.
# I started from my own sketch of the currency list, and I checked the exchange_rate code in Google with https://www.exchangerate-api.com/docs/free.
# I reviewed it with Claude, who explained the monthly equivalent rate formula and guided the server-side validation, the exchange-rate
# fallback warning, and how to load Chart.js and pass data with tojson.
# The first version of calculate_growth had a bug (the interest did not depend on when the money was deposited). With Claude's explanation
# of the monthly equivalent rate I rewrote the interest logic myself, and I decided that the interest is applied every month, so each
# deposit only earns interest for the months it was invested.
# For the validation, I wrote the try/except and the first checks, and Claude gave me the remaining checks and the lines that copy the
# validated values. I also decided to use default values so the page shows results and a chart when it opens.
# I tested the results against NerdWallet and hand calculations. I apologize for the comments in Spanish, it is my native language,
# I'm from Colombia and English has been a little hard, but I'm learning. I will start using more English in notes since it is the
# language for coders, but I wanted to add Spanish as a personal touch.

import requests
from cs50 import SQL
from flask import Flask, redirect, render_template, request

# Configure application (igual que en CS50 Finance)
app = Flask(__name__)

# Connect to SQLite database using CS50 library
db = SQL("sqlite:///finance_calc.db")

# Tope para los importes (evita valores absurdos o "inf")
MAX_AMOUNT = 1_000_000_000_000

# Diccionario de monedas soportadas (incluye USD y monedas locales)
CURRENCIES = {
    "USD": "US Dollar (USD)",
    "COP": "Colombian Peso (COP)",
    "BRL": "Brazilian Real (BRL)",
    "EUR": "Euro (EUR)",
    "GBP": "British Pound (GBP)",
    "CLP": "Chilean Peso (CLP)",
    "MXN": "Mexican Peso (MXN)",
}


def get_exchange_rate(currency):
    """Consulta cuántas unidades de 'currency' equivalen a 1 USD (como lookup() en Finance).
    Devuelve (tasa, is_fallback): is_fallback es True si se usó una tasa aproximada."""
    if currency == "USD":
        return 1.0, False

    try:
        url = "https://open.er-api.com/v6/latest/USD"
        response = requests.get(url, timeout=5)
        data = response.json()
        rate = float(data["rates"][currency])
        if rate <= 0:
            raise ValueError("Invalid exchange rate")
        return rate, False
    except (requests.RequestException, KeyError, ValueError):
        # Tasas de respaldo si la API no responde
        fallback = {
            "COP": 4000.0,
            "BRL": 5.75,
            "EUR": 0.92,
            "GBP": 0.79,
            "CLP": 970.0,
            "MXN": 20.10,
        }
        return fallback.get(currency, 1.0), True


def calculate_growth(initial, years, rate, compound_freq, contribution, contrib_freq):
    """Calcula el interés compuesto mes a mes y devuelve el resumen anual."""
    periods_per_year = {
        "monthly": 12,
        "quarterly": 4,
        "annually": 1,
    }
    n = periods_per_year.get(compound_freq, 12)
    r = rate / 100
    # AQUÍ LA PRIMERA VERSIÓN FUE CREADA CON AYUDA DE GEMINI
    # LO REVISÉ PERO HABIA UN PROBLEMA Y ES QUE ME ESTABA CALCULANDO EL MISMO INTERÉS ANUAL AUNQUE HUBIERA DEPOSITADO
    # EL MONTO EN ENERO O EN DICIEMBRE Y NO DEBIA SER ASI, POR LO CUAL BUSQUÉ ARREGLAR ESE PROBLEMA, CON CLAUDE BUSCAMOS UNA OPCIÓN MATEMATICA PARA ESTO:
    monthly_rate = (1 + r / n) ** (n / 12) - 1


    balance = initial
    total_contributed = initial
    history = []

    # Punto de partida (Año 0)
    history.append({
        "year": 0,
        "balance": round(balance, 2),
        "contributed": round(total_contributed, 2),
        "interest": 0.0,
    })

    # Recorremos cada mes desde el mes 1 hasta years * 12
    for month in range(1, years * 12 + 1):
        # 1. Sumamos el aporte periódico (mensual o cada 12 meses)
        if contrib_freq == "monthly":
            balance += contribution
            total_contributed += contribution
        elif contrib_freq == "annually" and month % 12 == 1:
            balance += contribution
            total_contributed += contribution


        # 2. Aplicamos el interés
        balance += balance * monthly_rate

        # 3. Al terminar cada año (cada 12 meses), guardamos los datos para la tabla y gráfica
        if month % 12 == 0:
            year = month // 12
            interest_earned = balance - total_contributed
            history.append({
                "year": year,
                "balance": round(balance, 2),
                "contributed": round(total_contributed, 2),
                "interest": round(interest_earned, 2),
            })

    return history


@app.route("/", methods=["GET", "POST"])
def index():
    # Valores por defecto al abrir la página (PARA QUE SE VEA CHEVERE Y MUESTRE LA GRÁFICA AL INICIO)
    initial = 5000.0
    years = 5
    rate = 7.0
    compound_freq = "monthly"
    contribution = 100.0
    contrib_freq = "monthly"
    currency = "COP"
    error = None

    # Si el usuario envió el formulario (POST), leemos sus datos
    if request.method == "POST":
        try:
            new_initial = float(request.form.get("initial"))
            new_years = int(request.form.get("years"))
            new_rate = float(request.form.get("rate"))
            new_contribution = float(request.form.get("contribution"))
        except (TypeError, ValueError):
            error = "Please enter valid numbers."

        new_compound_freq = request.form.get("compound_freq") or "monthly"
        new_contrib_freq = request.form.get("contrib_freq") or "monthly"
        new_currency = request.form.get("currency") or "COP"

        if error is None:
            if not (1 <= new_years <= 50):
                error = "Years must be between 1 and 50"
            elif not (0 <= new_rate <= 100):
                error = "Rate must be between 0 and 100"
            elif not (0 <= new_initial <= MAX_AMOUNT):
                error = "Initial deposit is out of range"
            elif not (0 <= new_contribution <= MAX_AMOUNT):
                error = "Contribution is out of range"
            elif new_compound_freq not in ("monthly", "quarterly", "annually"):
                error = "Invalid compound frequency"
            elif new_contrib_freq not in ("monthly", "annually"):
                error = "Invalid contribution frequency"
            elif new_currency not in CURRENCIES:
                error = "Invalid currency"

        if error is None:
            initial = new_initial
            years = new_years
            rate = new_rate
            contribution = new_contribution
            compound_freq = new_compound_freq
            contrib_freq = new_contrib_freq
            currency = new_currency

    # Calculamos el crecimiento en la divisa seleccionada por el usuario
    history = calculate_growth(initial, years, rate, compound_freq, contribution, contrib_freq)
    final_local = history[-1]["balance"]
    contributed_local = history[-1]["contributed"]
    interest_local = history[-1]["interest"]

    # Consultamos la tasa de cambio y calculamos la comparativa en dólares (USD)
    fx_rate, is_fallback = get_exchange_rate(currency)
    final_usd = round(final_local / fx_rate, 2)
    contributed_usd = round(contributed_local / fx_rate, 2)
    interest_usd = round(interest_local / fx_rate, 2)

    # Si el usuario presionó el botón "Save Plan"
    if request.method == "POST" and request.form.get("action") == "save" and error is None:
        scenario_name = (request.form.get("scenario_name") or "My Investment Plan")[:50]
        db.execute(
            """
            INSERT INTO scenarios (
                name, initial_deposit, years, rate, compound_freq,
                contribution, contrib_freq, target_currency, final_usd, final_local
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            scenario_name, initial, years, rate, compound_freq,
            contribution, contrib_freq, currency, final_usd, final_local
        )
        return redirect("/")

    # Consultamos los escenarios guardados en SQLite para mostrarlos abajo
    scenarios = db.execute("SELECT * FROM scenarios ORDER BY created_at DESC")

    return render_template(
        "index.html",
        currencies=CURRENCIES,
        initial=initial,
        years=years,
        rate=rate,
        compound_freq=compound_freq,
        contribution=contribution,
        contrib_freq=contrib_freq,
        currency=currency,
        fx_rate=fx_rate,
        final_usd=final_usd,
        contributed_usd=contributed_usd,
        interest_usd=interest_usd,
        final_local=final_local,
        contributed_local=contributed_local,
        interest_local=interest_local,
        history=history,
        scenarios=scenarios,
        error=error,
        is_fallback=is_fallback,
    )


@app.route("/delete", methods=["POST"])
def delete():
    """Elimina un escenario guardado de la base de datos."""
    scenario_id = request.form.get("id")
    if scenario_id:
        db.execute("DELETE FROM scenarios WHERE id = ?", scenario_id)
    return redirect("/")
