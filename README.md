# AX Material Control - 자재관리시스템

Streamlit Community Cloud 배포를 목표로 만든 자재관리시스템 데모 앱입니다. 데이터베이스 연결 없이 샘플 데이터와 Streamlit 세션 상태만으로 자재 현황, 입고/출고, 발주 요청, 이력 조회가 동작합니다.

## 핵심 기능

- 프리미엄 SaaS 스타일 대시보드
- 전체 자재 KPI, 재고 금액, 부족 자재, 발주 대기 현황
- 자재 검색, 카테고리 필터, 상태 필터
- 신규 자재 등록
- 입고 처리와 재고 자동 증가
- 출고 처리와 재고 자동 감소
- 현재고 초과 출고 방지
- 부족/주의 자재 기반 발주 요청 생성
- 발주 상태 변경
- 입출고 이력 조회
- CSV 다운로드
- DB 없이 Streamlit Cloud에서 바로 실행 가능한 구조

## 프로젝트 구조

```text
AX_Last/
  app.py
  requirements.txt
  PRD.md
  DEVELOPMENT_PLAN.md
  README.md
```

## 로컬 실행

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Community Cloud 배포

1. 이 폴더의 파일을 GitHub 레포지토리에 업로드합니다.
2. Streamlit Community Cloud에 접속합니다.
3. GitHub 계정을 연결합니다.
4. 배포할 레포지토리와 브랜치를 선택합니다.
5. Main file path를 `app.py`로 입력합니다.
6. Deploy를 실행합니다.

## 데이터 저장 방식

이 앱은 초기 데모 버전이므로 데이터베이스를 사용하지 않습니다.

- 앱 실행 시 샘플 자재 데이터가 자동 생성됩니다.
- 입고, 출고, 신규 등록, 발주 요청은 `st.session_state`에 저장됩니다.
- 브라우저 세션 종료 또는 앱 재시작 시 변경 데이터는 초기화될 수 있습니다.
- 필요한 데이터는 CSV로 다운로드할 수 있습니다.

## 디자인 방향

디자인은 이 프로젝트의 최우선 요구사항입니다. 기본 Streamlit 화면처럼 보이지 않도록 커스텀 CSS, 다크 프리미엄 배경, KPI 카드, 상태 배지, Plotly 차트, 정돈된 테이블 스타일을 적용했습니다.

## 추후 확장 후보

- SQLite, Supabase, PostgreSQL 연결
- 로그인과 권한 관리
- 발주서 PDF 생성
- 바코드/QR 스캔
- 엑셀 업로드
- 현장별 사용량 분석
- 이메일 또는 메신저 알림

