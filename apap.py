import streamlit as st
import yfinance as yf

# 페이지 설정
st.set_page_config(page_title="주식 적정 주가 계산기", page_icon="📈")

st.title("📈 주식 적정 주가 계산기")

# 1. 티커 입력
ticker = st.text_input("종목 티커를 입력하세요 (예: NVDA)", "NVDA").upper()

if st.button("데이터 불러오기"):
    try:
        with st.spinner('데이터를 불러오는 중...'):
            stock = yf.Ticker(ticker)
            info = stock.info
            
            # 데이터 추출
            price = info.get('currentPrice', 0)
            eps = info.get('forwardEps', 0)
            
            if eps == 0 or eps is None:
                st.warning("EPS 데이터를 불러올 수 없습니다. 다른 종목을 시도하세요.")
            else:
                st.write(f"현재 주가: **${price}** | 예상 EPS: **${eps}**")
                
                # 2. UI 슬라이더로 변수 조정
                st.subheader("투자 가정 설정")
                growth = st.slider("연간 성장률 (%)", 0, 100, 30) / 100
                target_per = st.slider("목표 PER", 5, 100, 30)
                wacc = st.slider("할인율 (%)", 1, 20, 10) / 100
                
                # 3. 계산 로직
                future_eps = eps * (1 + growth)
                rel_val = future_eps * target_per
                # DCF 기반 적정가 (간단한 영구 성장 모델)
                dcf_val = (eps * (1 + growth)) / (wacc - 0.03) 
                
                # 4. 결과 출력
                col1, col2 = st.columns(2)
                col1.metric("PER 방식 적정가", f"${rel_val:.2f}")
                col2.metric("DCF 방식 적정가", f"${dcf_val:.2f}")
                
                st.info("※ 본 계산기는 참조용입니다. 투자 결정은 본인의 판단하에 신중히 하세요.")
                
    except Exception as e:
        st.error("데이터를 가져오는 중 오류가 발생했습니다. 티커명을 확인해주세요.")
