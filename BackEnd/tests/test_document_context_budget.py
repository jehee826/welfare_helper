"""입력 배분이 뒤쪽 후보를 보존하고 완전한 조건·예외와 원문 참조를 유지하는지 확인한다."""

import json
from dataclasses import replace
from types import SimpleNamespace

import pytest

from BackEnd.documents.context import answer_prompt, condition_sources, fit_answer
from BackEnd.documents.qa import answer_document
from BackEnd.tests.test_document_qa import components


CONTEXT = {'search_intent': '지원 서비스', 'needs_clarification': False}
LLM = SimpleNamespace(input_cost=lambda system, prompt: len((system + prompt).encode()))


def source(name, *, extra=0):
    text = (f'# {name}\n- 지원대상: 지원이 필요한 사람.\n'
            '- 선정조건: 첫째와 둘째 요건을 모두 충족.\n'
            f'- 지원내용: {"추가 상세 내용. " * extra}\n'
            '- 유의사항·예외: 다만 별도 심사를 통과하면 둘째 요건의 예외.\n')
    return {'id': name, 'reference_id': name, 'name': name, 'document_id': name, 'version': 'v1',
            'source_url': 'https://example.go.kr/source', 'basis_year': '2026',
            'heading': f'# {name}', 'pages': [2], 'text': text,
            '_parent_id': name, '_parent_text': text, '_start': 0, '_end': len(text)}


def test_condition_excerpt_keeps_whole_alternatives_and_exceptions_across_overlapping_chunks():
    original = source('합성 지원', extra=30)
    split = original['text'].index('둘째 요건의 예외')
    first = {**original, 'text': original['text'][:split], '_end': split}
    second = {**original, 'id': 'second', 'reference_id': 'C2',
              'text': original['text'][split-8:], '_parent_text': '', '_start': split-8}
    excerpts = condition_sources([first, second])
    combined = '\n'.join(document['text'] for document in excerpts)
    assert '첫째와 둘째 요건을 모두 충족.' in combined
    assert '다만 별도 심사를 통과하면' in combined and '둘째 요건의 예외.' in combined
    assert '추가 상세 내용' not in combined
    for excerpt, chunk in zip(excerpts, [first, second]):
        assert all(part in chunk['text'] for part in excerpt['text'].splitlines())
        assert {key: excerpt[key] for key in ('id','reference_id','version','source_url','pages')} == {
            key: chunk[key] for key in ('id','reference_id','version','source_url','pages')}


@pytest.mark.parametrize('change', ['missing_exception', 'unknown_field', 'uncovered_span', 'wrong_span'])
def test_unrecognized_or_incomplete_condition_source_stays_whole(change):
    document = source('합성 지원', extra=10)
    if change == 'missing_exception':
        document['text'] = document['text'].split('- 유의사항·예외:')[0]
    elif change == 'unknown_field':
        document['text'] += '- 추가 제한: 이 조건도 반드시 확인.\n'
    elif change == 'uncovered_span':
        document['_start'] = 5
    elif change == 'wrong_span':
        document['_parent_text'] = document['_parent_text'].replace('첫째', '다른')
    if change in {'missing_exception', 'unknown_field'}:
        document.update(_parent_text=document['text'], _end=len(document['text']))
    assert condition_sources([document]) == [document]


def test_budget_reserves_conditions_for_later_candidates_before_full_details():
    documents = [source('우선 후보', extra=100), source('큰 중간 후보', extra=1000), source('뒤쪽 후보', extra=100)]
    cards = [documents[0], *(document for group in documents[1:] for document in condition_sources([group]))]
    capacity = LLM.input_cost('', answer_prompt('지원 서비스', CONTEXT, cards)) + 50
    prompt, included, _, _ = fit_answer(LLM, '지원 서비스', CONTEXT, documents, capacity, 50, system='')
    assert {document['id'] for document in included} == {document['id'] for document in documents}
    assert LLM.input_cost('', prompt) + 50 <= capacity
    assert all('모두 충족.' in d['text'] and '둘째 요건의 예외.' in d['text'] for d in included)
    assert included[0] == documents[0]
    assert '_parent_text' not in prompt
    sources = json.loads(prompt.split('문서 근거(JSON):\n')[1].split('\n\n질문:')[0])
    assert all(item['version'] == 'v1' and item['source_url'] == documents[0]['source_url'] for item in sources)


