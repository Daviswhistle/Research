# Research

개인 연구 프로젝트와 실험적 분석 도구를 모아두는 저장소입니다.

## 공통 Research Candidate Pipeline (초안)

서로 다른 탐색기를 하나의 거대한 점수식으로 합치지 않고 공통 실행 구조 위에 올리기 위한 실험적 골격입니다.

```text
candidate sources
    ↓
hydration
    ↓
hard filters
    ↓
multi-axis scoring
    ↓
selection / diversity reranking
    ↓
research queue
```

현재는 기존 `transformation_scanner`를 adapter로 연결할 수 있으며, Top-K와 dependency-free MMR형 diversity selector를 제공합니다. Carvana형 distressed-equity 탐색 로직은 별도 작업과 충돌하지 않도록 구현하지 않고 후속 이슈에서 추적합니다.

자세한 설계와 의도적으로 제외한 범위는 [`docs/RESEARCH_PIPELINE.md`](docs/RESEARCH_PIPELINE.md)를 참고하세요.

## Opportunity Scanner

특정 수익모델을 먼저 고르지 않고, 실제 돈이 흐르는 메커니즘을 독립 증거·검증비용·피드백 속도·자동화 적합도·위험 축으로 분리해 비교하는 실험 탐색기입니다.

첫 seed는 B2B order-intake/exception handling, automation reliability, prediction-market market making, authorized bug bounty, creator-fee token issuance를 같은 파이프라인에서 비교합니다. 하나의 임의 합산점수 대신 Pareto layer로 다음 실험을 고릅니다.

실행 예:

    uv run --locked --extra test python -m opportunity_scanner --input examples/opportunities_2026-09-21.jsonl --limit 3

설계와 첫 스캔 근거는 docs/OPPORTUNITY_SCANNER.md를 참고하세요.

## DART 변신기업 탐색기

가격이 오른 종목을 뒤쫓는 대신, **공시 전후로 상장사의 경제적 성격이 달라지는 순간**을 조기에 찾는 연구 도구입니다.

대표적으로 다음 사건을 추적합니다.

- 경영권 인수, 영업양수, 합병·분할·주식교환
- 사업목적 추가, 신규사업 진출, 대규모 시설투자
- CB·BW·유상증자·차입 등 변신 거래의 자금조달
- 인수 이후 공급계약·공동개발·수주 등 실행 증거
- 최대주주·대표이사 변경과 사업 매각

기회와 위험을 한 점수로 상쇄하지 않습니다.

- `attention_score`: 회사가 실제로 얼마나 크게 변하는가
- `financing_risk_score`: 희석·차입·거버넌스 위험이 얼마나 큰가

### 설치

Python 3.11.9와 uv 0.12.2를 사용합니다. 저장소 루트에서 잠금 파일 기준으로 개발 의존성을 설치합니다.

```bash
uv sync --locked --extra test
```

### 실행

```bash
export DART_API_KEY="OpenDART_인증키"

uv run --locked --extra test python -m transformation_scanner \
  --start 20251201 \
  --end 20251231 \
  --include-documents
```

또는 설치된 명령을 사용합니다.

```bash
uv run --locked --extra test transformation-scanner --start 20251201 --end 20251231
```

기본 산출물은 다음 위치에 저장됩니다.

```text
output/transformation_scanner/
├── state.sqlite3
├── <run_id>_candidates.jsonl
└── <run_id>_report.md
```

과거 기간을 상태 저장 없이 다시 평가하려면 다음 옵션을 사용합니다.

```bash
uv run --locked --extra test python -m transformation_scanner \
  --start 20251201 \
  --end 20251231 \
  --include-documents \
  --no-state \
  --no-persist
```

자세한 설계, 점수 해석과 한계는 [`docs/TRANSFORMATION_SCANNER.md`](docs/TRANSFORMATION_SCANNER.md)를 참고하세요.

### 테스트

```bash
uv run --locked --extra test python -m compileall -q transformation_scanner opportunity_scanner research_pipeline
uv run --locked --extra test python -m pytest
```

> 이 탐색기의 점수는 매수 신호가 아닙니다. 사람이 당일 원문과 자본구조를 먼저 읽어야 할 후보를 정렬하는 연구 우선순위입니다.

## DeepSeek V4.1 SSD 전문가 캐시 연구

DeepSeek V4.1의 분리된 safetensors 전문가 가중치를 SSD에서 선택적으로 읽어
정해진 RAM 캐시 한도 내에서 LRU로 관리하는 독립 I/O 실험입니다.

**실제 모델 추론은 지원하지 않습니다.** 합성 체크포인트·라우팅 기록으로
바이트 정확성, 캐시 적중률, 파일 읽기량, 축출을 검증합니다.
실제 추론 속도나 8GB RAM 구동 가능성을 입증한 것은 아닙니다.

실행 방법 및 향후 검증 단계: [DeepSeek offload 연구](docs/DEEPSEEK_OFFLOAD.md)
