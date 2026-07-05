import streamlit as st
import yfinance as yf

# 페이지 설정
st.set_page_config(page_title="주식 적정 주가 계산기", page_icon="📈")
st.title("📈 주식 적정 주가 계산기")

# 세션 상태 초기화
if 'stock_info' not in st.session_state:
    st.session_state.stock_info = None

# 1. 티커 입력
ticker = st.text_input("종목 티커를 입력하세요 (예: NVDA, TSLA)", "NVDA").upper()

if st.button("데이터 불러오기"):
    with st.spinner('데이터를 불러오는 중...'):
        stock = yf.Ticker(ticker)
        st.session_state.stock_info = stock.info

# 데이터가 저장되어 있을 때 출력
if st.session_state.stock_info:
    info = st.session_state.stock_info
    price = info.get('currentPrice', 0)
    eps = info.get('forwardEps', 0)
    market_cap = info.get('marketCap', 0)
    
    if eps is None or eps == 0:
        st.warning("EPS 데이터를 불러올 수 없습니다.")
    else:
        # 정보 표시
        st.write(f"현재 주가: **${price:,.2f}** | 예상 EPS: **${eps:.2f}**")
        st.write(f"시가총액: **${market_cap:,.0f}**")
        
        st.divider()
        
        # 2. 슬라이더 설정 (테슬라 등 고PER 기업을 위해 최대 500으로 설정)
        st.subheader("투자 가정 설정")
        growth = st.slider("연간 성장률 (%)", 0, 100, 30) / 100
        target_per = st.slider("목표 PER", 5, 500, 50)
        wacc = st.slider("할인율 (%)", 1, 20, 10) / 100
        
        # 3. 계산 로직
        rel_val = (eps * (1 + growth)) * target_per
        dcf_val = (eps * (1 + growth)) / (wacc - 0.03) 
        
        # 4. 결과 출력
        col1, col2 = st.columns(2)
        col1.metric("PER 방식 적정가", f"${rel_val:.2f}")
        col2.metric("DCF 방식 적정가", f"${dcf_val:.2f}")
        
        # 5. 저평가/고평가 판단
        st.divider()
        gap = ((rel_val / price) - 1) * 100
        if gap > 0:
            st.success(f"현재 주가는 PER 방식 적정가 대비 **{gap:.1f}% 저평가** 구간입니다.")
        else:
            st.error(f"현재 주가는 PER 방식 적정가 대비 **{abs(gap):.1f}% 고평가** 구간입니다.")
        
        st.info("※ 본 계산기는 참조용입니다. 투자 결정은 본인의 판단하에 신중히 하세요.")
