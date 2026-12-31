# 검증

- 일반 개발과 PR은 로컬 Python 3.11 격리 환경에서 `python -m pip install -e ".[test]"` 후 `python -m compileall -q transformation_scanner opportunity_scanner research_pipeline`과 `python -m pytest`를 실행한다.
- 배포·게시가 승인되면 같은 커밋의 `transformation-scanner-ci.yml` 수동 검사 성공을 확인한다. 자료 수집이나 외부 발송은 검증에 포함하지 않는다.
