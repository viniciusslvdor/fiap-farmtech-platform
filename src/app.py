from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from config.settings import SETTINGS
from core.platform_orchestrator import PlatformOrchestrator
from modules.analytics.module import AnalyticsModule
from modules.climate.module import ClimateModule
from modules.farm_management.module import FarmManagementModule
from modules.harvest.module import HarvestModule
from modules.irrigation.module import IrrigationModule
from modules.predictions.module import PredictionsModule


st.set_page_config(
    page_title="FarmTech Platform",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def bootstrap() -> tuple[PlatformOrchestrator, object]:
    orchestrator = PlatformOrchestrator()
    context = orchestrator.bootstrap()
    return orchestrator, context


orchestrator, context = bootstrap()

farm_module = FarmManagementModule()
climate_module = ClimateModule()
irrigation_module = IrrigationModule()
harvest_module = HarvestModule()
analytics_module = AnalyticsModule()
predictions_module = PredictionsModule(orchestrator.prediction_service)

latest = context.sensor_df.iloc[-1]
live_recommendation = irrigation_module.recommend(
    moisture=float(latest["moisture"]),
    rainfall=float(latest["rainfall"]),
    temperature=float(latest["temperature"]),
)

st.title("🌾 FarmTech Platform")
st.caption("Centro operacional para agricultura inteligente, com monitoramento contínuo, modelos preditivos e alertas em nuvem.")
st.divider()

def render_visao_geral() -> None:
    st.subheader("Centro operacional da fazenda")

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Área total (m²)", f"{context.kpis['total_area']:,.0f}")
    c2.metric("Umidade média", f"{context.kpis['avg_moisture']:.1f}%")
    c3.metric("Irrigação total", f"{context.kpis['total_irrigation_ml']:,.0f} ml")
    c4.metric("Temperatura média", f"{context.kpis['avg_temperature']:.1f} °C")
    c5.metric("Yield médio", f"{context.kpis['avg_yield']:,.0f}")
    c6.metric("Taxa de estresse", f"{context.kpis['stress_ratio']:.1f}%")

    st.divider()

    climate = climate_module.latest_climate(context.sensor_df)
    prediction = predictions_module.predict_from_means(context.yield_df)

    col_left, col_right = st.columns([1.6, 1])

    with col_left:
        line_fig = px.line(
            context.sensor_df.tail(48),
            x="timestamp",
            y=["moisture", "temperature"],
            markers=True,
            title="Últimas 48h: umidade x temperatura",
        )
        st.plotly_chart(line_fig, use_container_width=True)

    with col_right:
        st.subheader("Decisão operacional")
        st.write(f"**Irrigação:** {'EXECUTAR' if live_recommendation.should_irrigate else 'AGUARDAR'}")
        st.write(f"**Volume sugerido:** {live_recommendation.recommended_ml:.0f} ml")
        st.write(f"**Risco:** {live_recommendation.risk_level}")
        st.write(f"**Motivo:** {live_recommendation.reason}")

        st.divider()

        st.subheader("Clima e solo")
        st.write(f"**Temperatura:** {climate['temperature']:.1f} °C")
        st.write(f"**Chuva:** {climate['rainfall']:.1f} mm")
        st.write(f"**pH do solo:** {climate['soil_ph']:.1f}")

        st.divider()

        st.subheader("Predição de produtividade")
        st.write(f"**Yield previsto:** {prediction.predicted_yield:.0f}")
        st.write(f"**Risco:** {prediction.risk_level}")
        st.write(f"**Confiança:** {prediction.confidence_score:.2f}")

    st.divider()
    st.subheader("Integração entre módulos")
    m1, m2, m3 = st.columns(3)
    m1.info("O clima impacta a recomendação de irrigação em tempo real.")
    m2.info("Irrigação e solo alimentam o histórico analítico consolidado.")
    m3.info("Produtividade histórica alimenta modelos preditivos e alertas.")


def render_monitoramento_tempo_real() -> None:
    st.subheader("Sinais operacionais e sensoriamento")

    recent = context.sensor_df.tail(72).copy()
    tab_live_1, tab_live_2 = st.tabs(["Fluxo operacional", "Tabela detalhada"])

    with tab_live_1:
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(x=recent["timestamp"], y=recent["moisture"], name="Umidade (%)")
        )
        fig.add_trace(
            go.Bar(x=recent["timestamp"], y=recent["rainfall"], name="Chuva (mm)", opacity=0.4)
        )
        fig.update_layout(barmode="overlay", height=420, title="Umidade do solo x chuva")
        st.plotly_chart(fig, use_container_width=True)

        fig_temp = px.line(recent, x="timestamp", y="temperature", title="Evolução de temperatura")
        st.plotly_chart(fig_temp, use_container_width=True)

    with tab_live_2:
        st.dataframe(recent.sort_values("timestamp", ascending=False), use_container_width=True, height=420)

    st.divider()
    cols = st.columns(3)
    cols[0].metric("Prob. estiagem", f"{climate_module.drought_probability(context.sensor_df):.1f}%")
    cols[1].metric("Média N", f"{context.sensor_df['n'].mean():.1f}")
    cols[2].metric("Média K", f"{context.sensor_df['k'].mean():.1f}")


