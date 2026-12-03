.PHONY: backend-dev backend-test frontend-dev frontend-build pipeline-test lint

backend-dev:
	cd backend && uvicorn app.main:app --reload --port 8000

backend-test:
	cd backend && pytest -q

frontend-dev:
	cd frontend && npm run dev

frontend-build:
	cd frontend && npm run build

pipeline-test:
	cd pipeline && pytest -q

lint:
	cd backend && ruff check .
	cd pipeline && ruff check .
	cd frontend && npm run lint
