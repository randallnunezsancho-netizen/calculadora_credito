import streamlit as st
import pandas as pd

# Configuración de la página
st.set_page_config(
    page_title="Calculadora de Crédito",
    page_icon="💳",
    layout="centered"
)

# Título y descripción
st.title("💳 Calculadora de Crédito")
st.markdown(
    "Ingresa los datos de tu préstamo para calcular la **cuota mensual**, "
    "el **monto total a pagar** y los **intereses totales** al finalizar el período."
)

st.divider()

# Formulario de entrada
with st.form("credit_form"):
    st.subheader("Datos del Préstamo")

    col1, col2 = st.columns(2)

    with col1:
        monto = st.number_input(
            "Monto del préstamo:",
            min_value=0.0,
            value=1000000.0,
            step=50000.0,
            format="%.2f",
            help="Monto total del dinero solicitado"
        )
        plazo_anios = st.number_input(
            "Plazo en años:",
            min_value=1,
            max_value=50,
            value=5,
            step=1,
            help="Duración del crédito en años"
        )

    with col2:
        tasa_anual = st.number_input(
            "Tasa de interés anual (%):",
            min_value=0.0,
            max_value=100.0,
            value=12.5,
            step=0.25,
            format="%.2f",
            help="Porcentaje de interés anual aplicable al crédito"
        )

    calcular = st.form_submit_button("Calcular", type="primary", use_container_width=True)

# Lógica de cálculo y presentación de resultados
if calcular:
    if monto <= 0:
        st.error("⚠️ El monto del préstamo debe ser mayor a 0.")
    elif plazo_anios <= 0:
        st.error("⚠️ El plazo en años debe ser mayor a 0.")
    else:
        meses = plazo_anios * 12
        tasa_mensual = (tasa_anual / 100) / 12

        # Fórmula de cuota nivelada (sistema francés)
        if tasa_mensual > 0:
            cuota_mensual = monto * (tasa_mensual * (1 + tasa_mensual) ** meses) / ((1 + tasa_mensual) ** meses - 1)
        else:
            cuota_mensual = monto / meses

        total_pagado = cuota_mensual * meses
        intereses_pagados = total_pagado - monto

        st.success("✅ ¡Cálculo realizado con éxito!")
        st.subheader("Resultados")

        # Visualización de métricas clave
        col_res1, col_res2, col_res3 = st.columns(3)

        with col_res1:
            st.metric(
                label="Cuota Mensual",
                value=f"{cuota_mensual:,.2f}"
            )

        with col_res2:
            st.metric(
                label="Total Pagado",
                value=f"{total_pagado:,.2f}"
            )

        with col_res3:
            st.metric(
                label="Intereses Pagados",
                value=f"{intereses_pagados:,.2f}"
            )

        # Desglose visual
        st.divider()
        st.subheader("Resumen del Crédito")
        st.write(f"- **Plazo total en meses:** {meses} meses")
        st.write(f"- **Capital prestado:** {monto:,.2f}")
        st.write(f"- **Interés total acumulado:** {intereses_pagados:,.2f} ({((intereses_pagados / total_pagado) * 100):.1f}% del total pagado)")

        # Tabla de amortización
        st.divider()
        st.subheader("Tabla de Amortización")

        saldo_actual = monto
        filas_amortizacion = []

        for mes in range(1, meses + 1):
            interes_mes = saldo_actual * tasa_mensual
            abono_capital = cuota_mensual - interes_mes

            # Ajuste de cierre para la última cuota o posibles desfaces de precisión decimal
            if mes == meses or (saldo_actual - abono_capital) < 0:
                abono_capital = saldo_actual
                cuota_mes = abono_capital + interes_mes
                saldo_actual = 0.0
            else:
                saldo_actual -= abono_capital
                cuota_mes = cuota_mensual

            filas_amortizacion.append({
                "Mes": mes,
                "Interés Pagado": interes_mes,
                "Abono a Capital": abono_capital,
                "Cuota Total": cuota_mes,
                "Saldo Pendiente": saldo_actual
            })

        df_amortizacion = pd.DataFrame(filas_amortizacion)

        st.dataframe(
            df_amortizacion,
            column_config={
                "Mes": st.column_config.NumberColumn("Mes", format="%d"),
                "Interés Pagado": st.column_config.NumberColumn("Interés Pagado", format="%.2f"),
                "Abono a Capital": st.column_config.NumberColumn("Abono a Capital", format="%.2f"),
                "Cuota Total": st.column_config.NumberColumn("Cuota Total", format="%.2f"),
                "Saldo Pendiente": st.column_config.NumberColumn("Saldo Pendiente", format="%.2f"),
            },
            hide_index=True,
            use_container_width=True
        )