def render_gestao_colheita() -> None:
    st.subheader("Gestão agrícola integrada com produtividade")

    crop_summary = farm_module.summarize(context.farm_df)
    harvest_summary = harvest_module.by_crop(context.yield_df)

    c1, c2 = st.columns(2)

    with c1:
        st.write("**Resumo de culturas cadastradas**")
        if not crop_summary.empty:
            st.dataframe(crop_summary, use_container_width=True, height=300)
        else:
            st.info("Nenhum dado de gestão agrícola carregado.")

    with c2:
        st.write("**Resumo de produtividade por cultura**")
        if not harvest_summary.empty:
            st.dataframe(harvest_summary, use_container_width=True, height=300)
        else:
            st.info("Nenhum dado de produtividade disponível.")

    if not harvest_summary.empty:
        bar = px.bar(
            harvest_summary,
            x="Crop",
            y="avg_yield",
            color="avg_temperature",
            title="Produtividade média por cultura",
        )
        st.plotly_chart(bar, use_container_width=True)

    if not crop_summary.empty and not harvest_summary.empty:
        crop_prep = crop_summary.rename(columns={"Cultura": "Crop"})
        mix = pd.merge(harvest_summary, crop_prep, on="Crop", how="left")

        if "total_insumo" in mix.columns and "avg_yield" in mix.columns:
            mix["eficiencia_insumo"] = (mix["avg_yield"] / mix["total_insumo"].replace(0, pd.NA)).fillna(0)
            fig_eff = px.bar(
                mix,
                x="Crop",
                y="eficiencia_insumo",
                title="Índice de eficiência: yield por unidade de insumo",
            )
            st.plotly_chart(fig_eff, use_container_width=True)


def render_analises_historicas() -> None:
    st.subheader("Histórico analítico consolidado")

    hist = analytics_module.historical(context.sensor_df)
    tab_hist_1, tab_hist_2 = st.tabs(["Séries temporais", "Correlações"])

    with tab_hist_1:
        fig_hist = px.area(
            hist,
            x="date",
            y=["moisture", "irrigation_ml"],
            title="Histórico de umidade e irrigação",
        )
        st.plotly_chart(fig_hist, use_container_width=True)

    with tab_hist_2:
        corr_df = context.yield_df[
            ["precipitation", "specific_humidity", "relative_humidity", "temperature", "yield"]
        ].corr(numeric_only=True)
        heat = px.imshow(corr_df, text_auto=".2f", title="Mapa de correlação (variáveis de rendimento)")
        st.plotly_chart(heat, use_container_width=True)

    scatter = px.scatter(
        context.yield_df.sample(800, random_state=42),
        x="temperature",
        y="yield",
        color="Crop",
        size="relative_humidity",
        title="Relação entre temperatura e rendimento",
    )
    st.plotly_chart(scatter, use_container_width=True)


