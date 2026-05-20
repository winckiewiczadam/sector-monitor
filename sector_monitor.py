import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time

st.set_page_config(page_title="Sector & Industry Monitor", page_icon="🏦",
                   layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    body, .stApp { background-color: #0e1117; color: #e0e0e0; }
    .stTabs [data-baseweb="tab-list"] { background-color: #1a1f2e; border-radius: 8px; padding: 4px; }
    .stTabs [data-baseweb="tab"] { color: #a0aec0; font-weight: 600; }
    .stTabs [aria-selected="true"] { color: #f6e05e !important; }
    h1 { color: #f6e05e !important; }
    h2, h3 { color: #90cdf4 !important; }
    .stButton>button { background:#2d6a4f; color:white; border:none; border-radius:6px; padding:8px 24px; font-weight:bold; }
    .stButton>button:hover { background:#40916c; }
    .stock-chip { display:inline-block; padding:2px 8px; margin:2px; border-radius:4px; font-size:11px; font-weight:bold; }
</style>
""", unsafe_allow_html=True)

# ── SEKTORY (ETF proxy) ──────────────────────────────────────────────────────
SECTORS = {
    "Polprzewodniki":              "SOXX",
    "Energia Odnawialna":          "ICLN",
    "Komunikacja":                 "XLC",
    "Technologia":                 "XLK",
    "Ropa i Gaz":                  "XLE",
    "Oprogramowanie":              "IGV",
    "Transport i Logistyka":       "IYT",
    "Materialy Przemyslowe":       "XLB",
    "Ochrona Zdrowia - Uslugi":    "IHF",
    "Gornicy / Metale":            "PICK",
    "REIT":                        "VNQ",
    "Zywnosc i Rolnictwo":         "MOO",
    "Ubezpieczenia":               "KIE",
    "Budownictwo":                 "XHB",
    "Finanse":                     "XLF",
    "Uslugi Biznesowe":            "VFH",
    "Biotechnologia":              "XBI",
    "Farmacja i Biotech":          "PPH",
    "Kasyna i Hazard":             "BETZ",
    "Internet i Media":            "FDN",
    "Dobra Podstawowe":            "XLP",
    "Bankowosc":                   "KBE",
    "Lotnictwo i Obrona":          "ITA",
    "Podroze i Hotelarstwo":       "PEJ",
    "Metale Szlachetne":           "DBB",
    "Linie Lotnicze":              "JETS",
    "Genomika":                    "ARKG",
    "Uzytkow. Publiczna":          "XLU",
    "Telekomunikacja":             "IYZ",
    "Nieruchomosci":               "XLRE",
    "Dobra Uznaniowe":             "XLY",
    "Energia - Uran / Jadrowa":    "URA",
    "Wegiel i Surowce":            "KOL",
    "Gornictwo - Zloto":           "GDX",
    "Przemysl":                    "XLI",
}

INDUSTRIES = {
    "Cyberbezpieczenstwo":  "CIBR",
    "AI i Robotyka":        "ROBT",
    "Chmura Obliczeniowa":  "WCLD",
    "Fintech":              "FINX",
    "Stal":                 "SLX",
    "Lit i Baterie":        "LIT",
    "Ropa i Gaz E&P":       "XOP",
    "Uslugi Naftowe":       "OIH",
    "Energia Sloneczna":    "TAN",
    "Urzadzenia Medyczne":  "IHI",
    "Detaliczny":           "XRT",
    "Infrastruktura":       "PAVE",
    "Data Center REIT":     "SRVR",
    "Rynki Wschodzace":     "EEM",
    "Male Spolki":          "IWM",
    "Surowce":              "DJP",
    "Motoryzacja":          "CARZ",
}

# ── BRANZE Z REPREZENTATYWNYMI SPOLKAMI (do widoku Leading Stocks) ───────────
INDUSTRY_STOCKS = {
    "Oil & Gas Drilling":          ["VAL","RIG","NE","HP","PTEN","NBR","DO","PDS","BORR","FLUT"],
    "Oil & Gas Equipment":         ["SLB","HAL","BKR","FTI","NOV","PUMP","NEX","LBRT","ACDC","RPC"],
    "Oil & Gas E&P":               ["XOM","CVX","COP","DVN","FANG","OXY","PXD","MPC","PSX","VLO"],
    "Healthcare Plans":            ["UNH","ELV","CVS","HUM","CI","MOH","CNC","OSCR","HCA","THC"],
    "Pollution & Treatment":       ["RSG","WM","WCN","CWST","GFL","CLH","SRCL","AQMS","NVRI","US"],
    "Solar":                       ["ENPH","FSLR","SEDG","TAN","ARRY","SHLS","RUN","NOVA","SPWR","CSIQ"],
    "Tobacco":                     ["MO","PM","BTI","UVV","TPB"],
    "Oil & Gas Integrated":        ["XOM","CVX","BP","SHEL","TTE","E","SU","IMO","CNQ","ENB"],
    "Oil & Gas Midstream":         ["ET","EPD","WMB","OKE","KMI","TRGP","MPLX","PAA","CTRA","DTM"],
    "Trucking":                    ["ODFL","SAIA","XPO","JBHT","WERN","CHRW","GXO","RXO","TFII","DSKE"],
    "Grocery Stores":              ["COST","KR","SFM","WMT","ACI","PFGC","USFD","CHEF","GO","CASY"],
    "Software Infrastructure":     ["PLTR","NOW","PANW","CRWD","ZS","NET","DDOG","SNOW","MDB","GTLB"],
    "REIT Hotel & Motel":          ["HST","MAR","HLT","H","RHP","SHO","PK","APLE","NCLH","RCL"],
    "Beverages Non-Alcoholic":     ["KO","PEP","MNST","COKE","KDP","FIZZ","AKO.A","CELH","REED","NALA"],
    "Waste Management":            ["WM","RSG","WCN","GFL","CWST","CLH","NVRI","AQMS","SRCL","HWM"],
    "Medical Care Facilities":     ["HCA","THC","UHS","ACHC","CYH","ENSG","SEM","NHC","AMEDISYS","AMSF"],
    "Consumer Electronics":        ["AAPL","SONY","HEAR","GPRO","VOXX","KODK","OLED","VZIO","SNE","MSI"],
    "Electronics & Computer Distr":["CDW","PCTY","ARW","AVT","NSIT","IM","SNX","TTM","FLEX","JBL"],
    "Publishing":                  ["NYT","GCI","MDP","SSP","NWSA","PSO","WLY","SCHL","ENR","HMH"],
    "REIT Healthcare":             ["WELL","VTR","OHI","PEAK","HR","SBRA","DOC","LTC","NHI","DHC"],
    "Insurance Life":              ["MET","PRU","AFL","LNC","GL","CNO","PFG","FG","NWLI","EQH"],
    "Personal Services":           ["H&R","ROL","CPRT","SPGI","MCO","FDS","ICE","CME","MSCI","CBOE"],
    "Confectioners":               ["HSY","MDLZ","TR","RMCF","BFAM"],
    "Insurance Reinsurance":       ["RNR","RGA","EG","SPNT","HG","BNR","RLI","ACGL","AFG","WRB"],
    "Financial Conglomerates":     ["BX","KKR","APO","ARES","BN","ONEX","IVZ","AMG","HLNE","STEP"],
    "Insurance P&C":               ["CB","PGR","ALL","TRV","HIG","CNA","WRB","CINF","AFG","MKL"],
    "REIT Office":                 ["BXP","VNO","SLG","HIW","CUZ","PDM","DEI","OFC","PGRE","ESRT"],
    "Marine Shipping":             ["ZIM","DAC","GOGL","SBLK","EGLE","GNK","NMM","STNG","INSW","DHT"],
    "Railroads":                   ["UNP","CSX","NSC","CP","CNI","WAB","TRN","GWR","RAIL"],
    "Entertainment":               ["DIS","NFLX","WBD","PARA","CMCSA","LYV","AMC","IMAX","RBLX","U"],
    "Gambling":                    ["DKNG","FLUT","MGM","LVS","WYNN","CZR","PENN","RSI","BALY","EVRI"],
    "Specialty Business Services": ["V","MA","ADP","PAYX","PAYC","PCTY","HUBS","CRM","INTU","BILL"],
}

ALL_TICKERS = {**SECTORS, **INDUSTRIES}

# ── HELPER FUNCTIONS ─────────────────────────────────────────────────────────

@st.cache_data(ttl=3600)
def fetch_all_data():
    tickers = list(set(ALL_TICKERS.values())) + ["SPY"]
    raw = yf.download(tickers, period="1y", interval="1d",
                      auto_adjust=True, progress=False, group_by="ticker")
    return raw

@st.cache_data(ttl=3600)
def fetch_stocks_data(tickers_tuple):
    tickers = list(tickers_tuple)
    if not tickers:
        return pd.DataFrame()
    try:
        raw = yf.download(tickers, period="6mo", interval="1d",
                          auto_adjust=True, progress=False, group_by="ticker")
        return raw
    except Exception:
        return pd.DataFrame()

def get_close(data, ticker):
    try:
        if ticker in data.columns.get_level_values(0):
            return data[ticker]["Close"].dropna()
        return pd.Series(dtype=float)
    except Exception:
        return pd.Series(dtype=float)

def calc_returns(close):
    if len(close) < 2:
        return {}
    c = close.iloc[-1]
    def ret(n):
        if len(close) > n:
            return round((c / close.iloc[-n-1] - 1) * 100, 2)
        return np.nan
    return {"1D": ret(1), "1W": ret(5), "1M": ret(21),
            "3M": ret(63), "6M": ret(126),
            "YTD": round((c / close.iloc[0] - 1) * 100, 2)}

def calc_rs_raw(close, spy_close):
    if len(close) < 65 or len(spy_close) < 65:
        return np.nan
    try:
        def score(s, n1, n2, n3, n4):
            r = lambda n: s.iloc[-1]/s.iloc[-n]-1 if len(s)>n else 0
            return r(n1)*0.4 + r(n2)*0.2 + r(n3)*0.2 + r(n4)*0.2
        return score(close,63,42,21,10) - score(spy_close,63,42,21,10)
    except Exception:
        return np.nan

def rs_rating(raw_scores: pd.Series) -> pd.Series:
    return (raw_scores.rank(pct=True) * 98 + 1).round(0).astype("Int64")

def color_ret(val):
    if pd.isna(val): return "color:#718096"
    if val > 3:  return "color:#48bb78;font-weight:bold"
    if val > 0:  return "color:#68d391"
    if val > -3: return "color:#fc8181"
    return "color:#e53e3e;font-weight:bold"

def color_rs(val):
    if pd.isna(val): return ""
    if val >= 90: return "color:#f6e05e;font-weight:bold"
    if val >= 75: return "color:#90cdf4;font-weight:bold"
    if val >= 50: return "color:#e0e0e0"
    return "color:#718096"

def stage_color(stage):
    return {"1A":"#ed8936","1B":"#f6e05e","2A":"#48bb78","2B":"#38a169",
            "2C":"#9f7aea","3":"#fc8181","4":"#e53e3e"}.get(stage,"#718096")

def get_stock_stage(close):
    if len(close) < 200:
        return "?"
    try:
        c    = float(close.iloc[-1])
        s50  = float(close.rolling(50).mean().iloc[-1])
        s150 = float(close.rolling(150).mean().iloc[-1])
        s200 = float(close.rolling(200).mean().iloc[-1])
        s200_slope = float(close.rolling(200).mean().iloc[-1]) - float(close.rolling(200).mean().iloc[-20])
        if c > s50 > s150 > s200 and s200_slope > 0:
            ema10 = float(close.ewm(span=10).mean().iloc[-1])
            return "2A" if c > ema10 else "2B"
        elif c < s50 and s200_slope < 0:
            return "4"
        elif c > s200 and s200_slope < 0:
            return "3"
        elif c < s50 and s200_slope >= 0:
            return "1B"
        return "1A"
    except Exception:
        return "?"

# ── LOAD DATA ────────────────────────────────────────────────────────────────

st.title("Sektor & Industry Monitor")
st.caption("Monitorowanie sily relatywnej sektorow i branzy | Dane: Yahoo Finance (ETF proxy)")

col_btn, col_time, _ = st.columns([1, 2, 5])
with col_btn:
    if st.button("Odswiez dane"):
        st.cache_data.clear()
with col_time:
    st.caption(f"Aktualizacja: {datetime.now().strftime('%H:%M:%S %d.%m.%Y')}")

with st.spinner("Pobieranie danych ETF..."):
    data = fetch_all_data()

spy_close = get_close(data, "SPY")

def build_df(ticker_dict):
    rows = []
    for name, ticker in ticker_dict.items():
        close = get_close(data, ticker)
        if len(close) < 5: continue
        rets   = calc_returns(close)
        rs_raw = calc_rs_raw(close, spy_close)
        rows.append({"Nazwa": name, "ETF": ticker,
                     "Cena": round(float(close.iloc[-1]), 2),
                     **rets, "_rs_raw": rs_raw})
    df = pd.DataFrame(rows)
    if df.empty: return df
    rs_s = pd.Series({r["Nazwa"]: r["_rs_raw"] for _, r in df.iterrows()})
    df["RS"] = rs_rating(rs_s).values
    return df.drop(columns=["_rs_raw"])

sector_df   = build_df(SECTORS)
industry_df = build_df(INDUSTRIES)

# ── TABS ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Tabela RS",
    "Quadrant (Weekly vs Monthly)",
    "Heatmapa",
    "Wykresy porownawcze",
    "Leading Stocks in Strong Industries",
])

# ════ TAB 1 — TABELA ════════════════════════════════════════════════════════
with tab1:
    st.subheader("Relative Strength — Sektory i Branze")
    view     = st.radio("Pokaz:", ["Sektory tematyczne","Branze dodatkowe","Wszystko"], horizontal=True)
    sort_col = st.selectbox("Sortuj po:", ["RS","1D","1W","1M","3M","6M","YTD"], index=0)

    df_show = (sector_df if view=="Sektory tematyczne"
               else industry_df if view=="Branze dodatkowe"
               else pd.concat([sector_df, industry_df], ignore_index=True))

    if df_show.empty:
        st.warning("Brak danych.")
    else:
        df_show  = df_show.sort_values(sort_col, ascending=False)
        ret_cols = [c for c in ["1D","1W","1M","3M","6M","YTD"] if c in df_show.columns]
        cols_ok  = [c for c in ["Nazwa","ETF","Cena","RS"]+ret_cols if c in df_show.columns]
        styled = (df_show[cols_ok].style
            .map(color_ret, subset=ret_cols)
            .map(color_rs,  subset=["RS"])
            .format({"Cena":"{:.2f}","RS":"{:d}",**{c:"{:+.2f}%" for c in ret_cols}}, na_rep="—")
            .set_properties(**{"text-align":"center"}))
        st.dataframe(styled, use_container_width=True, height=700)
        st.download_button("Pobierz CSV",
            df_show.to_csv(index=False).encode("utf-8"),
            f"sektory_{datetime.now().strftime('%Y%m%d')}.csv")

# ════ TAB 2 — QUADRANT ══════════════════════════════════════════════════════
with tab2:
    st.subheader("Quadrant: Weekly RS vs Monthly RS")
    quad_view = st.radio("Dane:", ["Sektory","Branze","Oba"], horizontal=True, key="qv")
    df_q = (sector_df if quad_view=="Sektory"
            else industry_df if quad_view=="Branze"
            else pd.concat([sector_df, industry_df], ignore_index=True))

    if df_q.empty or "1W" not in df_q.columns:
        st.warning("Brak danych.")
    else:
        df_q = df_q.dropna(subset=["1W","1M"])
        mw, mm = df_q["1W"].median(), df_q["1M"].median()

        def quad(r):
            if r["1W"]>=mw and r["1M"]>=mm: return "Strong"
            if r["1W"]>=mw and r["1M"]<mm:  return "Improving"
            if r["1W"]<mw  and r["1M"]>=mm: return "Weakening"
            return "Weak"

        df_q["Quadrant"] = df_q.apply(quad, axis=1)
        cmap = {"Strong":"#48bb78","Improving":"#90cdf4","Weakening":"#f6e05e","Weak":"#fc8181"}

        fig = px.scatter(df_q, x="1W", y="1M", text="Nazwa", color="Quadrant",
                         color_discrete_map=cmap, size=[12]*len(df_q),
                         hover_data={"ETF":True,"RS":True,"3M":True,"Quadrant":False},
                         labels={"1W":"Zwrot Tygodniowy %","1M":"Zwrot Miesieczny %"})
        fig.add_hline(y=mm, line_dash="dash", line_color="#4a5568", line_width=1)
        fig.add_vline(x=mw, line_dash="dash", line_color="#4a5568", line_width=1)
        xr = df_q["1W"].max()-df_q["1W"].min()
        yr = df_q["1M"].max()-df_q["1M"].min()
        for lbl,xp,yp,col in [
            ("STRONG",   df_q["1W"].max()-xr*0.1, df_q["1M"].max()-yr*0.05, "#48bb78"),
            ("IMPROVING",df_q["1W"].max()-xr*0.1, df_q["1M"].min()+yr*0.05, "#90cdf4"),
            ("WEAKENING",df_q["1W"].min()+xr*0.02,df_q["1M"].max()-yr*0.05, "#f6e05e"),
            ("WEAK",     df_q["1W"].min()+xr*0.02,df_q["1M"].min()+yr*0.05, "#fc8181"),
        ]:
            fig.add_annotation(x=xp,y=yp,text=lbl,font=dict(color=col,size=13),showarrow=False,opacity=0.5)
        fig.update_traces(textposition="top center", textfont=dict(size=9,color="#e0e0e0"))
        fig.update_layout(plot_bgcolor="#0e1117",paper_bgcolor="#0e1117",font_color="#e0e0e0",
                          height=650,legend=dict(bgcolor="#1a1f2e"),
                          xaxis=dict(gridcolor="#1a1f2e"),yaxis=dict(gridcolor="#1a1f2e"))
        st.plotly_chart(fig, use_container_width=True)

        cols4 = st.columns(4)
        for i,(qn,col) in enumerate([("Strong","#48bb78"),("Improving","#90cdf4"),
                                      ("Weakening","#f6e05e"),("Weak","#fc8181")]):
            with cols4[i]:
                sub = df_q[df_q["Quadrant"]==qn][["Nazwa","1W","1M","RS"]].sort_values("RS",ascending=False)
                st.markdown(f"**{qn}** ({len(sub)})")
                st.dataframe(sub.set_index("Nazwa"), use_container_width=True, height=300)

# ════ TAB 3 — HEATMAPA ══════════════════════════════════════════════════════
with tab3:
    st.subheader("Heatmapa Performance")
    heat_tf   = st.selectbox("Timeframe:", ["1D","1W","1M","3M","6M","YTD"], index=1)
    heat_view = st.radio("Dane:", ["Sektory","Branze"], horizontal=True, key="hv")
    df_heat   = sector_df.copy() if heat_view=="Sektory" else industry_df.copy()

    if df_heat.empty or heat_tf not in df_heat.columns:
        st.warning("Brak danych.")
    else:
        df_heat = df_heat.dropna(subset=[heat_tf]).sort_values(heat_tf, ascending=False)
        vals,names,etfs,rs_vals = (df_heat[heat_tf].values, df_heat["Nazwa"].values,
                                   df_heat["ETF"].values,   df_heat["RS"].values)
        vmax  = max(abs(vals.max()), abs(vals.min()), 1)
        fig2  = go.Figure()
        ncols,nrows = 5, int(np.ceil(len(df_heat)/5))
        for idx,(name,val,etf,rv) in enumerate(zip(names,vals,etfs,rs_vals)):
            r2,c2 = idx//ncols, idx%ncols
            n = val/vmax
            if n>0: rgb = (int(20+n*30),int(100+n*100),int(60+n*60))
            else:   rgb = (int(180+abs(n)*60),int(30+abs(n)*20),30)
            fig2.add_trace(go.Scatter(
                x=[c2+0.5],y=[nrows-r2-0.5],mode="markers+text",
                marker=dict(symbol="square",size=80,color=f"rgb{rgb}",line=dict(color="#0e1117",width=2)),
                text=f"<b>{name}</b><br>{val:+.1f}%<br>RS:{rv}",
                textfont=dict(color="white",size=8),
                hovertemplate=f"<b>{name}</b> ({etf})<br>{heat_tf}: {val:+.2f}%<br>RS: {rv}<extra></extra>",
                showlegend=False))
        fig2.update_layout(plot_bgcolor="#0e1117",paper_bgcolor="#0e1117",
                           height=max(400,nrows*110),
                           xaxis=dict(visible=False,range=[0,ncols]),
                           yaxis=dict(visible=False,range=[0,nrows]),
                           margin=dict(l=10,r=10,t=30,b=10))
        st.plotly_chart(fig2, use_container_width=True)
        c1,c2 = st.columns(2)
        with c1:
            st.markdown("**TOP 5**")
            st.dataframe(df_heat.nlargest(5,heat_tf)[["Nazwa","ETF",heat_tf,"RS"]].set_index("Nazwa"),use_container_width=True)
        with c2:
            st.markdown("**BOTTOM 5**")
            st.dataframe(df_heat.nsmallest(5,heat_tf)[["Nazwa","ETF",heat_tf,"RS"]].set_index("Nazwa"),use_container_width=True)

# ════ TAB 4 — WYKRESY ═══════════════════════════════════════════════════════
with tab4:
    st.subheader("Wykresy porownawcze (znormalizowane)")
    comp_view = st.radio("Zrodlo:", ["Sektory","Branze","Mieszane"], horizontal=True, key="cv")
    options   = (list(SECTORS.keys()) if comp_view=="Sektory"
                 else list(INDUSTRIES.keys()) if comp_view=="Branze"
                 else list(SECTORS.keys())+list(INDUSTRIES.keys()))
    selected  = st.multiselect("Wybierz do porownania (max 10):",
                               options, default=options[:5], max_selections=10)
    period_map   = {"1 miesiac":21,"3 miesiace":63,"6 miesiecy":126,"1 rok":252}
    period_label = st.select_slider("Okres:", list(period_map.keys()), value="3 miesiace")
    n_days       = period_map[period_label]
    add_spy      = st.checkbox("Dodaj SPY jako benchmark", value=True)

    if selected:
        fig3 = go.Figure()
        tmap = {**SECTORS,**INDUSTRIES}
        if add_spy:
            sc = spy_close.tail(n_days)
            if len(sc)>0:
                norm = sc/sc.iloc[0]*100
                fig3.add_trace(go.Scatter(x=norm.index,y=norm.values,name="SPY",
                                          line=dict(color="#718096",width=2,dash="dash")))
        colors = px.colors.qualitative.Set2 + px.colors.qualitative.Pastel
        for i,name in enumerate(selected):
            tk = tmap.get(name)
            if not tk: continue
            cl = get_close(data,tk).tail(n_days)
            if len(cl)<2: continue
            norm = cl/cl.iloc[0]*100
            ret  = round((cl.iloc[-1]/cl.iloc[0]-1)*100,2)
            fig3.add_trace(go.Scatter(x=norm.index,y=norm.values,
                name=f"{name} ({ret:+.1f}%)",line=dict(color=colors[i%len(colors)],width=2)))
        fig3.add_hline(y=100,line_dash="dot",line_color="#4a5568",line_width=1)
        fig3.update_layout(plot_bgcolor="#0e1117",paper_bgcolor="#0e1117",font_color="#e0e0e0",
                           height=550,hovermode="x unified",
                           yaxis_title="Znormalizowana cena (start=100)",xaxis_title="Data",
                           legend=dict(bgcolor="#1a1f2e"),xaxis=dict(gridcolor="#1a1f2e"),
                           yaxis=dict(gridcolor="#1a1f2e"))
        st.plotly_chart(fig3, use_container_width=True)

        rs_data = []
        for name in selected:
            m = pd.concat([sector_df,industry_df])
            m = m[m["Nazwa"]==name]
            if not m.empty: rs_data.append({"Nazwa":name,"RS":int(m["RS"].iloc[0])})
        if rs_data:
            rs_df = pd.DataFrame(rs_data).sort_values("RS",ascending=True)
            fig4  = px.bar(rs_df,x="RS",y="Nazwa",orientation="h",
                           color="RS",color_continuous_scale="RdYlGn",range_color=[0,99])
            fig4.update_layout(plot_bgcolor="#0e1117",paper_bgcolor="#0e1117",
                               font_color="#e0e0e0",height=350,coloraxis_showscale=False,
                               xaxis=dict(gridcolor="#1a1f2e",range=[0,100]),
                               yaxis=dict(gridcolor="#0e1117"))
            st.plotly_chart(fig4, use_container_width=True)

# ════ TAB 5 — LEADING STOCKS IN STRONG INDUSTRIES ═══════════════════════════
with tab5:
    st.subheader("Leading Stocks in Strong Industries")
    st.caption("Branze posortowane od najsilniejszej. Spolki posortowane wg market cap (largest cap = strongest w branzy).")

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        min_rs_ind = st.slider("Min RS branzy (ETF)", 0, 99, 60, key="ls_rs")
    with col_b:
        sort_ind_by = st.selectbox("Sortuj branze po:", ["RS","1W","1M","3M"], key="ls_sort")
    with col_c:
        show_stage = st.checkbox("Pokazuj Stage Analysis dla spolek", value=True, key="ls_stage")

    # Pobierz RS dla branzy na podstawie INDUSTRY_STOCKS kluczy
    # Mapujemy nazwy branzy na ETF proxy jesli sa w SECTORS/INDUSTRIES
    etf_proxy_map = {**{k: v for k,v in SECTORS.items()},
                     **{k: v for k,v in INDUSTRIES.items()}}

    # Buduj RS dla branzy z INDUSTRY_STOCKS
    ind_rs_rows = []
    for ind_name in INDUSTRY_STOCKS.keys():
        # Znajdz najblizszy ETF lub policz RS ze spolek
        best_etf = None
        for sector_name, etf in etf_proxy_map.items():
            if any(w in ind_name.lower() for w in sector_name.lower().split()):
                best_etf = etf
                break

        # Oblicz RS z ETF jesli znaleziono, inaczej nan
        rs_val = 50  # default
        ret_1w = ret_1m = ret_3m = np.nan
        if best_etf:
            cl = get_close(data, best_etf)
            if len(cl) > 65:
                raw = calc_rs_raw(cl, spy_close)
                rets = calc_returns(cl)
                ret_1w = rets.get("1W", np.nan)
                ret_1m = rets.get("1M", np.nan)
                ret_3m = rets.get("3M", np.nan)

        ind_rs_rows.append({
            "Branza": ind_name,
            "Ticker ETF": best_etf or "—",
            "1W": ret_1w,
            "1M": ret_1m,
            "3M": ret_3m,
            "# Spolek": len(INDUSTRY_STOCKS[ind_name]),
        })

    ind_rs_df = pd.DataFrame(ind_rs_rows)

    # Pobierz dane spolek (leniwie — tylko top branzy)
    if st.button("Zaladuj dane spolek (moze chwile potrwac)", key="load_stocks"):
        st.session_state["stocks_loaded"] = True

    stocks_loaded = st.session_state.get("stocks_loaded", False)

    # Dane spolek z yfinance
    @st.cache_data(ttl=3600)
    def get_stock_info(tickers_tuple):
        results = {}
        tickers = list(tickers_tuple)
        try:
            raw = yf.download(tickers, period="1y", interval="1d",
                              auto_adjust=True, progress=False, group_by="ticker")
            for tk in tickers:
                try:
                    if len(tickers) == 1:
                        cl = raw["Close"].dropna()
                    else:
                        cl = raw[tk]["Close"].dropna() if tk in raw.columns.get_level_values(0) else pd.Series(dtype=float)
                    if len(cl) < 5:
                        continue
                    rets  = calc_returns(cl)
                    stage = get_stock_stage(cl) if len(cl) >= 200 else "?"
                    results[tk] = {
                        "1D": rets.get("1D", np.nan),
                        "1W": rets.get("1W", np.nan),
                        "1M": rets.get("1M", np.nan),
                        "Stage": stage,
                        "Price": round(float(cl.iloc[-1]), 2),
                    }
                except Exception:
                    pass
        except Exception:
            pass
        return results

    # Wyswietl branze + spolki
    n_cols = 3
    ind_sorted = ind_rs_df.sort_values(sort_ind_by if sort_ind_by in ind_rs_df.columns else "Branza",
                                        ascending=False, na_position="last")

    for row_start in range(0, len(ind_sorted), n_cols):
        cols = st.columns(n_cols)
        for ci, (_, row) in enumerate(ind_sorted.iloc[row_start:row_start+n_cols].iterrows()):
            with cols[ci]:
                ind_name = row["Branza"]
                stks     = INDUSTRY_STOCKS.get(ind_name, [])

                # Kolor naglowka wg zwrotu 1W
                w1 = row["1W"]
                if pd.isna(w1):   hdr_color = "#2d3748"
                elif w1 > 2:      hdr_color = "#1a4731"
                elif w1 > 0:      hdr_color = "#1a3a2a"
                elif w1 > -2:     hdr_color = "#3a1a1a"
                else:             hdr_color = "#4a1a1a"

                w1_str = f"{w1:+.1f}%" if not pd.isna(w1) else "—"
                m1_str = f"{row['1M']:+.1f}%" if not pd.isna(row["1M"]) else "—"
                m3_str = f"{row['3M']:+.1f}%" if not pd.isna(row["3M"]) else "—"

                st.markdown(
                    f"""<div style="background:{hdr_color};border-radius:6px;padding:8px 10px;margin-bottom:4px;">
                    <b style="font-size:13px">{ind_name}</b><br>
                    <span style="font-size:11px;color:#a0aec0">
                    ETF: {row['Ticker ETF']} &nbsp;|&nbsp;
                    1W: <b style="color:{'#48bb78' if not pd.isna(w1) and w1>0 else '#fc8181'}">{w1_str}</b> &nbsp;
                    1M: {m1_str} &nbsp;
                    3M: {m3_str}
                    </span></div>""",
                    unsafe_allow_html=True
                )

                if stocks_loaded:
                    stock_data = get_stock_info(tuple(stks))
                    chips_html = ""
                    for tk in stks:
                        info = stock_data.get(tk, {})
                        stg  = info.get("Stage","?")
                        d1   = info.get("1D", np.nan)
                        scol = stage_color(stg)
                        dcol = "#48bb78" if not pd.isna(d1) and d1>0 else "#fc8181"
                        d1s  = f"{d1:+.1f}%" if not pd.isna(d1) else ""
                        chips_html += (
                            f'<span style="display:inline-block;background:#1a1f2e;border:1px solid {scol};'
                            f'border-radius:4px;padding:2px 6px;margin:2px;font-size:11px;">'
                            f'<b>{tk}</b> '
                            f'<span style="color:{scol};font-size:10px">{stg}</span> '
                            f'<span style="color:{dcol};font-size:10px">{d1s}</span>'
                            f'</span>'
                        )
                    if chips_html:
                        st.markdown(chips_html, unsafe_allow_html=True)
                    else:
                        # Pokaz tylko tickery bez danych
                        simple = " ".join([f"`{t}`" for t in stks])
                        st.markdown(simple)
                else:
                    # Bez danych — pokaz same tickery
                    simple_html = " ".join([
                        f'<span style="background:#1a1f2e;border-radius:3px;padding:1px 5px;'
                        f'font-size:11px;margin:1px;display:inline-block">{t}</span>'
                        for t in stks
                    ])
                    st.markdown(simple_html, unsafe_allow_html=True)

                st.markdown("<div style='margin-bottom:8px'></div>", unsafe_allow_html=True)

    if not stocks_loaded:
        st.info("Kliknij 'Zaladuj dane spolek' aby zobaczyc Stage Analysis i zmiane dzienna dla kazdej spolki.")

st.divider()
st.caption("Dane z Yahoo Finance (ETF proxy). Opoznienie do 15 min. Nie stanowi porady inwestycyjnej.")