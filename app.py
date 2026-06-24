from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="AX Material Control",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)


CATEGORIES = ["철물", "전기", "배관", "소모품", "안전용품", "공구", "포장재"]
UNITS = ["EA", "BOX", "M", "SET", "ROLL", "KG"]
STATUSES = ["정상", "주의", "부족"]
ORDER_STATUSES = ["요청 대기", "승인", "발주 완료", "입고 완료"]


def inject_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Pretendard:wght@400;500;600;700;800&display=swap');

        :root {
            --bg: #07111f;
            --panel: rgba(15, 27, 46, 0.82);
            --panel-strong: rgba(20, 36, 61, 0.94);
            --line: rgba(148, 163, 184, 0.2);
            --text: #e5eef9;
            --muted: #91a4bd;
            --blue: #38bdf8;
            --cyan: #22d3ee;
            --green: #34d399;
            --amber: #fbbf24;
            --red: #fb7185;
        }

        html, body, [class*="css"] {
            font-family: Pretendard, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }

        .stApp {
            background:
                radial-gradient(circle at top left, rgba(56, 189, 248, 0.22), transparent 32rem),
                radial-gradient(circle at 82% 8%, rgba(52, 211, 153, 0.16), transparent 26rem),
                linear-gradient(135deg, #07111f 0%, #0a1324 45%, #0d1829 100%);
            color: var(--text);
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(8, 16, 30, 0.98), rgba(12, 23, 40, 0.96));
            border-right: 1px solid var(--line);
        }

        section[data-testid="stSidebar"] * {
            color: #dbeafe;
        }

        .block-container {
            padding-top: 1.15rem;
            padding-bottom: 3rem;
            max-width: 1500px;
        }

        div[data-testid="stDecoration"] {
            background: linear-gradient(90deg, var(--blue), var(--green));
        }

        #MainMenu, footer {
            visibility: hidden;
        }

        header[data-testid="stHeader"] {
            background: transparent;
        }

        header[data-testid="stHeader"] button {
            color: #e5eef9;
            background: rgba(15, 27, 46, 0.72);
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 10px;
        }

        h1, h2, h3 {
            letter-spacing: 0;
        }

        .hero {
            position: relative;
            overflow: hidden;
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 24px;
            padding: 30px 32px;
            margin-bottom: 22px;
            background:
                linear-gradient(135deg, rgba(15, 27, 46, 0.96), rgba(15, 23, 42, 0.78)),
                radial-gradient(circle at 88% 20%, rgba(34, 211, 238, 0.28), transparent 18rem);
            box-shadow: 0 30px 90px rgba(0, 0, 0, 0.34);
        }

        .hero:after {
            content: "";
            position: absolute;
            right: -90px;
            top: -120px;
            width: 360px;
            height: 360px;
            border-radius: 999px;
            background: conic-gradient(from 160deg, rgba(56,189,248,.35), rgba(52,211,153,.25), rgba(99,102,241,.14), rgba(56,189,248,.35));
            filter: blur(4px);
            opacity: .9;
        }

        .hero > * {
            position: relative;
            z-index: 1;
        }

        .eyebrow {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 7px 11px;
            border: 1px solid rgba(56, 189, 248, 0.34);
            border-radius: 999px;
            color: #b7eaff;
            background: rgba(8, 47, 73, 0.42);
            font-size: 13px;
            font-weight: 700;
        }

        .hero h1 {
            margin: 16px 0 8px;
            font-size: 42px;
            line-height: 1.08;
            font-weight: 800;
            color: #f8fbff;
        }

        .hero p {
            max-width: 760px;
            margin: 0;
            color: #a9bdd4;
            font-size: 16px;
            line-height: 1.72;
        }

        .metric-card {
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 18px;
            padding: 18px 18px 16px;
            background: linear-gradient(180deg, rgba(20, 36, 61, 0.9), rgba(15, 27, 46, 0.72));
            box-shadow: 0 18px 50px rgba(0, 0, 0, 0.24);
            min-height: 124px;
        }

        .metric-label {
            color: var(--muted);
            font-size: 13px;
            font-weight: 700;
        }

        .metric-value {
            margin-top: 11px;
            color: #f8fbff;
            font-size: 28px;
            line-height: 1.05;
            font-weight: 800;
        }

        .metric-delta {
            margin-top: 10px;
            color: #9fb5cf;
            font-size: 12px;
            font-weight: 600;
        }

        .metric-accent-blue { box-shadow: inset 0 1px 0 rgba(56, 189, 248, .28), 0 18px 50px rgba(0,0,0,.24); }
        .metric-accent-green { box-shadow: inset 0 1px 0 rgba(52, 211, 153, .3), 0 18px 50px rgba(0,0,0,.24); }
        .metric-accent-amber { box-shadow: inset 0 1px 0 rgba(251, 191, 36, .3), 0 18px 50px rgba(0,0,0,.24); }
        .metric-accent-red { box-shadow: inset 0 1px 0 rgba(251, 113, 133, .3), 0 18px 50px rgba(0,0,0,.24); }

        .section-card {
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 20px;
            padding: 20px;
            background: rgba(15, 27, 46, 0.78);
            box-shadow: 0 20px 70px rgba(0, 0, 0, 0.25);
            margin-bottom: 18px;
        }

        .section-title {
            display: flex;
            align-items: baseline;
            justify-content: space-between;
            gap: 14px;
            margin-bottom: 14px;
        }

        .section-title h3 {
            margin: 0;
            color: #f8fbff;
            font-size: 20px;
            font-weight: 800;
        }

        .section-title span {
            color: var(--muted);
            font-size: 13px;
            font-weight: 600;
        }

        .status-badge {
            display: inline-flex;
            justify-content: center;
            min-width: 54px;
            padding: 5px 10px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 800;
        }

        .status-ok { color: #bbf7d0; background: rgba(22, 163, 74, .18); border: 1px solid rgba(74, 222, 128, .28); }
        .status-warn { color: #fde68a; background: rgba(217, 119, 6, .18); border: 1px solid rgba(251, 191, 36, .3); }
        .status-danger { color: #fecdd3; background: rgba(225, 29, 72, .18); border: 1px solid rgba(251, 113, 133, .34); }

        .material-tile {
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 18px;
            padding: 16px;
            background: linear-gradient(180deg, rgba(20,36,61,.78), rgba(15,27,46,.72));
            min-height: 150px;
        }

        .material-code {
            color: #93c5fd;
            font-size: 12px;
            font-weight: 800;
        }

        .material-name {
            margin: 7px 0 10px;
            color: #f8fbff;
            font-size: 18px;
            font-weight: 800;
        }

        .material-meta {
            color: #a9bdd4;
            font-size: 13px;
            line-height: 1.65;
        }

        div[data-testid="stDataFrame"] {
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 16px;
            overflow: hidden;
        }

        .stButton > button, .stDownloadButton > button {
            border: 1px solid rgba(56, 189, 248, 0.35);
            border-radius: 12px;
            background: linear-gradient(135deg, rgba(14, 165, 233, 0.95), rgba(16, 185, 129, 0.9));
            color: white;
            font-weight: 800;
            min-height: 42px;
            box-shadow: 0 14px 32px rgba(14, 165, 233, .18);
        }

        .stButton > button:hover, .stDownloadButton > button:hover {
            border-color: rgba(125, 211, 252, .8);
            color: white;
            filter: brightness(1.05);
        }

        div[data-baseweb="input"], div[data-baseweb="select"] > div, textarea {
            border-radius: 12px !important;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background: rgba(15, 27, 46, .52);
            border: 1px solid rgba(148, 163, 184, .16);
            border-radius: 16px;
            padding: 6px;
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 12px;
            padding: 10px 16px;
            color: #cbd5e1;
            font-weight: 800;
        }

        .stTabs [aria-selected="true"] {
            background: rgba(56, 189, 248, .18);
            color: #f8fbff;
        }

        .small-note {
            color: #91a4bd;
            font-size: 13px;
            line-height: 1.6;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def status_for_stock(current: int, safety: int) -> str:
    if current < safety:
        return "부족"
    if current <= safety * 1.3:
        return "주의"
    return "정상"


def status_badge(status: str) -> str:
    css = {"정상": "status-ok", "주의": "status-warn", "부족": "status-danger"}.get(status, "status-ok")
    return f'<span class="status-badge {css}">{status}</span>'


def money(value: float) -> str:
    return f"{int(value):,}원"


def make_materials() -> pd.DataFrame:
    rows = [
        ["MAT-1001", "아연도금 육각볼트 M12", "철물", "M12 x 60", "BOX", 64, 30, 42000, "A-01", "대한체결"],
        ["MAT-1002", "스테인리스 너트 M10", "철물", "M10", "BOX", 18, 24, 36000, "A-02", "대한체결"],
        ["MAT-2001", "CV 전선 6SQ", "전기", "6SQ 100M", "ROLL", 12, 8, 148000, "B-04", "한빛전기"],
        ["MAT-2002", "누전차단기 30A", "전기", "2P 30A", "EA", 7, 12, 28500, "B-02", "한빛전기"],
        ["MAT-3001", "PVC 배관 25A", "배관", "25A 4M", "EA", 96, 50, 7200, "C-01", "세진배관"],
        ["MAT-3002", "스테인리스 엘보", "배관", "50A", "EA", 22, 20, 15600, "C-03", "세진배관"],
        ["MAT-4001", "산업용 장갑", "안전용품", "L", "BOX", 9, 20, 18500, "D-01", "세이프코"],
        ["MAT-4002", "보안경", "안전용품", "투명", "EA", 34, 18, 9200, "D-02", "세이프코"],
        ["MAT-5001", "절단석 4인치", "소모품", "4 inch", "BOX", 14, 18, 22500, "E-05", "툴마켓"],
        ["MAT-5002", "마스킹 테이프", "소모품", "48mm", "ROLL", 72, 35, 2700, "E-02", "팩토리몰"],
        ["MAT-6001", "충전 임팩드릴", "공구", "18V", "SET", 5, 3, 238000, "F-01", "툴마켓"],
        ["MAT-7001", "스트레치 필름", "포장재", "500mm", "ROLL", 16, 22, 13200, "G-01", "팩토리몰"],
    ]
    df = pd.DataFrame(
        rows,
        columns=[
            "code",
            "name",
            "category",
            "spec",
            "unit",
            "stock",
            "safety_stock",
            "unit_price",
            "location",
            "supplier",
        ],
    )
    df["status"] = df.apply(lambda r: status_for_stock(int(r["stock"]), int(r["safety_stock"])), axis=1)
    df["updated_at"] = date.today().isoformat()
    return df


def make_transactions(materials: pd.DataFrame) -> pd.DataFrame:
    base = date.today()
    rows = [
        ["TRX-9001", "입고", "MAT-1001", "아연도금 육각볼트 M12", 24, base - timedelta(days=1), "김도현", "대한체결", "정기 입고"],
        ["TRX-9002", "출고", "MAT-3001", "PVC 배관 25A", 30, base - timedelta(days=2), "이지윤", "2공장 설비팀", "현장 보수"],
        ["TRX-9003", "출고", "MAT-4001", "산업용 장갑", 8, base - timedelta(days=2), "박민재", "안전관리팀", "월간 지급"],
        ["TRX-9004", "입고", "MAT-2001", "CV 전선 6SQ", 6, base - timedelta(days=4), "최서연", "한빛전기", "긴급 보충"],
        ["TRX-9005", "출고", "MAT-5001", "절단석 4인치", 10, base - timedelta(days=5), "김도현", "가공라인", "소모품 출고"],
    ]
    return pd.DataFrame(rows, columns=["id", "type", "code", "name", "qty", "date", "owner", "target", "memo"])


def make_orders(materials: pd.DataFrame) -> pd.DataFrame:
    low = materials[materials["status"].isin(["부족", "주의"])].head(4)
    rows = []
    for idx, row in low.iterrows():
        rows.append(
            [
                f"PO-{2400 + idx}",
                row["code"],
                row["name"],
                max(int(row["safety_stock"] * 2 - row["stock"]), 1),
                row["supplier"],
                date.today().isoformat(),
                (date.today() + timedelta(days=7 + idx)).isoformat(),
                "요청 대기" if idx % 2 == 0 else "승인",
                "안전 재고 기준 자동 추천",
            ]
        )
    return pd.DataFrame(
        rows,
        columns=["request_id", "code", "name", "qty", "supplier", "request_date", "due_date", "status", "memo"],
    )


def initialize_state() -> None:
    if "materials" not in st.session_state:
        st.session_state.materials = make_materials()
    if "transactions" not in st.session_state:
        st.session_state.transactions = make_transactions(st.session_state.materials)
    if "orders" not in st.session_state:
        st.session_state.orders = make_orders(st.session_state.materials)


def refresh_material_statuses() -> None:
    df = st.session_state.materials.copy()
    df["status"] = df.apply(lambda r: status_for_stock(int(r["stock"]), int(r["safety_stock"])), axis=1)
    st.session_state.materials = df


def chart_template() -> dict:
    return {
        "layout": {
            "paper_bgcolor": "rgba(0,0,0,0)",
            "plot_bgcolor": "rgba(0,0,0,0)",
            "font": {"color": "#dbeafe", "family": "Pretendard"},
            "margin": {"l": 10, "r": 10, "t": 26, "b": 10},
            "xaxis": {"gridcolor": "rgba(148,163,184,.12)", "zerolinecolor": "rgba(148,163,184,.12)"},
            "yaxis": {"gridcolor": "rgba(148,163,184,.12)", "zerolinecolor": "rgba(148,163,184,.12)"},
            "legend": {"orientation": "h", "y": -0.18},
        }
    }


def render_hero() -> None:
    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">AX MATERIAL CONTROL · LIVE DEMO</div>
            <h1>자재 흐름을 한 화면에서 통제하는 프리미엄 재고 운영 시스템</h1>
            <p>입고, 출고, 부족 재고, 발주 요청, 변동 이력을 데이터베이스 없이도 실제 운영 도구처럼 시뮬레이션합니다. Streamlit Cloud 배포에 맞춘 GitHub 기반 데모 앱입니다.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, delta: str, accent: str = "blue") -> None:
    st.markdown(
        f"""
        <div class="metric-card metric-accent-{accent}">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-delta">{delta}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def dataframe_with_status(df: pd.DataFrame) -> pd.DataFrame:
    view = df.copy()
    if "status" in view.columns:
        view["status"] = view["status"].map(status_badge)
    return view


def display_material_table(df: pd.DataFrame) -> None:
    if df.empty:
        st.info("표시할 자재 데이터가 없습니다.")
        return

    view = df.rename(
        columns={
            "code": "자재코드",
            "name": "자재명",
            "category": "카테고리",
            "spec": "규격",
            "unit": "단위",
            "stock": "현재고",
            "safety_stock": "안전재고",
            "unit_price": "단가",
            "location": "위치",
            "supplier": "공급사",
            "status": "상태",
            "updated_at": "변경일",
        }
    )
    st.dataframe(
        view,
        use_container_width=True,
        hide_index=True,
        column_config={
            "단가": st.column_config.NumberColumn(format="%d원"),
            "현재고": st.column_config.ProgressColumn(min_value=0, max_value=max(int(view["현재고"].max()), 100)),
        },
    )


def render_dashboard() -> None:
    materials = st.session_state.materials
    transactions = st.session_state.transactions
    orders = st.session_state.orders

    total_value = (materials["stock"] * materials["unit_price"]).sum()
    low_count = int((materials["status"] == "부족").sum())
    warn_count = int((materials["status"] == "주의").sum())
    inbound_count = int((transactions["type"] == "입고").sum())
    outbound_count = int((transactions["type"] == "출고").sum())
    pending_orders = int((orders["status"] == "요청 대기").sum())

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        metric_card("전체 자재", f"{len(materials):,}", "등록된 관리 품목", "blue")
    with c2:
        metric_card("총 재고 금액", money(total_value), "현재고 x 단가", "green")
    with c3:
        metric_card("부족 자재", f"{low_count}", f"주의 {warn_count}건 포함", "red" if low_count else "amber")
    with c4:
        metric_card("입고 건수", f"{inbound_count}", "세션 기준 누적", "green")
    with c5:
        metric_card("출고 건수", f"{outbound_count}", "세션 기준 누적", "amber")
    with c6:
        metric_card("발주 대기", f"{pending_orders}", "승인 전 요청", "blue")

    left, right = st.columns([1.15, 0.85])
    with left:
        st.markdown('<div class="section-card"><div class="section-title"><h3>재고 위험도</h3><span>안전 재고 기준</span></div>', unsafe_allow_html=True)
        status_df = materials.groupby("status", as_index=False).size()
        status_df["status"] = pd.Categorical(status_df["status"], categories=["정상", "주의", "부족"], ordered=True)
        status_df = status_df.sort_values("status")
        fig = px.bar(
            status_df,
            x="status",
            y="size",
            color="status",
            color_discrete_map={"정상": "#34d399", "주의": "#fbbf24", "부족": "#fb7185"},
            text="size",
        )
        fig.update_traces(textposition="outside", marker_line_width=0, width=0.58)
        fig.update_layout(chart_template()["layout"], height=330, showlegend=False, xaxis_title="", yaxis_title="품목 수")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="section-card"><div class="section-title"><h3>카테고리별 재고 금액</h3><span>원가 기준</span></div>', unsafe_allow_html=True)
        value_df = materials.assign(value=materials["stock"] * materials["unit_price"]).groupby("category", as_index=False)["value"].sum()
        fig = px.pie(value_df, values="value", names="category", hole=0.58, color_discrete_sequence=["#38bdf8", "#22d3ee", "#34d399", "#a78bfa", "#fbbf24", "#fb7185", "#60a5fa"])
        fig.update_traces(textinfo="label+percent", marker=dict(line=dict(color="rgba(255,255,255,.18)", width=1)))
        fig.update_layout(chart_template()["layout"], height=330, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    left, right = st.columns([1, 1])
    with left:
        st.markdown('<div class="section-card"><div class="section-title"><h3>부족/주의 자재</h3><span>즉시 확인 필요</span></div>', unsafe_allow_html=True)
        low = materials[materials["status"].isin(["부족", "주의"])].sort_values(["status", "stock"])
        display_material_table(low if not low.empty else materials.head(0))
        st.markdown("</div>", unsafe_allow_html=True)
    with right:
        st.markdown('<div class="section-card"><div class="section-title"><h3>최근 입출고 이력</h3><span>최신순</span></div>', unsafe_allow_html=True)
        tx = transactions.sort_values("date", ascending=False).head(8).rename(
            columns={"id": "ID", "type": "유형", "code": "자재코드", "name": "자재명", "qty": "수량", "date": "처리일", "owner": "담당자", "target": "대상", "memo": "메모"}
        )
        st.dataframe(tx, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)


def filter_materials() -> pd.DataFrame:
    materials = st.session_state.materials.copy()
    f1, f2, f3, f4 = st.columns([1.4, 1, 1, 0.8])
    with f1:
        keyword = st.text_input("검색", placeholder="자재명, 코드, 공급사 검색")
    with f2:
        category = st.selectbox("카테고리", ["전체"] + CATEGORIES)
    with f3:
        status = st.selectbox("상태", ["전체"] + STATUSES)
    with f4:
        low_only = st.checkbox("부족만 보기")

    if keyword:
        mask = (
            materials["name"].str.contains(keyword, case=False, na=False)
            | materials["code"].str.contains(keyword, case=False, na=False)
            | materials["supplier"].str.contains(keyword, case=False, na=False)
        )
        materials = materials[mask]
    if category != "전체":
        materials = materials[materials["category"] == category]
    if status != "전체":
        materials = materials[materials["status"] == status]
    if low_only:
        materials = materials[materials["status"] == "부족"]
    return materials


def render_material_tiles(df: pd.DataFrame) -> None:
    if df.empty:
        st.info("조건에 맞는 자재가 없습니다.")
        return
    cols = st.columns(3)
    for idx, (_, row) in enumerate(df.head(6).iterrows()):
        with cols[idx % 3]:
            st.markdown(
                f"""
                <div class="material-tile">
                    <div class="material-code">{row['code']} · {row['category']}</div>
                    <div class="material-name">{row['name']}</div>
                    <div>{status_badge(row['status'])}</div>
                    <div class="material-meta">
                        현재고 <b>{int(row['stock']):,}{row['unit']}</b> / 안전재고 {int(row['safety_stock']):,}{row['unit']}<br>
                        위치 {row['location']} · 공급사 {row['supplier']}<br>
                        재고금액 {money(row['stock'] * row['unit_price'])}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_materials() -> None:
    st.markdown('<div class="section-card"><div class="section-title"><h3>자재 현황</h3><span>검색, 필터, 등록</span></div>', unsafe_allow_html=True)
    filtered = filter_materials()
    render_material_tiles(filtered)
    st.write("")
    display_material_table(filtered)
    st.download_button(
        "CSV 다운로드",
        filtered.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"materials_{date.today().isoformat()}.csv",
        mime="text/csv",
    )
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="section-card"><div class="section-title"><h3>신규 자재 등록</h3><span>세션 데이터에 즉시 반영</span></div>', unsafe_allow_html=True)
    with st.form("material_form", clear_on_submit=True):
        a, b, c = st.columns(3)
        code = a.text_input("자재 코드", placeholder="MAT-8001")
        name = b.text_input("자재명", placeholder="고강도 앵커")
        category = c.selectbox("카테고리", CATEGORIES)
        d, e, f = st.columns(3)
        spec = d.text_input("규격", placeholder="M16 x 120")
        unit = e.selectbox("단위", UNITS)
        location = f.text_input("보관 위치", placeholder="H-01")
        g, h, i = st.columns(3)
        stock = g.number_input("초기 재고", min_value=0, value=10, step=1)
        safety = h.number_input("안전 재고", min_value=0, value=5, step=1)
        price = i.number_input("단가", min_value=0, value=10000, step=100)
        supplier = st.text_input("공급사", placeholder="공급사명")
        submitted = st.form_submit_button("자재 등록")
        if submitted:
            if not code or not name:
                st.error("자재 코드와 자재명은 필수입니다.")
            elif code in set(st.session_state.materials["code"]):
                st.error("이미 등록된 자재 코드입니다.")
            else:
                new_row = pd.DataFrame(
                    [[code, name, category, spec, unit, int(stock), int(safety), int(price), location, supplier, status_for_stock(int(stock), int(safety)), date.today().isoformat()]],
                    columns=st.session_state.materials.columns,
                )
                st.session_state.materials = pd.concat([st.session_state.materials, new_row], ignore_index=True)
                st.success("신규 자재가 등록되었습니다.")
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def add_transaction(tx_type: str, code: str, qty: int, owner: str, target: str, memo: str, tx_date: date) -> None:
    materials = st.session_state.materials.copy()
    idx = materials.index[materials["code"] == code][0]
    row = materials.loc[idx]
    if tx_type == "출고" and qty > int(row["stock"]):
        st.error("현재 재고보다 많은 수량은 출고할 수 없습니다.")
        return
    materials.loc[idx, "stock"] = int(row["stock"]) + qty if tx_type == "입고" else int(row["stock"]) - qty
    materials.loc[idx, "updated_at"] = date.today().isoformat()
    st.session_state.materials = materials
    refresh_material_statuses()

    tx_id = f"TRX-{9000 + len(st.session_state.transactions) + 1}"
    new_tx = pd.DataFrame(
        [[tx_id, tx_type, row["code"], row["name"], qty, tx_date, owner, target, memo]],
        columns=st.session_state.transactions.columns,
    )
    st.session_state.transactions = pd.concat([new_tx, st.session_state.transactions], ignore_index=True)
    st.success(f"{tx_type} 처리가 완료되었습니다.")
    st.rerun()


def render_inout() -> None:
    st.markdown('<div class="section-card"><div class="section-title"><h3>입고 / 출고 처리</h3><span>재고와 이력 자동 갱신</span></div>', unsafe_allow_html=True)
    inbound, outbound = st.tabs(["입고 처리", "출고 처리"])
    materials = st.session_state.materials
    options = [f"{r.code} · {r.name} · 현재고 {int(r.stock):,}{r.unit}" for r in materials.itertuples()]
    code_map = {f"{r.code} · {r.name} · 현재고 {int(r.stock):,}{r.unit}": r.code for r in materials.itertuples()}

    with inbound:
        with st.form("inbound_form"):
            selected = st.selectbox("입고 자재", options, key="inbound_selected")
            a, b, c = st.columns(3)
            qty = a.number_input("입고 수량", min_value=1, value=1, step=1)
            tx_date = b.date_input("입고일", value=date.today())
            owner = c.text_input("담당자", value="김도현")
            target = st.text_input("공급사/입고처", value=materials.loc[materials["code"] == code_map[selected], "supplier"].iloc[0])
            memo = st.text_area("메모", value="입고 처리")
            if st.form_submit_button("입고 확정"):
                add_transaction("입고", code_map[selected], int(qty), owner, target, memo, tx_date)

    with outbound:
        with st.form("outbound_form"):
            selected = st.selectbox("출고 자재", options, key="outbound_selected")
            selected_code = code_map[selected]
            current_stock = int(materials.loc[materials["code"] == selected_code, "stock"].iloc[0])
            a, b, c = st.columns(3)
            qty = a.number_input("출고 수량", min_value=1, value=1, step=1)
            tx_date = b.date_input("출고일", value=date.today())
            owner = c.text_input("담당자", value="이지윤")
            target = st.text_input("사용 현장/부서", value="1공장 생산라인")
            memo = st.text_area("메모", value="현장 출고")
            st.markdown(f'<p class="small-note">현재 선택 자재 재고: {current_stock:,}</p>', unsafe_allow_html=True)
            if st.form_submit_button("출고 확정"):
                add_transaction("출고", selected_code, int(qty), owner, target, memo, tx_date)
    st.markdown("</div>", unsafe_allow_html=True)


def render_orders() -> None:
    materials = st.session_state.materials
    orders = st.session_state.orders
    st.markdown('<div class="section-card"><div class="section-title"><h3>발주 요청 관리</h3><span>부족 자재 기반 요청 생성</span></div>', unsafe_allow_html=True)

    low = materials[materials["status"].isin(["부족", "주의"])].copy()
    st.caption("부족/주의 자재 추천")
    display_material_table(low if not low.empty else materials.head(0))

    with st.form("order_form", clear_on_submit=True):
        options = [f"{r.code} · {r.name} · {r.supplier}" for r in materials.itertuples()]
        code_map = {f"{r.code} · {r.name} · {r.supplier}": r.code for r in materials.itertuples()}
        selected = st.selectbox("발주 요청 자재", options)
        code = code_map[selected]
        row = materials[materials["code"] == code].iloc[0]
        a, b, c = st.columns(3)
        qty = a.number_input("요청 수량", min_value=1, value=max(int(row["safety_stock"] * 2 - row["stock"]), 1), step=1)
        due_date = b.date_input("희망 납기일", value=date.today() + timedelta(days=7))
        supplier = c.text_input("공급사", value=row["supplier"])
        memo = st.text_area("메모", value="안전 재고 보충 요청")
        if st.form_submit_button("발주 요청 생성"):
            request_id = f"PO-{2400 + len(orders) + 1}"
            new_order = pd.DataFrame(
                [[request_id, row["code"], row["name"], int(qty), supplier, date.today().isoformat(), due_date.isoformat(), "요청 대기", memo]],
                columns=orders.columns,
            )
            st.session_state.orders = pd.concat([new_order, orders], ignore_index=True)
            st.success("발주 요청이 생성되었습니다.")
            st.rerun()

    st.divider()
    filter_status = st.selectbox("발주 상태 필터", ["전체"] + ORDER_STATUSES)
    view = st.session_state.orders.copy()
    if filter_status != "전체":
        view = view[view["status"] == filter_status]
    st.dataframe(
        view.rename(
            columns={
                "request_id": "요청번호",
                "code": "자재코드",
                "name": "자재명",
                "qty": "요청수량",
                "supplier": "공급사",
                "request_date": "요청일",
                "due_date": "희망납기",
                "status": "상태",
                "memo": "메모",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    if not st.session_state.orders.empty:
        a, b = st.columns([1.5, 1])
        selected_id = a.selectbox("상태 변경 요청", st.session_state.orders["request_id"].tolist())
        next_status = b.selectbox("변경 상태", ORDER_STATUSES)
        if st.button("상태 변경 적용"):
            idx = st.session_state.orders.index[st.session_state.orders["request_id"] == selected_id][0]
            st.session_state.orders.loc[idx, "status"] = next_status
            st.success("발주 상태가 변경되었습니다.")
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def render_history() -> None:
    st.markdown('<div class="section-card"><div class="section-title"><h3>입출고 이력 조회</h3><span>필터와 CSV 다운로드</span></div>', unsafe_allow_html=True)
    tx = st.session_state.transactions.copy()
    tx["date"] = pd.to_datetime(tx["date"]).dt.date
    a, b, c, d = st.columns([1, 1.2, 1, 1])
    tx_type = a.selectbox("유형", ["전체", "입고", "출고"])
    keyword = b.text_input("검색", placeholder="자재명 또는 코드")
    start = c.date_input("시작일", value=min(tx["date"]) if not tx.empty else date.today())
    end = d.date_input("종료일", value=max(tx["date"]) if not tx.empty else date.today())

    if tx_type != "전체":
        tx = tx[tx["type"] == tx_type]
    if keyword:
        tx = tx[tx["name"].str.contains(keyword, case=False, na=False) | tx["code"].str.contains(keyword, case=False, na=False)]
    tx = tx[(tx["date"] >= start) & (tx["date"] <= end)]
    view = tx.rename(columns={"id": "거래ID", "type": "유형", "code": "자재코드", "name": "자재명", "qty": "수량", "date": "처리일", "owner": "담당자", "target": "대상", "memo": "메모"})
    st.dataframe(view, use_container_width=True, hide_index=True)
    st.download_button(
        "이력 CSV 다운로드",
        tx.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"transactions_{date.today().isoformat()}.csv",
        mime="text/csv",
    )
    st.markdown("</div>", unsafe_allow_html=True)


def render_settings() -> None:
    st.markdown('<div class="section-card"><div class="section-title"><h3>설정 / 데이터</h3><span>데모 앱 상태 관리</span></div>', unsafe_allow_html=True)
    st.markdown(
        """
        <p class="small-note">
        이 버전은 Streamlit Cloud 데모용입니다. 데이터베이스에 연결하지 않고 샘플 데이터와 세션 상태로 동작합니다.
        브라우저 세션이 종료되거나 앱이 재시작되면 데이터가 초기화될 수 있습니다.
        </p>
        """,
        unsafe_allow_html=True,
    )
    a, b, c = st.columns(3)
    a.download_button("자재 데이터 다운로드", st.session_state.materials.to_csv(index=False).encode("utf-8-sig"), "materials.csv", "text/csv")
    b.download_button("입출고 이력 다운로드", st.session_state.transactions.to_csv(index=False).encode("utf-8-sig"), "transactions.csv", "text/csv")
    c.download_button("발주 요청 다운로드", st.session_state.orders.to_csv(index=False).encode("utf-8-sig"), "purchase_requests.csv", "text/csv")
    if st.button("샘플 데이터 초기화"):
        for key in ["materials", "transactions", "orders"]:
            if key in st.session_state:
                del st.session_state[key]
        initialize_state()
        st.success("샘플 데이터가 초기화되었습니다.")
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def render_sidebar() -> str:
    st.sidebar.markdown(
        """
        <div style="padding: 18px 4px 14px;">
            <div style="font-size: 13px; color: #7dd3fc; font-weight: 800;">AX LAST</div>
            <div style="font-size: 26px; color: #f8fbff; font-weight: 900; line-height: 1.1;">Material<br>Control</div>
            <div style="margin-top: 10px; color: #91a4bd; font-size: 13px; line-height: 1.55;">Streamlit Cloud용 자재관리 데모 시스템</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    return st.sidebar.radio(
        "메뉴",
        ["대시보드", "자재 현황", "입고/출고", "발주 요청", "이력 조회", "설정/데이터"],
        label_visibility="collapsed",
    )


def main() -> None:
    inject_css()
    initialize_state()
    refresh_material_statuses()
    selected = render_sidebar()
    render_hero()

    if selected == "대시보드":
        render_dashboard()
    elif selected == "자재 현황":
        render_materials()
    elif selected == "입고/출고":
        render_inout()
    elif selected == "발주 요청":
        render_orders()
    elif selected == "이력 조회":
        render_history()
    else:
        render_settings()


if __name__ == "__main__":
    main()




