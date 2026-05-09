dev-backend:
	cd backend && uvicorn app.main:app --reload --port 8000

dev-frontend:
	cd frontend && npm run dev

install-all:
	cd backend && pip install -r requirements.txt
	cd frontend && npm install
