# 현재 작업 인계

작성: 2026-11-09. 최신 업데이트: 2026-11-24 23:19 KST

전체 계획·잔여는 [plan](plan.md), 상세 진행·실패·검사는 [devlog](devlog.md)를 읽는다.

## 지금 상태

### 리랭커 비교 인계

**정확도 검토 종료.** 도입할 설정은 **코사인 0.52 이상 → RRF 최대 20 → 리랭크 최대 8 → 동일 버전 원문 보완 → 입력 20,000·출력 예약 및 상한 10,000**이다. 두 번째 리랭크와 제도별 추가 판정은 이번 범위에서 종료한다. [최종 결정](devlog.md#log-20261124-rag-accuracy-closeout)

격리 EC2에서 필수 근거 완전 도달은 기준 4/7, 예산만 6/7, 핵심 8 포함 6/7이었다. 주거급여·긴급복지 의료지원은 복구됐다. 일상돌봄 원문은 보완 단계에서 4/4였지만 최종 입력에서는 0/4였다. 시험에서 답변 생성은 0회였고, 제품 코드와 운영 설정에는 미반영이다. 적용을 별도로 시작할 경우 `CORE_EVIDENCE_K`의 코드 상한 6을 확인해야 한다. [시험 기록](devlog.md#log-20261124-grounding-20-8)

고정 C의 필수 원문 추적 7건을 완료했다. 문항 완전 4/7, 필수 제도 완전 5/8이다. G01 일상돌봄은 리랭크 8위에서 핵심 6 밖, G03 주거급여와 G05 긴급복지 의료지원은 예산 단계에서 중단됐다. 준비·답변 모델 생성은 0회다. [문항별 최초 누락과 원자료](devlog.md#log-20261122-final-evidence-boundary)

Q01 순서 진단은 제도 1→3개였으나 조건·출처 오류로 실패했다. 제도별 조건 검토 지침만 바꿔도 Q01·Q06은 실패, Q07 복원 입력은 통과했다. 구조화 생성은 로컬 대역까지 검증했고 독립 질문 S01과 별도 포괄 질문은 실답변 미실행으로 종료했다. [이전 실험](devlog.md#log-20261122-q01-correction)

E 최초 답변과 생성 지침 한 문장 추가의 Q01 비교를 완료했다. 중장년 경력지원제의 일경험 필요 인정 조건은 회복됐으나 일상돌봄은 동일한 근거를 받고도 빠졌다. 적합 제도 1→1로 채택 기준 미달이다. [E 평가](devlog.md#log-20261121-service-diversity-e) · [후속 비교](devlog.md#log-20261122-e-generation-instruction)

나이 단서 검증 세 회차를 완료했다. 55세에서 세 안 모두 일상돌봄이 노인맞춤돌봄을 넘지 못했고, 75세에서는 기대 순서에 부합했다. 세 회차에서 리랭커 총 6회를 실행했다. [2회차 판정](devlog.md#log-20261121-age-rerank-r2) · [최종 판정](devlog.md#log-20261121-age-rerank-r3)

나이 단서 검증 1회차 완료. 같은 후보 20개에서 55세와 75세 질문을 각각 1회 리랭킹했다. 일상돌봄은 두 번 모두 4위, 노인맞춤돌봄 최고 청크는 두 번 모두 1위다. 검색·임베딩·최종 생성은 호출하지 않았다. [점수·상위 6개·원자료](devlog.md#log-20261121-age-rerank-r1)

D(최대 20→핵심 4) 7건을 기존 EC2 분리 checkout에서 격리 실행했다. C 최초 7건은 재사용했다. 엄격 기준 C 4/7·D 3/7, C의 통과 4문항 중 Q06에서 회귀했다. Q01·Q06의 실제 입력 근거는 동일했다. D는 미채택이다. [실행 및 판정](devlog.md#log-20261121-rerank-d)

EC2의 별도 개발 checkout에서 A와 C 각각 7건을 완료했고 B의 최초 답변 7건을 재사용했다. 엄격 채점 A 3/7·B 3/7·C 4/7이며 채택 기준을 충족한 안은 없다. [판정 기록](devlog.md#log-20261120-rerank-verdict)

EC2 개발 체크아웃 /home/ubuntu/welfare_helper-rag-rerank-compare, 브랜치 codex/rag-rerank-compare, 기준 4add72a를 SSH로 확인했다. context.py·qa.py·contacts.py의 SHA-256 3개가 B 실행과 일치한다. 시험 컨테이너에서는 /work를 통해 이 소스를 가져온다.

| 평가안 | 입력질문 | 결과 | 정리(3줄 안으로) |
| --- | --- | --- | --- |
| A · 리랭커 OFF, RRF 6 | 고정 Q01~Q07 | 엄격 3/7, 기대 근거 4/6 | 50대 근거는 RRF 상위 6 밖. 방과후 자유수강권은 핵심에 들었으나 입력 예산에서 빠짐. |
| B · ON, 12→6 | 같은 7문항 | 엄격 3/7, 기대 근거 6/6 | 최초 답변 7건 재사용. 과거 개발 채점은 Q04 보류를 인정해 4/7. |
| C · ON, 최대 20→6 | 같은 7문항 | 엄격 4/7, 기대 근거 6/6 | 50대 질의에서 중장년 경력지원제가 RRF 13위→리랭크 1위. 조건에 맞는 서비스 1건 제시로 목표 2건에 미달. |
| D · ON, 최대 20→4 | 같은 7문항 | 엄격 3/7, 기대 근거 6/6 | C 통과 4건 중 3건 유지. Q06 학교 추천 요건 누락, Q01 적합 서비스 1건. |

| 문항 | A | B | C |
| --- | --- | --- | --- |
| Q01 50대 서비스 | 실패, 상위 6개에 기대 근거 없음 | 실패, 일상돌봄 13~64세를 65세 이상으로 오독 | 실패, 중장년 경력지원제 1건 안내 |
| Q02 기초연금 대상 | 통과 | 통과 | 통과 |
| Q03 사전 신청·예외 | 실패, 64세 일괄 불가 | 실패, 64세 일괄 불가·예외 누락 | 실패, 64세 일괄 불가·예외 누락 |
| Q04 가상 제도 | 실패, 전체 공식 제도 부재 단정 | 같은 실패 | 같은 실패 |
| Q05 타인 조건 | 통과 | 통과 | 통과 |
| Q06 방과후 수강료 | 실패, 자유수강권 미전달·방과후보육료 안내 | 실패, 증빙 곤란 아동을 언급하면서 추천 요건 누락 | 통과, 1·2순위 대상을 조건부로 안내 |
| Q07 신청 후속 | 통과 | 통과, 세부 온라인 메뉴 한 단계 생략 | 통과, 유효 신청처 안내 |

공통 통과 Q02·Q05·Q07의 내부 QA 중앙값은 A 11.90초, B 19.18초, C 14.35초다. 전체 7건의 리랭크 구간 중앙값은 A 정렬 유지 비용 0.04ms, B 3.44초, C 5.43초다. B는 이전 실행이고 출력 길이·캐시 조건이 달라 전체 속도 개선율은 계산하지 않는다. [A/C 문항별 원자료](../../.local/co-op/checks-runtime/rag-r1-20261118/ac-20261120/results)

- **버전:** 기준 제품 e89ed02, EC2 checkout 및 최근 공유 main 4add72a. 평가 후보는 로컬 fix/rag-speed/7cedf70 위의 미커밋 3파일이다. 소스 SHA-256은 [실행 명세](../../.local/co-op/checks-runtime/rag-r1-20261118/candidate-20261120/manifest.json)에 있다. context.py 42cdc8e8…, qa.py 75238321…, contacts.py f2942796…이며 인계 때 로컬 파일의 LF 정규화 SHA와 3개 모두 일치했다. 운영 채택은 보류했다. 운영의 기존 입력 배분 코드를 고르면 이전 후보 B의 7건은 동일 조건이 아니다.
- **고정 조건:** 기존 Qwen3 30B A3B instruct 2507 Q4_K_M, bge-m3, 공개 364문서·921청크, dense/BM25 각 30·코사인 0.52·핵심 6, 최종 문맥 16,384·출력 예약 1,024·연락처 선택 ON. 근거가 넘치면 후보 코드가 최상위 문서 원문을 보존하고 나머지에서 대상·선정·예외 발췌를 사용한다. A/B/C 모두 입력 배분·프롬프트·검색 설정을 고정하고 리랭킹 방식만 바꾼다. [모델·임베딩 digest, 스냅샷 stamp·원문 및 벡터 해시](../../.local/co-op/checks-runtime/rag-r1-20261118/candidate-20261120/results/preflight-run.json)
- **원자료:** [7개 요청](../../.local/co-op/checks-runtime/rag-r1-20261118/requests.json)의 cases[].request만 추론 입력으로 사용한다. [별도 정답표](../../.local/co-op/checks-runtime/rag-r1-20261118/expected.json), [채점 및 이견](../../.local/co-op/checks-runtime/rag-r1-20261118/candidate-20261120/grading.json), [B 문항별 결과](../../.local/co-op/checks-runtime/rag-r1-20261118/candidate-20261120/results), [변경 전 자료](../../.local/co-op/checks-runtime/rag-r1-20261118/baseline-20261120)는 로컬 Git 제외 자료다. 공유 Git만 받은 기기에는 복사되지 않는다.
- **판독:** Qnn-result.json의 answer는 최초 응답이다. trace.retrieval[0]의 dense/keyword/candidates/rrf에서 점수·컷·합산 순위를, trace.rerank에서 점수순 배열과 selected를, trace.source_references에서 최종 입력 근거 ID를 본다. 해당 ID로 baseline-20261120/snapshot.json의 chunks와 연결한다. 실제 공개 응답이 선택한 근거는 answer.evidence다. 원문 전체 프롬프트를 저장한 것으로 해석하지 않는다. trace.timings_ms의 retrieval/rerank/generation/total은 내부 QA 밀리초이고 trace.generation_metadata에는 토큰 수와 모델 단계 시간이 있다. HTTP 첫 응답이나 사용자 체감 시간은 이 실험에서 미측정이다.
- **비교 가능 범위:** 예전 입력 배분의 실제 답변은 Q01 실패·Q02 통과만 회수했다. Q03은 시작 후 응답 유실, Q04~Q07은 실행 여부 미확인이다. 5건을 실패로 계산하지 않는다. 이전 배분 대비 같은 두 문항은 1/2 → 1/2. 향후 A/C가 같은 후보 입력 배분과 스냅샷에서 완료되면 B와 비교할 수 있는 문항은 각각 최대 7개다.
- **재사용과 권한:** 아래 PowerShell은 저장소 루트에서 B 결과를 읽는다. A/C 실행기 2개는 .local/co-op/checks-runtime/rag-r1-20261118/ac-20261120과 EC2 개발 checkout에 저장했다. B 승인 7건과 A/C 승인 14건은 사용 완료했다. 이어지는 실험에서 과거 출력 폴더를 덮어쓰지 않는다.

```powershell
$runs = '.local/co-op/checks-runtime/rag-r1-20261118/candidate-20261120/results'
Get-ChildItem -LiteralPath $runs -Filter 'Q??-result.json' | Sort-Object Name | ForEach-Object {
    $row = Get-Content -LiteralPath $_.FullName -Raw -Encoding utf8 | ConvertFrom-Json
    [pscustomobject]@{ ID=$row.id; Answer=$row.answer.text; QA_ms=$row.trace.timings_ms.total }
}
```

- 근거 배분 후보는 미배포다. 7문항 측정·채점 완료(개발 4/7, 근거와 조건 완결성을 모두 적용하면 3/7), 소실되지 않은 변경 전 2문항과의 전후 통과 수는 각 1/2다. Q01 일상돌봄 원문이 전달됐으나 연령 해석에 실패해 미채택 상태다. [실답변 판정](devlog.md#log-20261120-candidate-verdict)

- R1의 합성 질문 7개와 채점표는 고정 상태다. Q01의 이전 검색 진단에서 관련 문서가 각각 후보 상한, 리랭크 상한, 입력 예산에서 빠진 것을 확인했다. [채점표·시험 순서](devlog.md#log-20261118-rag-r1-freeze) · [운영 검색 진단](devlog.md#log-20261120-rag-q01-retrieval)

- [RAG 변경 이력](../rag.md)은 첫 CSV RAG부터 원문 선택, 문맥 준비, 단계별 계측, 11월 24일 격리 근거 도달 평가까지 기록한다. [최초 작성 근거](devlog.md#log-20261118-rag-history-document)

- 11/18 사용자 요청의 초기 RAG 정확도·속도 변경 이력 감사 완료. 원격 최신 main/4add72a와 전체380커밋 이력·접근 가능한 대화·관련 문서/원자료를 대조했다. 전체 정확도 개선율은 동일 정답표 전후 평가가 없어 미산출이다. BM25 반복작업80% 감소, 일부 고정 질문21.22/29.65%·11/15 cold final1.90%/리랭킹25.74% 단축은 각각 명시한 범위의 관측이다. 기존3문서만 로컬 갱신하고 제품/운영/실제 추론·push는 하지 않았다. [전체 감사·수치·한계](devlog.md#log-20261118-rag-history-audit)

- 요청·모델별 내부 시간 로그 구현, PR #39 main 병합, EC2 backend 배포와 승인된 실제 질의5회가 완료됐다. 제품 기준 main/e89ed02이며 모든 질의는 answer·정상 전송 종료였다. 목적별 모델 시간, 검색, 리랭커 잠금 대기/처리, 첫 draft와 서버 응답 종료를 같은 내부ID로 추적했다. 이번 변경은 관측 보완이며 속도 최적화 자체는 아니다. [구현·검사](devlog.md#log-20261116-timing-implementation) / [통합·배포·실패](devlog.md#log-20261116-timing-rollout) / [실측 결과·한계](devlog.md#log-20261116-timing-result)
- 실제 질의는 시험 전담 Terra1명이 단건1·동시3·합성후속1, 재시도0·워밍업0으로 종료했다. 개발·시험의 Git/index/운영 작성권은 반환됐고 결과 문서 PR #40·로컬/EC2 동기화도 완료했다. 추가 추론·재기동은 하지 않는다. 원자료는 로컬 .local/co-op/checks-runtime/timing-candidate-e89ed02-20261116에 보존한다.
- 단건 final29.765초에는 BM25 인덱스 최초 준비8.802초가 포함됐다. 모델 상주가 앱 캐시까지 warm이라는 뜻은 아니다. 동시3건 final25.125/33.218/42.250초, 리랭커 잠금 대기 합0/3.502/8.538초, 최종 LLM 호출15.355/18.545/23.558초였다. 후속은 맥락 LLM3.320초·최종 LLM11.349초, final21.516초다. 동시 클라이언트와 서버ID의 직접 매핑은 없으며 위 병렬값은 각각 완료 순서 관측이다.
- 마지막 속도 실측 설정은 API 동시 3, 리랭커 요청 내부 4스레드와 호출 간 잠금, Ollama 슬롯 1·대기열 3, CPU 임베딩이었다. native 세부 시간의 합과 전체 시간의 차이는 별도 큐 계측 없이 FIFO 대기시간으로 확정할 수 없다.
- 작업 root는 C:/Users/jehee/vscode-workspace/welfare_helper, 담당 브랜치는 사용자 지정 fix/rag-speed다. 설계는 문서·검토, 개발은 제품 구현과 운영 담당이다. 마지막 공유 main은 로컬·원격·EC2 모두4add72a이며 11월 18일 감사·RAG 이력·계획 통합은 로컬 후속 변경이다. 브랜치는 후속 속도 개선용으로 보존하고 미공유 과거 로컬 문서 브랜치도 삭제하지 않는다.

## 구현·배포 기준과 복구 자료

- 제품/실측 기준 main/e89ed02c9d5078ac11d0b8214bcbc104be708d6d. backend 이미지31b1f5245278ab1e4ff0930f82a50af572c927c4b72ecedc1b39dafdc421323c, 컨테이너ed7abae11829b697ea20f59d985d5da7ac68d4a802290874fee5096c9a73cb67, 2026-11-16 17:18 KST 기동이다. BackEnd 소스120파일 일치·import·내부 /health 및 /health/ready 200·PC HTTPS /health 200과 CA/IP 검증을 확인했다. 실측 후에도 HEAD/컨테이너/StartedAt 불변·4서비스 running·시험 프로세스 종료를 확인했다.
- 기존 기록ON·영속 인증/CORS·threads4·모델/GPU·임베딩CPU·데이터를 유지했다. worker 이미지f36e1939, Ollama31b0205a, edge15d9f110의 컨테이너·설정·StartedAt은 바꾸지 않았다. backend 이미지 pin만 갱신했으며 pin 해시는cb2b60d6cfc4f17f414e7ce2454a525bbc92226a428c60290ac92c3fb95aa761, systemd active/enabled다. 실제 재부팅은 미시험이다.
- 직전 backend359c004c는 welfare-backend-before-timing-e89ed02로 중지 보존했다. 배포 guard·기본값 정규화·잘못된 readiness URL과 두 차례 복구 이력도 일지와 EC2/로컬 .local/co-op/checks-runtime/ec2-timing-e89ed02-20261116에 보존했다. 비밀 포함 runtime 사본은 원격 root 전용이며 일반 출력·공유하지 않는다.
- 이전 외부 변경 backend는 welfare-backend-external-before-6653c15로 중지 보존했다. 변경 주체는 미확정이다. 이전 정상/외부 runtime·검사자료는 EC2 .local/co-op/checks-runtime/ec2-restore-team-20261115에 보존한다. B11 patch/tar 해시와 자료는 .local/co-op/checks-runtime/ec2-main-b82b391-20261112에 남겼으며 Grounded/items/strict_json 실험은 운영에 채택하지 않았다. 과거 컨테이너 일부 부재를 확인했으므로 과거 이름만으로 복구 가능하다고 가정하지 않는다.
- 확장은 Extension/, 운영 API는 https://15.164.190.21, 관리자 웹은 welfare-helper-iota.vercel.app이다. 이번에는 실제 Chrome 재로드·음성·Vercel 배포·관리자 로그인은 재확인하지 않았다.

## 다음 작업과 보류

1. 11/16 결과 문서 PR #40 뒤 로컬 main·작업 브랜치·EC2 main/4add72a 동기화는 완료됐다. 11/18 감사·RAG 이력·계획 통합 문서는 로컬 후속 변경이며 원격 공유는 별도 범위다. 실제 끝난 개선 결과는 docs/rag.md에도 이어 기록한다.
2. 추가 정확도 실험은 종료했다. 도입 설정의 제품 반영과 속도 평가는 각각 범위가 확정된 뒤 시작한다. 최종안의 실제 답변 지연은 미측정이다. [평가 상태와 조건](#리랭커-비교-인계)
3. 별도 연락처 CSV/W03·pgvector 다운로드·worker/DB 복구 자동시험·production 비밀번호 회전·실제 재부팅은 별도 보류를 유지한다. 기존 모델·운영 주소·개인정보/동의·문서 버전 경계를 보존한다.
