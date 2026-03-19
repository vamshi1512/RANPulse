.PHONY: backend-install frontend-install backend-test frontend-test frontend-e2e frontend-build verify dev-backend dev-frontend dev-worker compose-up compose-down

backend-install:
	cd backend && python3 -m pip install -e '.[dev]'

frontend-install:
	cd frontend && npm install

backend-test:
	cd backend && pytest

frontend-test:
	cd frontend && npm run lint && npm run test:run

frontend-e2e:
	cd frontend && npm run test:e2e

frontend-build:
	cd frontend && npm run build

verify:
	$(MAKE) backend-test
	$(MAKE) frontend-test
	$(MAKE) frontend-build

dev-backend:
	cd backend && uvicorn app.main:app --reload --port 8000

dev-worker:
	cd backend && python3 -m app.worker

dev-frontend:
	cd frontend && npm run dev

compose-up:
	docker compose up --build

compose-down:
	docker compose down -v