def test_oversized_unknown_middle_source_does_not_block_later_complete_source():
    first, last = source('첫 후보'), source('뒤 후보')
    middle = {**source('중간 후보'), 'text': '분류 없는 긴 원문. ' * 2000, '_parent_id': ''}
    capacity = LLM.input_cost('', answer_prompt('지원 서비스', CONTEXT, [first, last])) + 50
    prompt, included, _, _ = fit_answer(LLM, '지원 서비스', CONTEXT, [first, middle, last], capacity, 50, system='')
    assert [d['id'] for d in included] == [first['id'], last['id']]
    assert included == [first, last] and LLM.input_cost('', prompt) + 50 <= capacity


def test_sufficient_budget_preserves_all_source_details():
    documents = [source('신청 조건', extra=50), source('금액 설명', extra=50)]
    _, included, _, _ = fit_answer(LLM, '지원 서비스', CONTEXT, documents, 100000, 50, system='')
    assert included == documents


@pytest.mark.parametrize('query', ['신청 시점과 장소는?', '지원 내용과 금액은?'])
def test_primary_application_and_benefit_evidence_is_never_replaced_by_conditions(query):
    first = source('주요 서비스', extra=100)
    first['text'] += '- 신청방법: 생일 전월 초일부터 합성 접수처에 신청.\n'
    first.update(_parent_text=first['text'], _end=len(first['text']))
    second = source('추가 서비스', extra=1000)
    capacity = LLM.input_cost('', answer_prompt(query, CONTEXT, [first, *condition_sources([second])])) + 50
    _, included, _, _ = fit_answer(LLM, query, CONTEXT, [first, second], capacity, 50, system='')
    assert included[0] == first and len(included) == 2
    _, included, _, _ = fit_answer(LLM, query, CONTEXT, [first], capacity // 2, 50, system='')
    assert included == []


@pytest.mark.parametrize('select_contacts', [False, True])
@pytest.mark.parametrize('select_sources', [False, True])
def test_qa_returns_only_supplied_excerpt_and_does_not_expose_omitted_contacts(select_contacts, select_sources):
    repo, service, calls = components()
    base = repo.snapshot().chunks[0]
    first, second = source('첫 서비스'), source('둘째 서비스', extra=1000)
    second['text'] += '- 문의: 합성 상담처 1355\n'
    chunks = [replace(base, chunk_id=doc['id'], document_id=doc['document_id'], version='v1',
                      service_id=doc['id'], document_name=doc['name'], text=doc['text'],
                      parent_id=doc['id'], parent_text=doc['text'], start=0, end=len(doc['text']),
                      source_url='https://www.bokjiro.go.kr/source') for doc in (first, second)]
    snapshot = replace(repo.snapshot(), chunks=chunks)
    repo.document_scope = None
    repo.snapshot = lambda: snapshot
    repo.dense_search = lambda *args, **kwargs: [replace(c, score=.65) for c in chunks]
    service.reranker.score = lambda _query, _passages: [.9, .8]
    service.llm.context_limit = lambda: 12000
    provided = {}

    def generate(_system, prompt, **_kwargs):
        sources = json.loads(prompt.split('문서 근거(JSON):\n')[1].split('\n\n질문:')[0])
        provided.update({chunk['id']: chunk['text'] for doc in sources for chunk in doc['chunks']})
        assert '1355' not in prompt
        return {'status': 'answer', 'text': '제공된 원문의 조건을 안내합니다.',
                **({'source_ids': list(provided)} if select_sources else {}),
                **({'contact_ids': []} if select_contacts else {})}

    service.llm.chat = generate
    result, trace = answer_document(repo, service, '서비스 조건은?', select_contacts=select_contacts)
    assert result['kind'] == 'answer' and len(result['evidence']) == 2
    assert result['contacts'] == [] and trace['budget']['evidence_excerpted'] == 1
    for reference, chunk_id in trace['source_references'].items():
        evidence = next(item for item in result['evidence'] if item['chunk_id'] == chunk_id)
        assert evidence['text'] == evidence['context'] == provided[reference]


def test_empty_evidence_still_respects_question_and_system_budget():
    assert fit_answer(LLM, '긴 질문' * 100, CONTEXT, [], 100, 50, system='')[0] is None