def render_predicoes() -> None:
    st.subheader("Execução de modelos preditivos")

    c1, c2 = st.columns(2)
    with c1:
        precipitation = st.slider("Precipitação (mm/dia)", 1000.0, 3500.0, 2200.0, 10.0)
        specific_humidity = st.slider("Umidade específica (g/kg)", 12.0, 22.0, 17.8, 0.1)
    with c2:
        relative_humidity = st.slider("Umidade relativa (%)", 65.0, 95.0, 84.0, 0.1)
        temperature = st.slider("Temperatura (°C)", 20.0, 33.0, 26.2, 0.1)

    if st.button("Executar predição", type="primary"):
        pred = orchestrator.prediction_service.predict(
            precipitation=precipitation,
            specific_humidity=specific_humidity,
            relative_humidity=relative_humidity,
            temperature=temperature,
        )

        r1, r2, r3 = st.columns(3)
        r1.metric("Yield previsto", f"{pred.predicted_yield:.0f}")
        r2.metric("Confiança do modelo", f"{pred.confidence_score:.2f}")
        r3.metric("Nível de risco", pred.risk_level)

        trend_data = pd.DataFrame(
            {
                "fator": ["Precipitação", "Umid. específica", "Umid. relativa", "Temperatura"],
                "valor": [precipitation, specific_humidity * 100, relative_humidity, temperature * 10],
            }
        )
        factor_fig = px.bar(
            trend_data,
            x="fator",
            y="valor",
            color="fator",
            title="Composição dos fatores de entrada",
        )
        st.plotly_chart(factor_fig, use_container_width=True)

        if pred.risk_level == "HIGH":
            st.error("Risco alto de queda de produtividade. Recomenda-se ação corretiva imediata.")
        elif pred.risk_level == "MEDIUM":
            st.warning("Risco moderado identificado. Ajustes preventivos são recomendados.")
        else:
            st.success("Cenário favorável de produtividade.")


def render_alertas() -> None:
    st.subheader("Sistema de alertas automatizados")

    st.caption(
        f"AWS SNS ativo: {SETTINGS.aws.enable_sns} | Região: {SETTINGS.aws.region} | Tópico configurado: {bool(SETTINGS.aws.sns_topic_arn)}"
    )

    if st.button("Gerar alertas agora", type="primary"):
        total = orchestrator.run_alerts(context)
        st.success(f"Processamento concluído. {total} alerta(s) registrado(s).")

    alerts_df = orchestrator.alert_repository.list_recent(limit=120)
    severity_count = orchestrator.alert_repository.count_by_severity()

    s1, s2, s3 = st.columns(3)
    s1.metric("Críticos", severity_count.get("CRITICAL", 0))
    s2.metric("Altos", severity_count.get("HIGH", 0))
    s3.metric("Médios", severity_count.get("MEDIUM", 0))

    if alerts_df.empty:
        st.info("Nenhum alerta registrado até o momento.")
    else:
        pcol1, pcol2 = st.columns(2)
        with pcol1:
            pie = px.pie(alerts_df, names="severity", hole=0.5, title="Distribuição de severidade")
            st.plotly_chart(pie, use_container_width=True)

        with pcol2:
            timeline = px.histogram(alerts_df, x="event_time", color="severity", nbins=18, title="Frequência temporal de alertas")
            st.plotly_chart(timeline, use_container_width=True)

        st.dataframe(alerts_df, use_container_width=True, height=360)


navigation = st.navigation(
    [
        st.Page(render_visao_geral, title="Visão geral"),
        st.Page(render_monitoramento_tempo_real, title="Monitoramento em tempo real"),
        st.Page(render_gestao_colheita, title="Gestão e colheita"),
        st.Page(render_analises_historicas, title="Análises históricas"),
        st.Page(render_predicoes, title="Predições"),
        st.Page(render_alertas, title="Alertas"),
    ],
    position="sidebar",
)

st.sidebar.metric("Umidade atual", f"{float(latest['moisture']):.1f}%")
st.sidebar.metric("Temp. atual", f"{float(latest['temperature']):.1f} °C")
st.sidebar.metric("Ação de irrigação", "SIM" if live_recommendation.should_irrigate else "NÃO")
st.sidebar.caption("Atualizado com base no último registro de sensoriamento.")
navigation.run()
